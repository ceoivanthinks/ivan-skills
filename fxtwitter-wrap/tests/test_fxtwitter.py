#!/usr/bin/env python3
"""Offline unit tests for the fxtwitter CLI."""

from __future__ import annotations

import argparse
import importlib.util
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "fxtwitter.py"


def load_cli():
    spec = importlib.util.spec_from_file_location("fxtwitter_cli", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


fx = load_cli()

STATUS_PAYLOAD = {
    "code": 200,
    "message": "OK",
    "tweet": {
        "url": "https://x.com/dotey/status/2134778081307173318",
        "id": "2134778081307173318",
        "text": "Public post body",
        "created_at": "Sun Dec 20 22:28:51 +0000 2026",
        "likes": 12,
        "retweets": 3,
        "replies": 4,
        "views": 90,
        "bookmarks": 1,
        "quotes": 2,
        "author": {"name": "Bao Yu", "screen_name": "dotey"},
        "media": {
            "all": [
                {
                    "type": "photo",
                    "url": "https://pbs.twimg.com/media/example.jpg?name=orig",
                }
            ]
        },
    },
}

ARTICLE_PAYLOAD = {
    "code": 200,
    "message": "OK",
    "tweet": {
        "url": "https://x.com/ceoivanthinks/status/2136895312090599442",
        "id": "2136895312090599442",
        "text": "Article post text",
        "created_at": "Sun Dec 20 22:28:51 +0000 2026",
        "likes": 1,
        "retweets": 0,
        "replies": 0,
        "views": 10,
        "author": {"name": "Ivan Zheng", "screen_name": "ceoivanthinks"},
        "article": {
            "title": "Guardrails Article",
            "preview_text": "Preview only.",
            "content": {
                "blocks": [
                    {"type": "unstyled", "text": "Full article block one."},
                    {"type": "header-two", "text": "Section heading"},
                    {"type": "unstyled", "text": "Full article block two."},
                ]
            },
        },
    },
}

TRANSLATED_PAYLOAD = {
    "code": 200,
    "message": "OK",
    "tweet": {
        **STATUS_PAYLOAD["tweet"],
        "translation": {
            "provider": "google",
            "source_lang": "zh",
            "source_lang_en": "Chinese",
            "target_lang": "en",
            "text": "Translated post body",
        },
    },
}

USER_PAYLOAD = {
    "code": 200,
    "message": "OK",
    "user": {
        "name": "Bao Yu",
        "screen_name": "dotey",
        "url": "https://x.com/dotey",
        "followers": 100,
        "following": 20,
        "tweets": 30,
        "location": "Earth",
        "description": "Public bio",
    },
}


def ns(**kwargs) -> argparse.Namespace:
    return argparse.Namespace(**kwargs)


class ParseStatusTargetTests(unittest.TestCase):
    def test_x_com_url(self):
        self.assertEqual(
            fx.parse_status_target("https://x.com/dotey/status/2134778081307173318"),
            ("dotey", "2134778081307173318"),
        )

    def test_twitter_com_url(self):
        self.assertEqual(
            fx.parse_status_target(
                "https://twitter.com/dotey/status/2134778081307173318"
            ),
            ("dotey", "2134778081307173318"),
        )

    def test_fxtwitter_com_url(self):
        self.assertEqual(
            fx.parse_status_target(
                "https://fxtwitter.com/dotey/status/2134778081307173318"
            ),
            ("dotey", "2134778081307173318"),
        )

    def test_vxtwitter_com_url(self):
        self.assertEqual(
            fx.parse_status_target(
                "https://vxtwitter.com/dotey/status/2134778081307173318"
            ),
            ("dotey", "2134778081307173318"),
        )

    def test_bare_numeric_id(self):
        self.assertEqual(
            fx.parse_status_target("2134778081307173318"),
            ("i", "2134778081307173318"),
        )

    def test_invalid_target_exits_2(self):
        stderr = io.StringIO()
        with patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as raised:
                fx.parse_status_target("https://x.com/dotey")
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("Invalid tweet URL or ID", stderr.getvalue())


class CmdStatusTests(unittest.TestCase):
    def test_plain_output(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=STATUS_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_status(
                    ns(
                        target="https://x.com/dotey/status/2134778081307173318",
                        json=False,
                        translate=None,
                    )
                )
        fetch.assert_called_once_with("dotey/status/2134778081307173318")
        output = stdout.getvalue()
        self.assertIn("Author: Bao Yu (@dotey)", output)
        self.assertIn("URL:    https://x.com/dotey/status/2134778081307173318", output)
        self.assertIn("Date:   Sun Dec 20 22:28:51 +0000 2026", output)
        self.assertIn("Stats:  12 likes | 3 reposts | 4 replies | 90 views", output)
        self.assertIn("Public post body", output)
        self.assertIn("Media:", output)
        self.assertIn(
            "- [photo] https://pbs.twimg.com/media/example.jpg?name=orig", output
        )

    def test_json_output(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=STATUS_PAYLOAD):
            with patch("sys.stdout", stdout):
                fx.cmd_status(
                    ns(target="2134778081307173318", json=True, translate=None)
                )
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["tweet"]["id"], "2134778081307173318")
        self.assertEqual(payload["tweet"]["text"], "Public post body")
        self.assertEqual(payload["tweet"]["bookmarks"], 1)
        self.assertEqual(
            payload["tweet"]["media"]["all"][0]["url"],
            "https://pbs.twimg.com/media/example.jpg?name=orig",
        )

    def test_translate_json_path(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=TRANSLATED_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_status(
                    ns(target="2134778081307173318", json=True, translate="en")
                )
        fetch.assert_called_once_with("i/status/2134778081307173318/en")
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["tweet"]["translation"]["text"], "Translated post body")
        self.assertEqual(payload["tweet"]["translation"]["target_lang"], "en")

    def test_translate_plain_output_keeps_original_text(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=TRANSLATED_PAYLOAD):
            with patch("sys.stdout", stdout):
                fx.cmd_status(
                    ns(target="2134778081307173318", json=False, translate="en")
                )
        output = stdout.getvalue()
        self.assertIn("Public post body", output)
        self.assertNotIn("Translated post body", output)

    def test_article_plain_preview_and_json_blocks(self):
        plain = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=ARTICLE_PAYLOAD):
            with patch("sys.stdout", plain):
                fx.cmd_status(
                    ns(target="2136895312090599442", json=False, translate=None)
                )
        plain_output = plain.getvalue()
        self.assertIn("[Article] Guardrails Article", plain_output)
        self.assertIn("Preview only.", plain_output)
        self.assertIn("Article post text", plain_output)
        self.assertNotIn("Full article block one.", plain_output)
        self.assertNotIn("Section heading", plain_output)

        raw = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=ARTICLE_PAYLOAD):
            with patch("sys.stdout", raw):
                fx.cmd_status(
                    ns(target="2136895312090599442", json=True, translate=None)
                )
        payload = json.loads(raw.getvalue())
        blocks = payload["tweet"]["article"]["content"]["blocks"]
        self.assertEqual(
            [block["text"] for block in blocks],
            [
                "Full article block one.",
                "Section heading",
                "Full article block two.",
            ],
        )
        self.assertEqual(blocks[1]["type"], "header-two")


class CmdUserTests(unittest.TestCase):
    def test_plain_without_at(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=USER_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_user(ns(handle="dotey", json=False))
        fetch.assert_called_once_with("dotey")
        output = stdout.getvalue()
        self.assertIn("Name:      Bao Yu (@dotey)", output)
        self.assertIn("URL:       https://x.com/dotey", output)
        self.assertIn("Followers: 100 | Following: 20 | Tweets: 30", output)
        self.assertIn("Location:  Earth", output)
        self.assertIn("Bio:       Public bio", output)

    def test_plain_with_at(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=USER_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_user(ns(handle="@dotey", json=False))
        fetch.assert_called_once_with("dotey")
        self.assertIn("Name:      Bao Yu (@dotey)", stdout.getvalue())

    def test_json_without_at(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=USER_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_user(ns(handle="dotey", json=True))
        fetch.assert_called_once_with("dotey")
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["user"]["screen_name"], "dotey")
        self.assertEqual(payload["user"]["followers"], 100)

    def test_json_with_at(self):
        stdout = io.StringIO()
        with patch.object(fx, "fetch_json", return_value=USER_PAYLOAD) as fetch:
            with patch("sys.stdout", stdout):
                fx.cmd_user(ns(handle="@dotey", json=True))
        fetch.assert_called_once_with("dotey")
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["user"]["name"], "Bao Yu")


class FetchJsonErrorTests(unittest.TestCase):
    def test_http_error_exits_1_with_stderr(self):
        stderr = io.StringIO()
        error = urllib.error.HTTPError(
            url="https://api.fxtwitter.com/missing/status/1",
            code=404,
            msg="Not Found",
            hdrs=None,
            fp=io.BytesIO(b'{"code":404,"message":"Not found"}'),
        )
        with patch("urllib.request.urlopen", side_effect=error):
            with patch("sys.stderr", stderr):
                with self.assertRaises(SystemExit) as raised:
                    fx.fetch_json("missing/status/1")
        self.assertEqual(raised.exception.code, 1)
        message = stderr.getvalue()
        self.assertIn("HTTP 404", message)
        self.assertIn("https://api.fxtwitter.com/missing/status/1", message)

    def test_network_failure_exits_1_with_stderr(self):
        stderr = io.StringIO()
        with patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.URLError("timed out"),
        ):
            with patch("sys.stderr", stderr):
                with self.assertRaises(SystemExit) as raised:
                    fx.fetch_json("dotey/status/2134778081307173318")
        self.assertEqual(raised.exception.code, 1)
        message = stderr.getvalue()
        self.assertIn("Request failed for", message)
        self.assertIn("https://api.fxtwitter.com/dotey/status/2134778081307173318", message)

    def test_cmd_status_http_error_exits_1(self):
        stderr = io.StringIO()
        error = urllib.error.HTTPError(
            url="https://api.fxtwitter.com/i/status/1",
            code=503,
            msg="Unavailable",
            hdrs=None,
            fp=io.BytesIO(b"unavailable"),
        )
        with patch("urllib.request.urlopen", side_effect=error):
            with patch("sys.stderr", stderr):
                with self.assertRaises(SystemExit) as raised:
                    fx.cmd_status(ns(target="1", json=False, translate=None))
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("HTTP 503", stderr.getvalue())


class CliParserTests(unittest.TestCase):
    def test_status_invalid_target_via_main(self):
        stderr = io.StringIO()
        with patch("sys.argv", ["fxtwitter", "status", "not-a-tweet"]):
            with patch("sys.stderr", stderr):
                with self.assertRaises(SystemExit) as raised:
                    fx.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("Invalid tweet URL or ID", stderr.getvalue())

    def test_help_lists_status_and_user_flags(self):
        stdout = io.StringIO()
        with patch("sys.argv", ["fxtwitter", "status", "--help"]):
            with patch("sys.stdout", stdout):
                with self.assertRaises(SystemExit) as raised:
                    fx.main()
        self.assertEqual(raised.exception.code, 0)
        help_text = stdout.getvalue()
        self.assertIn("--translate", help_text)
        self.assertIn("-t", help_text)
        self.assertIn("--json", help_text)

    def test_timeout_is_15_seconds(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("timeout=15", source)


if __name__ == "__main__":
    unittest.main()
