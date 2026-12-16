#!/usr/bin/env bash
# One-screen status of an autonomous-flow run. Read-only.
#   snapshot.sh WS LOGS [TASK]
# WS: workspace (BRIEF.md, TASKS.md, RESULTS.md, inputs/, reports/, repo/). LOGS: driver log dir (driver.log,
# sessions/<task>-s<N>/). TASK defaults to the task of the newest session dir.
# DRIVER_RE (env) is the pgrep -f pattern for the driver; default matches "run-<name>.sh".
WS="${1:?WS}"; LOGS="${2:?LOGS}"; TASK="${3:-}"
DRIVER_RE="${DRIVER_RE:-[r]un-[A-Za-z0-9_-]*\.sh}"
exec > >(sed -E 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]+/<email>/g; s/(sk|pk)-lf-[A-Za-z0-9-]+/<key>/g') 2>&1
date '+now %F %T %Z'
echo "driver procs: $(pgrep -f "$DRIVER_RE" | wc -l | tr -d ' ')   omp procs: $(pgrep -f 'omp -p' | wc -l | tr -d ' ')"
echo "--- driver.log"; tail -4 "$LOGS/driver.log" 2>/dev/null | cut -c1-200

sdir=$(ls -td "$LOGS"/sessions/*/ 2>/dev/null | grep -v -- '-try[0-9]' | head -1); sdir=${sdir%/}
[ -z "$TASK" ] && [ -n "$sdir" ] && TASK=$(basename "$sdir" | sed -E 's/-s[0-9]+$//')
base=${TASK%%-fix*}
f=$(ls -t "$sdir"/*.jsonl 2>/dev/null | head -1)
if [ -n "$f" ]; then
  sid=$(basename "$f" .jsonl); sid=${sid##*_}
  tok=$(grep -o '"promptTokens":[0-9]*' "$f" | tail -1 | cut -d: -f2)
  echo "--- session $(basename "$sdir")  langfuse session id $sid  prompt tokens ${tok:-?}  last write $(date -r "$f" '+%T')"
  echo "    jsonl: $f"
fi

echo "--- board inputs/bricks-$base.md"
grep -E '^(Not done|## B)' "$WS/inputs/bricks-$base.md" 2>/dev/null | tail -8
echo "--- step log reports/$TASK/BRICKS.md"; tail -6 "$WS/reports/$TASK/BRICKS.md" 2>/dev/null || echo "(none)"
echo "--- RESULTS.md tail"; tail -3 "$WS/RESULTS.md" 2>/dev/null | cut -c1-220
echo "--- TASKS.md headers (last 4)"; grep -n '^## task-' "$WS/TASKS.md" 2>/dev/null | tail -4 | cut -c1-160
echo "--- BLOCKED"; grep -n '^BLOCKED' "$WS/RESULTS.md" 2>/dev/null | tail -3 | cut -c1-200
r=$(ls -t "$WS"/inputs/review-task-*.md 2>/dev/null | head -1)
[ -n "$r" ] && { echo "--- latest review $(basename "$r")"; grep -m1 -i '^verdict' "$r"; grep -E '\*\*NO\*\*|score[^0-9]*[0-3]\b' "$r" | head -5 | cut -c1-200; }
echo "--- repo"
git -C "$WS/repo" branch --show-current
git -C "$WS/repo" log --oneline -3 | cat
git -C "$WS/repo" status --short | head -10
if [ -f "$LOGS/checks.sha256" ]; then
  bad=$(cd "$WS/repo" && shasum -a 256 -c "$LOGS/checks.sha256" 2>/dev/null | grep -v ': OK$')
  echo "--- frozen checks: ${bad:-all OK}"
fi
echo "--- disk free $(df -m / | awk 'NR==2{print $4}') MB"
