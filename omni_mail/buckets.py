"""Inbox sorting profiles, independent of the model and action decision."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re


BUCKET_QUESTION = "Which inbox bucket best fits this email from the recipient's perspective?"


@dataclass(frozen=True)
class Bucket:
    id: str
    label: str
    description: str


@dataclass(frozen=True)
class BucketProfile:
    buckets: tuple[Bucket, ...]

    def options(self):
        return {bucket.id: f"{bucket.label}: {bucket.description}" for bucket in self.buckets}

    def navigation(self):
        return [{"id": bucket.id, "label": bucket.label} for bucket in self.buckets]

    def version(self, model_version):
        state = (model_version, "fluid-mail-buckets-v1", BUCKET_QUESTION,
                 [asdict(bucket) for bucket in self.buckets])
        return sha256(json.dumps(state).encode()).hexdigest()


@dataclass(frozen=True)
class Classification:
    decision: str
    bucket: str | None = None
    cost_usd: float | None = None


DEFAULT_BUCKETS = BucketProfile((
    Bucket("reply", "Reply", "The recipient owes a substantive reply in the conversation."),
    Bucket("action", "Action", "The recipient owes a concrete step other than replying, such as "
                              "paying an unpaid invoice or addressing a credible risk to their work."),
    Bucket("finance", "Finance", "A financial record to keep, such as a paid receipt or refund "
                                "confirmation, with no further work due."),
    Bucket("keep", "Keep", "A useful nonfinancial record or a conversation that has ended with "
                          "no further work due."),
    Bucket("news", "News", "Editorial or informational mail the recipient would keep."),
    Bucket("trash", "Trash", "Mail the recipient would discard, including clear sales pitches "
                            "and optional promotions."),
))


def load_bucket_profile(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("buckets") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not 2 <= len(rows) <= 12:
        raise ValueError("A sorting profile requires 2 to 12 buckets.")
    buckets = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", "label", "description"}:
            raise ValueError("Each bucket needs an id, label, and description.")
        bucket = Bucket(**row)
        if not isinstance(bucket.id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", bucket.id):
            raise ValueError("Bucket IDs must start with a lowercase letter and use up to 32 "
                             "lowercase letters, digits, hyphens, or underscores.")
        if (not isinstance(bucket.label, str) or not 0 < len(bucket.label.strip()) <= 40
                or not isinstance(bucket.description, str) or not 0 < len(bucket.description.strip()) <= 240):
            raise ValueError("Bucket labels must have 1 to 40 characters and descriptions 1 to 240.")
        buckets.append(Bucket(bucket.id, bucket.label.strip(), bucket.description.strip()))
    if (len({bucket.id for bucket in buckets}) != len(buckets)
            or len({bucket.label.casefold() for bucket in buckets}) != len(buckets)):
        raise ValueError("Use a distinct ID and label for each bucket.")
    return BucketProfile(tuple(buckets))
