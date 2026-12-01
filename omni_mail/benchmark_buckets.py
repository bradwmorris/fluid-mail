"""Measure both stock decisions on one labeled batch without logging email text."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median
from time import perf_counter, sleep

from .buckets import DEFAULT_BUCKETS
from .jev import BODY_LIMIT, HEADER_LIMIT, Jev, JevError, JevRateLimit
from .profiles import STOCK
from .sample import sample_threads


def load_cases(path):
    if path is None:
        return [
            (thread["messages"][-1]["from"], thread["subject"], thread["messages"][-1]["body"],
             thread["sample_bucket"], thread["sample_decision"])
            for thread in sample_threads()
        ]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"sender", "subject", "body", "folder_label", "needs_action"} <= set(reader.fieldnames or ()):
            raise ValueError("Expected CSV columns sender, subject, body, folder_label, and needs_action.")
        cases = []
        valid_buckets = DEFAULT_BUCKETS.options()
        for row in reader:
            sender, subject, body, bucket, action = (
                row[key] for key in ("sender", "subject", "body", "folder_label", "needs_action")
            )
            if None in (sender, subject, body, bucket, action):
                raise ValueError("Every benchmark row requires all five fields.")
            bucket, action = bucket.strip().lower(), action.strip().lower()
            if bucket not in valid_buckets or action not in {"yes", "no"}:
                raise ValueError("Label each row with a supported folder and yes/no action value.")
            cases.append((sender, subject, body, bucket, action))
    if not cases:
        raise ValueError("The benchmark has no labeled emails.")
    return cases


def predict(classifier, sender, subject, body):
    for delay in (2, 5):
        try:
            return classifier(sender, subject, body)
        except JevRateLimit:
            sleep(delay)
    return classifier(sender, subject, body)


def evaluate(classifier, cases):
    labels = list(DEFAULT_BUCKETS.options())
    support = Counter()
    correct = Counter()
    outcomes = {bucket: Counter() for bucket in labels}
    action_support = Counter()
    missed = false_alerts = 0
    clipped = 0
    durations = []
    for sender, subject, body, bucket, action in cases:
        inputs = sender[:HEADER_LIMIT], subject[:HEADER_LIMIT], body[:BODY_LIMIT]
        clipped += inputs != (sender, subject, body)
        started = perf_counter()
        try:
            prediction = predict(classifier, *inputs)
        except JevError:
            raise
        except Exception:
            raise RuntimeError(f"Model processing failed after {len(durations)} completed emails.") from None
        durations.append(perf_counter() - started)
        support[bucket] += 1
        correct[bucket] += prediction.bucket == bucket
        outcomes[bucket][prediction.bucket] += 1
        action_support[action] += 1
        missed += action == "yes" and prediction.decision == "no"
        false_alerts += action == "no" and prediction.decision == "yes"
    return {
        "emails": len(cases),
        "emails_clipped": clipped,
        "bucket_correct": correct.total(),
        "buckets": {
            bucket: {"correct": correct[bucket], "total": support[bucket],
                     "predicted": dict(outcomes[bucket])}
            for bucket in labels
        },
        "needs_action": {
            "positives": action_support["yes"], "negatives": action_support["no"],
            "missed": missed, "false_alerts": false_alerts, "penalty": 2 * missed + false_alerts,
        },
        "median_ms": round(1000 * median(durations), 1),
        "total_seconds": round(sum(durations), 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("d1-2b", "jev-openrouter", "jev-typesafe"), required=True)
    parser.add_argument("--csv", type=Path, help="Reviewed emails. Omit to score the fictional sample.")
    parser.add_argument("--data-dir", type=Path,
                        default=Path.home() / "Library" / "Application Support" / "Omni Mail")
    args = parser.parse_args()
    local = None
    try:
        cases = load_cases(args.csv)
        if args.model == "d1-2b":
            from .classifier import LocalClassifier

            local = LocalClassifier(STOCK["d1-2b"], DEFAULT_BUCKETS)
            classifier = local
        else:
            classifier = Jev(args.data_dir).classifier(args.model.removeprefix("jev-"), DEFAULT_BUCKETS)
        result = evaluate(classifier, cases)
    except (OSError, ValueError, JevError, RuntimeError) as error:
        # Expected input and provider errors from these adapters contain no message text.
        parser.exit(1, f"Benchmark failed: {error}\n")
    finally:
        if local:
            local.close()
    result.update(model=args.model, dataset="reviewed CSV" if args.csv else "fictional sample")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
