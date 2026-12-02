"""Profile-specific filing and the independently stored action decision."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from omni_mail.__main__ import InboxService
from omni_mail.buckets import DEFAULT_BUCKETS, Classification, load_bucket_profile
from omni_mail.inbox import CombinedInbox, Inbox
from omni_mail.jev import Jev, JevClassifier, JevError


def write_profile(path, *, duplicate=False):
    path.write_text(json.dumps({"buckets": [
        {"id": "billing", "label": "Billing", "description": "Paid receipts and open invoices."},
        {"id": "billing" if duplicate else "other", "label": "Other", "description": "Anything else."},
    ]}), encoding="utf-8")


class BucketTests(unittest.TestCase):
    def test_sample_processes_all_six_buckets(self):
        with TemporaryDirectory() as directory:
            inbox = Inbox("sample", Path(directory), bucket_profile=DEFAULT_BUCKETS)
            inbox._refresh()
            self.assertTrue(all(row["bucket"] is None for row in inbox.overview()["threads"]))
            inbox._classify(inbox.read()[2])
            overview = inbox.overview()
            self.assertEqual({row["bucket"] for row in overview["threads"]}, set(DEFAULT_BUCKETS.options()))
            self.assertEqual(overview["buckets"], DEFAULT_BUCKETS.navigation())

    def test_profile_specific_cache_keeps_binary_decisions_usable(self):
        with TemporaryDirectory() as directory:
            app_data = Path(directory)
            seed = Inbox("sample-model", app_data, "stock", lambda: lambda *fields: "no")
            seed._refresh()
            rows = [row for row in seed.read()[2] if row["id"] in {"billing", "receipt"}]
            seed._classify(rows)

            path = app_data / "buckets.json"
            write_profile(path)
            profile = load_bucket_profile(path)
            self.assertNotEqual(profile.version("stock"), DEFAULT_BUCKETS.version("stock"))

            def classify(_sender, subject, _body):
                return Classification("yes" if "failed" in subject else "no", "billing")

            custom = Inbox("sample-model", app_data, "stock", lambda: classify, bucket_profile=profile)
            self.assertFalse(custom.read()[3])
            custom._classify(rows)
            combined = CombinedInbox({"test": custom}).overview()
            predicted = {row["id"]: (row["bucket"], row["decision"]) for row in combined["threads"]}
            self.assertEqual(predicted["test/billing"], ("billing", "yes"))
            self.assertEqual(predicted["test/receipt"], ("billing", "no"))
            self.assertEqual(combined["buckets"], profile.navigation())
            original = {row["id"]: (row["bucket"], row["decision"]) for row in seed.overview()["threads"]}
            self.assertEqual(original["billing"], (None, "no"))
            self.assertEqual(original["receipt"], (None, "no"))

    def test_duplicate_bucket_ids_are_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "buckets.json"
            write_profile(path, duplicate=True)
            with self.assertRaisesRegex(ValueError, "distinct ID"):
                load_bucket_profile(path)

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "TYPESAFE_API_KEY": ""})
    def test_jev_connect_selects_provider_without_a_local_model(self):
        with TemporaryDirectory() as directory:
            app_data = Path(directory)
            jev = Jev(app_data)
            inbox = Inbox("gmail", app_data, bucket_profile=DEFAULT_BUCKETS)
            service = InboxService(inbox, [inbox], jev=jev, bucket_profile=DEFAULT_BUCKETS)
            self.assertIsNone(service.overview()["model"])
            self.assertEqual(service.process(None)[1], 422)

            state, status = service.connect_jev("typesafe", "fictional-typesafe-key")
            self.assertEqual(status, 200)
            self.assertEqual(state["model"], "jev-typesafe")
            self.assertEqual(inbox.classifier_version, DEFAULT_BUCKETS.version(jev.version("typesafe")))

            state, status = service.connect_jev("openrouter", "fictional-openrouter-key")
            self.assertEqual(status, 200)
            self.assertEqual(state["model"], "jev-openrouter")
            self.assertEqual(service.choose("jev-typesafe")[1], 200)
            self.assertEqual(Jev(app_data).preferred_provider(), "typesafe")

    @patch("requests.post")
    def test_jev_asks_both_questions_in_one_request(self, post):
        post.return_value = Mock(status_code=200)
        post.return_value.json.return_value = {
            "answers": {"needs_action": {"noul": 0.9}, "bucket": {"choice": "finance"}},
        }
        classify = JevClassifier("openrouter", "dummy", DEFAULT_BUCKETS)
        self.assertEqual(classify("Sender", "Subject", "Fictional message"), Classification("yes", "finance"))
        questions = post.call_args.kwargs["json"]["questions"]
        self.assertEqual(set(questions), {"needs_action", "bucket"})
        self.assertEqual(questions["bucket"]["criteria"], DEFAULT_BUCKETS.options())

        post.return_value.json.return_value["usage"] = {"cost": 0.000026292}
        self.assertEqual(classify("Sender", "Subject", "Fictional message").cost_usd, 0.000026292)
        post.return_value.json.return_value["usage"]["cost"] = True
        self.assertIsNone(classify("Sender", "Subject", "Fictional message").cost_usd)
        post.return_value.json.return_value["answers"]["bucket"]["choice"] = "unknown"
        with self.assertRaisesRegex(JevError, "invalid decision"):
            classify("Sender", "Subject", "Fictional message")

    def test_reported_openrouter_cost_survives_reopen(self):
        with TemporaryDirectory() as directory:
            app_data = Path(directory)
            for profile in (None, DEFAULT_BUCKETS):
                with self.subTest(profile=profile):
                    predict = lambda *fields: Classification(
                        "yes", "reply" if profile else None, 0.000026292,
                    )
                    inbox = Inbox("sample-model", app_data, "priced", lambda: predict, bucket_profile=profile)
                    inbox._refresh()
                    thread = inbox.read()[2][0]
                    inbox._classify([thread])
                    reopened = Inbox("sample-model", app_data, "priced", bucket_profile=profile)
                    row = next(row for row in reopened.overview()["threads"] if row["id"] == thread["id"])
                    self.assertEqual(row["cost_usd"], 0.000026292)
                    self.assertEqual(row["decision"], "yes")


if __name__ == "__main__":
    unittest.main()
