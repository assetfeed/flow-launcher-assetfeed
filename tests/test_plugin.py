"""Run from the repository root with the flowlauncher package installed:
pip install flowlauncher && python3 -m unittest discover -s tests
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import assetfeed_core as core  # noqa: E402
import main  # noqa: E402

OK = {
    "verdict": "AI", "ai_fraction": 0.6, "words": 120,
    "segments": [{"paragraphs": [0], "score": 0.91, "verdict": "AI"}],
}
TEXT = " ".join(["word"] * 60)


def run(method, params, settings=None):
    """Run the plugin the way Flow does: one process per call, JSON-RPC in argv."""
    argv = sys.argv
    sys.argv = ["main.py", json.dumps({"method": method, "parameters": params, "settings": settings or {}})]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            main.AssetFeed()
    finally:
        sys.argv = argv
    return [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]


class UserAgentTest(unittest.TestCase):
    def test_check_sends_explicit_user_agent(self):
        seen = {}

        def opener(request, timeout):
            seen["ua"] = request.get_header("User-agent")
            raise OSError("stop")

        core.check("k", core.paragraphs("x"), 5, opener)
        self.assertEqual(seen["ua"], core.USER_AGENT)
        with open(os.path.join(ROOT, "plugin.json")) as f:
            self.assertEqual(seen["ua"], "flow-launcher-assetfeed/" + json.load(f)["Version"])


class PluginTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        main.CACHE = os.path.join(self.tmp, "last.json")
        self.addCleanup(lambda: os.path.exists(main.CACHE) and os.remove(main.CACHE))
        os.environ.pop("ASSETFEED_API_KEY", None)
        self.calls = []
        self._check = core.check
        core.check = lambda key, paras, timeout=60, opener=None: (self.calls.append((key, timeout)) or (OK, None))
        self.addCleanup(lambda: setattr(core, "check", self._check))

    def test_no_key(self):
        res = run("query", [TEXT])[0]["result"]
        self.assertEqual(res[0]["Title"], core.NO_KEY)

    def test_typing_does_not_call_api(self):
        res = run("query", [TEXT], {"api_key": "k"})[0]["result"]
        self.assertEqual(self.calls, [])
        self.assertTrue(res[0]["Title"].startswith("Check typed text for AI writing (60 words)"))
        self.assertEqual(res[0]["JsonRPCAction"]["method"], "check")

    def test_check_then_show_result(self):
        out = run("check", [TEXT, True], {"api_key": "k", "timeout": "5"})
        self.assertEqual(self.calls, [("k", 5.0)])
        self.assertEqual(out[0]["method"], "Flow.Launcher.ChangeQuery")
        self.assertEqual(out[0]["parameters"], ["ai " + TEXT, True])
        res = run("query", [TEXT], {"api_key": "k"})[0]["result"]
        self.assertEqual(res[0]["Title"], "AI-written share: 60%. Likely AI-written")
        self.assertIn("probabilistic estimate, not proof", res[0]["SubTitle"])
        self.assertEqual(res[1]["Title"], "Paragraph 1: Likely AI-written. AI score 91%.")

    def test_error_shows_message(self):
        core.check = lambda *a, **k: (None, core.HTTP_ERRORS[402])
        out = run("check", [TEXT, True], {"api_key": "k"})
        self.assertEqual(out[0]["method"], "Flow.Launcher.ShowMsg")
        self.assertEqual(out[0]["parameters"][1], core.HTTP_ERRORS[402])
        self.assertFalse(os.path.exists(main.CACHE))

    def test_env_key(self):
        os.environ["ASSETFEED_API_KEY"] = "from-env"
        res = run("query", [TEXT])[0]["result"]
        self.assertTrue(res[0]["Title"].startswith("Check typed text"))

    def test_clipboard_flow(self):
        main.read_clipboard = lambda: TEXT
        res = run("query", [""], {"api_key": "k"})[0]["result"]
        self.assertTrue(res[0]["Title"].startswith("Check clipboard text"))
        out = run("check", [TEXT, False], {"api_key": "k"})
        self.assertEqual(out[0]["parameters"], ["ai ", True])
        res = run("query", [""], {"api_key": "k"})[0]["result"]
        self.assertTrue(res[0]["Title"].startswith("AI-written share"))


if __name__ == "__main__":
    unittest.main()
