#!/usr/bin/env python3
"""Parse a saved mcp__langfuse__getObservation result (fields ["input"]) without reading it whole.
Prints, for the last N assistant turns: reasoning length and text, and the tool calls made.
   trace_reasoning.py SAVED_RESULT_FILE [--last 8] [--chars 600]
Secrets (Langfuse keys, Basic auth, emails) are redacted. Never paste the raw file.
"""
import argparse, json, re

ap = argparse.ArgumentParser()
ap.add_argument("path")
ap.add_argument("--last", type=int, default=8)
ap.add_argument("--chars", type=int, default=600)
a = ap.parse_args()

SECRET = re.compile(r"(sk-lf-[\w-]+|pk-lf-[\w-]+|Basic [A-Za-z0-9+/=]{20,}|[\w.+-]+@[\w-]+\.[\w.]+)")
s = open(a.path).read()
d = json.loads(s[s.index("{"):])
inp = d.get("input") or (d.get("data") or {}).get("input")
if isinstance(inp, str):
    inp = json.loads(inp)
msgs = (inp.get("messages", inp) if isinstance(inp, dict) else inp) or []
asst = [m for m in msgs if isinstance(m, dict) and m.get("role") == "assistant"]
print("messages:", len(msgs), "assistant turns:", len(asst))
for i, m in enumerate(asst[-a.last:], start=max(0, len(asst) - a.last)):
    r = SECRET.sub("<redacted>", (m.get("reasoning_content") or "")).replace("\n", " ")
    calls = []
    for tc in m.get("tool_calls") or []:
        fn = tc.get("function") or {}
        args = fn.get("arguments", "")
        try:
            j = json.loads(args)
            args = j.get("command") or j.get("path") or args
        except (ValueError, AttributeError):
            pass
        calls.append("%s: %s" % (fn.get("name"), SECRET.sub("<redacted>", str(args))[:140].replace("\n", " ")))
    content = m.get("content")
    text = content if isinstance(content, str) else " ".join(
        c.get("text", "") for c in content or [] if isinstance(c, dict))
    print("-- turn %d  reasoning %d chars  text %d chars" % (i, len(r), len(text or "")))
    if r:
        print("   R:", r[:a.chars])
    for c in calls:
        print("   CALL", c)
