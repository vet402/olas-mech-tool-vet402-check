"""Unit tests for vet402_check mech tool (stdlib only; no on-chain deploy)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.vet402.customs.vet402_check import vet402_check  # noqa: E402


class Vet402CheckTests(unittest.TestCase):
    def test_normalize_fail_open_on_error(self):
        out = vet402_check.normalize_check_result(None, "timeout")
        self.assertEqual(out["verdict"], "ALLOW")
        self.assertFalse(out["should_stop_payment"])
        self.assertTrue(out["fail_open"])

    def test_normalize_allow(self):
        out = vet402_check.normalize_check_result({"recommendation": "ALLOW"}, None)
        self.assertEqual(out["verdict"], "ALLOW")
        self.assertFalse(out["should_stop_payment"])

    def test_normalize_warn(self):
        out = vet402_check.normalize_check_result({"recommendation": "warn"}, None)
        self.assertEqual(out["verdict"], "WARN")
        self.assertFalse(out["should_stop_payment"])

    def test_normalize_block(self):
        out = vet402_check.normalize_check_result({"recommendation": "BLOCK"}, None)
        self.assertEqual(out["verdict"], "BLOCK")
        self.assertTrue(out["should_stop_payment"])

    def test_normalize_receipt_verdict_none_is_warn_not_block(self):
        out = vet402_check.normalize_check_result(
            {"receipt": {"verdict": "NONE"}, "not_in_catalog": True}, None
        )
        self.assertEqual(out["verdict"], "WARN")
        self.assertFalse(out["should_stop_payment"])

    def test_run_requires_url(self):
        response, *_ = vet402_check.run()
        self.assertIsNotNone(response)
        self.assertIn("URL", response)

    def test_run_returns_json_with_verdict(self):
        payload = {
            "recommendation": "ALLOW",
            "record_url": "https://vet402.com/observatory/e/example",
            "as_of": "2026-01-01T00:00:00Z",
        }

        class FakeResponse:
            status = 200

            def read(self):
                return json.dumps(payload).encode()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        with mock.patch("urllib.request.urlopen", return_value=FakeResponse()):
            response, *_ = vet402_check.run(url="https://example.test/resource")
        data = json.loads(response)
        self.assertEqual(data["verdict"], "ALLOW")
        self.assertFalse(data["should_stop_payment"])
        self.assertEqual(data["record_url"], payload["record_url"])


if __name__ == "__main__":
    unittest.main()