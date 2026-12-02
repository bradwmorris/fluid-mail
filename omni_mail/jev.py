"""Hosted Jev providers and their local credentials."""

import hashlib
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .buckets import BUCKET_QUESTION, Classification
from .profiles import D1_INSTRUCTIONS

PROVIDERS = {
    "openrouter": ("OpenRouter", "https://openrouter.ai/api/alpha/decisions", "typesafe/jev-1.14", "OPENROUTER_API_KEY"),
    "typesafe": ("TypeSafe", "https://api.typesafe.ai/v1/systemone", "jev-1.14.0", "TYPESAFE_API_KEY"),
}
BODY_LIMIT = 12000
HEADER_LIMIT = 512
CUTOFF = 0.5


class JevError(Exception):
    """A provider error suitable to display without request or response details."""


class JevRateLimit(JevError):
    """The provider temporarily refused the request."""


class Jev:
    def __init__(self, directory):
        self.directory = directory

    def key(self, provider):
        path = self.directory / f"jev-{provider}.key"
        try:
            return path.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            return os.environ.get(PROVIDERS[provider][3], "").strip()

    def save_key(self, provider, key):
        if (not isinstance(key, str) or not 12 <= len(key) <= 512
                or not key.isascii() or any(char.isspace() or ord(char) < 33 for char in key)):
            raise ValueError("Enter a valid API key.")
        self._write_setting(f"jev-{provider}.key", key)

    def select(self, provider):
        self._write_setting("jev-provider", provider)

    def preferred_provider(self):
        try:
            preferred = (self.directory / "jev-provider").read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            preferred = None
        if preferred in PROVIDERS and self.key(preferred):
            return preferred
        return next((provider for provider in PROVIDERS if self.key(provider)), None)

    def _write_setting(self, name, value):
        with NamedTemporaryFile(mode="w", dir=self.directory, delete=False, encoding="utf-8") as staged:
            path = Path(staged.name)
            try:
                staged.write(value + "\n")
                staged.close()
                path.replace(self.directory / name)
            finally:
                path.unlink(missing_ok=True)

    def version(self, provider):
        state = (provider, PROVIDERS[provider][2], D1_INSTRUCTIONS, BODY_LIMIT, CUTOFF, "jev-mail-v1")
        return hashlib.sha256(json.dumps(state).encode()).hexdigest()

    def classifier(self, provider, bucket_profile=None):
        return JevClassifier(provider, self.key(provider), bucket_profile)


class JevClassifier:
    def __init__(self, provider, key, bucket_profile=None):
        self.provider = provider
        self.name, self.url, self.model, _ = PROVIDERS[provider]
        self.key = key
        self.bucket_options = bucket_profile.options() if bucket_profile else None
        if not key:
            raise JevError(f"Connect a {self.name} API key in Jev settings.")

    def __call__(self, sender, subject, body):
        import requests

        payload = {
            "model": self.model,
            "state": {"sender": sender[:HEADER_LIMIT], "subject": subject[:HEADER_LIMIT], "body": body[:BODY_LIMIT]},
            "questions": {"needs_action": {"type": "noul", "instructions": D1_INSTRUCTIONS}},
        }
        if self.bucket_options:
            payload["questions"]["bucket"] = {
                "type": "choice", "instructions": BUCKET_QUESTION, "criteria": self.bucket_options,
            }
        try:
            response = requests.post(
                self.url, headers={"Authorization": f"Bearer {self.key}"}, json=payload,
                timeout=(5, 25), allow_redirects=False,
            )
        except requests.RequestException:
            raise JevError(f"Couldn’t reach Jev via {self.name}. Try processing again.") from None
        if response.status_code in (401, 403):
            raise JevError(f"{self.name} rejected the Jev request. Check the key and account access.")
        if response.status_code == 402:
            raise JevError(f"{self.name} needs credits to process with Jev.")
        if response.status_code == 429:
            raise JevRateLimit(f"{self.name} rate limited Jev. Wait before trying the remaining mail.")
        if not 200 <= response.status_code < 300:
            raise JevError(f"Jev via {self.name} returned an error. Try processing again.")
        try:
            data = response.json()
            answers = data["answers"]
            score = answers["needs_action"]["noul"]
            if type(score) not in (float, int) or not 0 <= score <= 1:
                raise ValueError
            bucket = answers["bucket"]["choice"] if self.bucket_options else None
            if self.bucket_options and bucket not in self.bucket_options:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise JevError(f"Jev via {self.name} returned an invalid decision.") from None
        decision = "yes" if score >= CUTOFF else "no"
        usage = data.get("usage")
        cost = usage.get("cost") if self.provider == "openrouter" and isinstance(usage, dict) else None
        if type(cost) not in (float, int) or not 0 <= cost < math.inf:
            cost = None
        return Classification(decision, bucket, cost) if self.bucket_options or cost is not None else decision
