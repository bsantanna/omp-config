#!/usr/bin/env python3
"""Brick pre-flight: check that an edit's old text occurs exactly once in a file.
   anchor_once.py FILE 'old text' ['old text 2' ...]
Prints the count and line number for each; exits 0 only if every text occurs exactly once.
"""
import sys

path, texts = sys.argv[1], sys.argv[2:]
src = open(path).read()
bad = 0
for t in texts:
    n = src.count(t)
    line = src[:src.find(t)].count("\n") + 1 if n else "-"
    print("%s  x%d  line %s  %r" % ("ok " if n == 1 else "BAD", n, line, t[:80]))
    bad += n != 1
sys.exit(1 if bad else 0)
