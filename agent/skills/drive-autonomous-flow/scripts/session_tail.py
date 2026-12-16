#!/usr/bin/env python3
"""Print an omp session's recent activity: tool calls, thinking, tool results, prompt tokens.
   session_tail.py SESSION.jsonl [--since HH:MM:SS (UTC)] [--think N] [--res N] [--no-results]
Timestamps in the session file are UTC. Long values are cut; the workspace path is shortened to ~W.
"""
import argparse, json, os, re, time

ap = argparse.ArgumentParser()
ap.add_argument("jsonl")
ap.add_argument("--since", default="")
ap.add_argument("--think", type=int, default=400)
ap.add_argument("--res", type=int, default=160)
ap.add_argument("--no-results", action="store_true")
a = ap.parse_args()

SECRET = re.compile(r"(sk-lf-[\w-]+|pk-lf-[\w-]+|Basic [A-Za-z0-9+/=]{20,}|[\w.+-]+@[\w-]+\.[\w.]+)")
cwd = None
tokens = None


def clean(s, n):
    s = SECRET.sub("<redacted>", str(s)).replace("\n", " | ")
    if cwd:
        s = s.replace(cwd, "~W")
    return s[:n]


for line in open(a.jsonl):
    try:
        d = json.loads(line)
    except ValueError:
        continue
    if d.get("type") == "session":
        cwd = d.get("cwd")
    m = re.search(r'"promptTokens":(\d+)', line)
    if m:
        tokens = int(m.group(1))
    ts = (d.get("timestamp") or "")[11:19]
    msg = d.get("message")
    if not isinstance(msg, dict) or (a.since and ts < a.since):
        continue
    if msg.get("role") in ("toolResult", "tool") and not a.no_results:
        txt = " ".join(c.get("text", "") for c in msg.get("content") or [] if isinstance(c, dict))
        print(ts, "RES  ", clean(txt, a.res))
        continue
    for c in msg.get("content") or []:
        if not isinstance(c, dict):
            continue
        t = c.get("type")
        if t in ("toolCall", "tool_use"):
            args = c.get("arguments") or c.get("input") or {}
            what = args.get("command") or args.get("path") or args.get("file_path") or args
            print(ts, "CALL ", clean(what, 170))
        elif t == "thinking" and a.think:
            print(ts, "THINK", clean(c.get("thinking", ""), a.think))
        elif t == "text" and msg.get("role") == "assistant" and c.get("text", "").strip():
            print(ts, "SAY  ", clean(c["text"], 200))

print("prompt tokens (last):", tokens, " file last write:", time.strftime("%H:%M:%S %Z", time.localtime(os.path.getmtime(a.jsonl))))
