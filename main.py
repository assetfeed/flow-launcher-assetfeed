# -*- coding: utf-8 -*-
import hashlib
import json
import os
import subprocess
import sys
import tempfile

_here = os.path.abspath(os.path.dirname(__file__))
sys.path.append(_here)
sys.path.append(os.path.join(_here, "lib"))

from flowlauncher import FlowLauncher, FlowLauncherAPI

import assetfeed_core as core

ICON = "Images/app.png"
KEYWORD = "ai"  # shortcut: hardcoded, update if the user changes the keyword in Flow settings
CACHE = os.path.join(tempfile.gettempdir(), "assetfeed-flow-last-check.json")
EXCERPT = 80


def read_clipboard():
    if os.name != "nt":
        return ""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
            capture_output=True, text=True, timeout=5, creationflags=0x08000000,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout or ""


def text_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def item(title, subtitle="", action=None):
    result = {"Title": title, "SubTitle": subtitle, "IcoPath": ICON}
    if action:
        result["JsonRPCAction"] = {"method": action[0], "parameters": action[1]}
    return result


def result_items(result, paras):
    """List entries for a finished check: share and verdict first, then flagged paragraphs."""
    share = int(result["ai_fraction"] * 100 + 0.5)
    verdict = core.VERDICTS[result["verdict"] or "UNSURE"]
    items = [item(
        "%s: %d%%. %s" % (core.SHARE, share, verdict),
        "%s: %d. %s" % (core.WORDS, result["words"], core.DISCLAIMER),
    )]
    for index, segment in core.flagged(result["segments"]):
        if 0 <= index < len(paras):
            p = paras[index]
            items.append(item("Paragraph %d: %s" % (index + 1, core.describe(segment)), p["text"][:EXCERPT]))
    if len(items) == 1:
        items.append(item(core.NONE_FLAGGED))
    return items


class AssetFeed(FlowLauncher):
    def _api_key(self):
        settings = getattr(self, "rpc_request", {}).get("settings") or {}
        return (str(settings.get("api_key") or "") or os.environ.get("ASSETFEED_API_KEY", "")).strip()

    def query(self, query):
        text = query.strip() or read_clipboard().strip()
        source = "typed text" if query.strip() else "clipboard text"
        if not text:
            return [item(core.NOTHING, "Type text after the keyword, or copy some text and use the keyword alone.")]
        if not self._api_key():
            return [item(core.NO_KEY)]
        digest = text_hash(text)
        try:
            with open(CACHE, encoding="utf-8") as fh:
                cached = json.load(fh)
        except (OSError, ValueError):
            cached = None
        if isinstance(cached, dict) and cached.get("hash") == digest:
            return result_items(cached["result"], cached["paras"])
        words = len(text.split())
        # The request goes out on Enter only, so typing does not use credits.
        return [item("Check %s for AI writing (%d words)" % (source, words),
                     "Press Enter to send it to AssetFeed. Each check uses credits.",
                     ("check", [text, bool(query.strip())]))]

    def check(self, text, typed):
        paras = core.paragraphs(text)
        try:
            timeout = float((self.rpc_request.get("settings") or {}).get("timeout") or 60)
        except ValueError:
            timeout = 60
        result, error = core.check(self._api_key(), paras, timeout)
        if not result:
            print(json.dumps({"method": "Flow.Launcher.ShowMsg", "parameters": [core.TITLE, error, ICON]}))
            return
        # A single file holds the last result. It keeps only 80-character excerpts of each paragraph.
        excerpts = [{"text": p["text"][:EXCERPT]} for p in paras]
        try:
            with open(CACHE, "w", encoding="utf-8") as fh:
                json.dump({"hash": text_hash(text), "result": result, "paras": excerpts}, fh)
        except OSError:
            return
        FlowLauncherAPI.change_query("%s %s" % (KEYWORD, text) if typed else KEYWORD + " ", True)


if __name__ == "__main__":
    AssetFeed()
