"""Deterministic offline transcript regression coverage; no external dependency."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import socket
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

VIDEO = "AbCdEf123_-"
SEGMENTS = [
    {"start": 1.36, "duration": 1.68, "text": "A fictional workshop begins."},
    {"start": 18.64, "duration": 3.24, "text": "Set the blue tile aside."},
    {"start": 61.0, "duration": 3.5, "text": "The example is complete."},
]
METADATA = {"language": "English", "language_code": "en", "is_generated": False}
AVAILABLE = [
    {**METADATA, "is_translatable": True},
    {"language": "German", "language_code": "de-DE", "is_generated": True,
     "is_translatable": False},
]
ERRORS = {
    "InvalidVideoId": "INVALID_VIDEO_ID",
    "VideoUnavailable": "VIDEO_UNAVAILABLE",
    "TranscriptsDisabled": "TRANSCRIPTS_DISABLED",
    "NoTranscriptFound": "NO_TRANSCRIPT_FOUND",
    "AgeRestricted": "AGE_RESTRICTED",
    "IpBlocked": "RATE_LIMITED",
    "RequestBlocked": "RATE_LIMITED",
    "PoTokenRequired": "PO_TOKEN_REQUIRED",
    "NotTranslatable": "NOT_TRANSLATABLE",
}


class TranscriptOfflineTests(unittest.TestCase):
    def setUp(self):
        # Import the real script with a fresh, local API double for each test.
        # Never import/install the real network library; restore global import state.
        self.api = MagicMock()
        self.factory = MagicMock(return_value=self.api)
        lib = types.ModuleType("youtube_transcript_api")
        lib.YouTubeTranscriptApi = self.factory
        errors = types.ModuleType("youtube_transcript_api._errors")
        for name in ERRORS:
            setattr(errors, name, type(name, (Exception,), {}))
        lib._errors = errors
        self.errors = errors
        for obj, method in ((socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "getaddrinfo")):
            guard = patch.object(obj, method, side_effect=AssertionError("Network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)
        spec = importlib.util.spec_from_file_location("offline_transcript", Path(__file__).with_name("get_transcript.py"))
        self.script = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {lib.__name__: lib, errors.__name__: errors}):
            spec.loader.exec_module(self.script)
        snippets = [types.SimpleNamespace(**segment) for segment in SEGMENTS]

        class Transcript(list):
            language = METADATA["language"]
            language_code = METADATA["language_code"]
            is_generated = METADATA["is_generated"]

        self.api.fetch.return_value = Transcript(snippets)
        self.api.list.return_value = [types.SimpleNamespace(**row) for row in AVAILABLE]

    def cli(self, *argv, expected_code=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = self.script.main(list(argv))
            except SystemExit as exc:
                code = exc.code
        self.assertEqual(code, expected_code)
        return out.getvalue(), err.getvalue()

    def test_supported_urls(self):
        for raw in (
            VIDEO, " " + VIDEO + " ", f"https://www.youtube.com/watch?v={VIDEO}",
            f"https://www.youtube.com/watch?v={VIDEO}&t=42s",
            f"https://youtu.be/{VIDEO}", f"https://youtu.be/{VIDEO}?t=42",
            f"youtu.be/{VIDEO}?t=4", f"https://www.youtube.com/embed/{VIDEO}",
            f"https://www.youtube.com/shorts/{VIDEO}", f"https://m.youtube.com/watch?v={VIDEO}",
            f"https://m.youtube.com/shorts/{VIDEO}", f"https://youtube.com/v/{VIDEO}/",
            f"youtube.com/watch?v={VIDEO}",
        ):
            with self.subTest(raw=raw):
                self.assertEqual(self.script.extract_video_id(raw), VIDEO)
        self.factory.assert_not_called()

    def test_rejected_urls(self):
        for raw in (
            "", "not a url", VIDEO[:-1], VIDEO+"x",
            f"https://evilyoutube.com/watch?v={VIDEO}",
            f"https://youtube.com.example/watch?v={VIDEO}",
            f"https://youtube.com@evil.example/watch?v={VIDEO}",
            f"https://evil.example/?x=youtube.com/watch?v={VIDEO}",
            f"https://youtube.com/watch?v={VIDEO}&v=zzzzzzzzzzz",
            f"https://youtube.com/watchdog?v={VIDEO}",
            f"https://user@youtube.com/watch?v={VIDEO}",
            f"https://youtube.com:1234/watch?v={VIDEO}",
            f"ftp://youtube.com/watch?v={VIDEO}",
            f"https://youtu.be/{VIDEO}/extra",
        ):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    self.script.extract_video_id(raw)
        self.factory.assert_not_called()

    def test_envelope_and_timestamp(self):
        envelope = self.script.build_envelope(VIDEO, SEGMENTS, METADATA, ["en", "de-DE"])
        self.assertEqual(envelope, {
            "video_id": VIDEO, "url": f"https://www.youtube.com/watch?v={VIDEO}",
            **METADATA, "available_languages": ["en", "de-DE"],
            "transcript": SEGMENTS, "transcript_plain": " ".join(x["text"] for x in SEGMENTS),
        })
        for seconds, expected in [(0, "00:00"), (1.36, "00:01"), (18.64, "00:18"), (59.99, "00:59"), (61.0, "01:01")]:
            self.assertEqual(self.script.format_timestamp(seconds), expected)
        self.factory.assert_not_called()

    def test_adapter_list_and_fetch(self):
        self.assertEqual(self.script.list_transcripts(VIDEO), AVAILABLE)
        self.api.list.assert_called_once_with(VIDEO)
        self.assertEqual(self.script.fetch_transcript(VIDEO, ["de-DE", "en"]), (SEGMENTS, METADATA))
        self.api.fetch.assert_called_once_with(VIDEO, languages=["de-DE", "en"])

    def test_cli_list_never_fetches(self):
        out, err = self.cli(VIDEO, "--list")
        self.assertEqual(json.loads(out), AVAILABLE)
        self.assertEqual(err, "")
        self.api.list.assert_called_once_with(VIDEO)
        self.api.fetch.assert_not_called()

    def test_cli_json_both_and_text(self):
        expected = self.script.build_envelope(VIDEO, SEGMENTS, METADATA, ["en", "de-DE"])
        for opts in (("--format", "json"), ("--format", "both"), ()):
            with self.subTest(opts=opts):
                self.api.reset_mock()
                out, err = self.cli(f"https://youtu.be/{VIDEO}", "--languages", "de-DE, en", *opts)
                self.assertEqual(json.loads(out), expected)
                self.assertEqual(err, "")
                self.api.fetch.assert_called_once_with(VIDEO, languages=["de-DE", "en"])
                self.api.list.assert_called_once_with(VIDEO)
        out, err = self.cli(VIDEO, "--format", "text")
        self.assertEqual(out, expected["transcript_plain"] + "\n")
        self.assertEqual(err, "")
        out, err = self.cli(VIDEO, "--format", "text", "--timestamps")
        self.assertEqual(out, "".join(f"[{self.script.format_timestamp(x['start'])}] {x['text']}\n" for x in SEGMENTS))
        self.assertEqual(err, "")

    def test_cli_invalid_input_never_calls_api(self):
        out, err = self.cli("not a url", expected_code=1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("ERROR: INVALID_VIDEO_ID:"))
        self.factory.assert_not_called()

    def test_all_api_errors_exit_nonzero_no_partial_output_or_retry(self):
        for name, code in {**ERRORS, "RuntimeError": "UNKNOWN: RuntimeError"}.items():
            for mode in ("fetch", "list"):
                with self.subTest(error=name, mode=mode):
                    self.api.reset_mock(return_value=False, side_effect=True)
                    error = getattr(self.errors, name, RuntimeError)
                    getattr(self.api, mode).side_effect = error()
                    out, err = self.cli(VIDEO, *(["--list"] if mode == "list" else []), expected_code=1)
                    self.assertEqual(out, "")
                    self.assertTrue(err.startswith(f"ERROR: {code}:"), err)
                    self.assertEqual(len(err.splitlines()), 1)
                    getattr(self.api, mode).assert_called_once()
                    getattr(self.api, "list" if mode == "fetch" else "fetch").assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
