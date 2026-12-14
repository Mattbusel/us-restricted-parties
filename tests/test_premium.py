"""The paid-API client (us_restricted_parties.premium) without network: urlopen is replaced."""
import io
import json
import os
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from us_restricted_parties import premium, main  # noqa: E402


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake(body, seen):
    def urlopen(req, timeout=0):
        seen.append(req)
        return _Resp(json.dumps(body).encode() if not isinstance(body, str) else body.encode())
    return urlopen


class PremiumClient(unittest.TestCase):
    def setUp(self):
        os.environ.pop(premium.KEY_ENV, None)

    def test_no_key_names_the_checkout_and_sends_nothing(self):
        seen = []
        with mock.patch("urllib.request.urlopen", fake({}, seen)):
            with self.assertRaises(premium.NoKey) as c:
                premium.screen(["Acme"])
        self.assertIn(premium.CHECKOUT, str(c.exception))
        self.assertEqual(seen, [])

    def test_cli_without_key_exits_2_with_the_checkout_link(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main(["screen", "Acme"]), 2)
        self.assertIn("?src=cli", err.getvalue())

    def test_screen_posts_entities_with_bearer_key(self):
        seen = []
        body = {"results": [{"query": {"name": "Hikvison"}, "decision": "hit", "why": ["x"], "hits": [{"name": "Hikvision", "score": 0.97}]}]}
        with mock.patch("urllib.request.urlopen", fake(body, seen)):
            r = premium.screen(["Hikvison", {"name": "Acme", "reference": "V1"}], key="urp_x")
        self.assertEqual(r["results"][0]["decision"], "hit")
        req = seen[0]
        self.assertEqual(req.full_url, premium.API + "screen/batch")
        self.assertEqual(req.get_header("Authorization"), "Bearer urp_x")
        self.assertEqual(json.loads(req.data)["entities"][1], {"name": "Acme", "reference": "V1"})

    def test_as_of_and_key_from_environment(self):
        seen = []
        os.environ[premium.KEY_ENV] = "urp_env"
        with mock.patch("urllib.request.urlopen", fake({"any_on_list": True, "results": []}, seen)):
            premium.as_of("Hikvision", "2026-12-01")
        self.assertIn("as-of?name=Hikvision&date=2026-12-01", seen[0].full_url)
        self.assertEqual(seen[0].get_header("Authorization"), "Bearer urp_env")

    def test_cli_screen_exit_code_follows_the_decision(self):
        body = {"results": [{"query": {"name": "Acme"}, "decision": "clear", "why": [], "hits": []}]}
        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", fake(body, [])), redirect_stdout(out):
            self.assertEqual(main(["screen", "--key", "urp_x", "Acme"]), 0)
        self.assertIn("clear", out.getvalue())

    def test_api_error_is_reported(self):
        def boom(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, io.BytesIO(b'{"error": "screening key"}'))
        with mock.patch("urllib.request.urlopen", boom):
            with self.assertRaises(premium.PremiumError) as c:
                premium.exposure("x", key="urp_x")
        self.assertEqual(c.exception.status, 403)


if __name__ == "__main__":
    unittest.main()


class Utf8Output(unittest.TestCase):
    """CSV and JSON Lines output is UTF-8 even on a Windows code page (no PYTHONUTF8)."""

    def test_out_file_is_utf8(self):
        import tempfile
        d = tempfile.mkdtemp()
        feed = os.path.join(d, "f.jsonl")
        with open(feed, "w", encoding="utf-8") as f:
            f.write(json.dumps({"DATA_SOURCE": "US_RESTRICTED_AFFILIATES", "RECORD_ID": "lei:X", "NAME_ORG": "Sistema Finance",
                                "NAMES": [{"NAME_TYPE": "ALIAS", "NAME_ORG": "АО Система Финанс"}]}, ensure_ascii=False) + "\n")
        out = os.path.join(d, "o.csv")
        self.assertEqual(main(["--feed", feed, "--format", "csv", "--out", out]), 0)
        with open(out, encoding="utf-8") as f:
            self.assertIn("АО Система Финанс", f.read())
