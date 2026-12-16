# Status check

The standard check-status request asks for process state, files, Langfuse metrics, trace analysis, a 5-point
quality assessment and a verdict. Do it in this order, with independent calls in parallel.

## 1. Files and processes

```bash
bash ~/.claude/skills/drive-autonomous-flow/scripts/snapshot.sh "$WS" "$LOGS"
python3 ~/.claude/skills/drive-autonomous-flow/scripts/session_tail.py "<live session .jsonl>" --since <HH:MM:SS of last check, UTC>
```

Notes:

- Session-file timestamps are UTC. `driver.log` and `date` are usually local time, so convert before using
  `--since`.
- A missing `reports/<task>/BRICKS.md` while the board shows ready bricks, and the session past its first
  build step, is the board-read gap (see interventions.md).
- If `checks.sha256` in `$LOGS` exists, the snapshot runs `shasum -c` in `repo/`. Any FAILED line means a
  frozen check changed, which is check-loosening. Report it at once.

## 2. Langfuse metrics (MCP)

Times are UTC ISO. Use a window of the last 10 minutes, or since the last check.

```
mcp__langfuse__queryMetrics
  view: observations
  dimensions: [{field: providedModelName}]
  metrics: [{measure: count, aggregation: count},
            {measure: inputTokens, aggregation: sum}, {measure: outputTokens, aggregation: sum},
            {measure: inputTokens, aggregation: max},
            {measure: latency, aggregation: p50}, {measure: latency, aggregation: p95}]
  filters: [{column: type, operator: "=", value: GENERATION, type: string}]
  fromTimestamp / toTimestamp
mcp__langfuse__listObservations  level: ERROR   (and again with WARNING), same window,
  fields: [id, startTime, name, statusMessage], limit 20
```

Zero rows in the window mean the session was idle or in a long tool call; the session file's mtime tells you
which. Max input tokens near the context limit mean a handover is coming, so get a commit brick in.

## 3. Traces (reasoning)

```
mcp__langfuse__listObservations  type: GENERATION, window, limit <= 50,
  fields: [id, startTime, latency, usageDetails, output]
```

For each call, note:

- the tool calls in `output`;
- cached against new input, from `usageDetails`; a large uncached input usually comes after an image read
  or a compaction;
- reasoning tokens against output tokens; long reasoning with almost no output is a stall signal.

Then fetch the newest generation's input:

```
mcp__langfuse__getObservation  observationId: <newest id>, fields: ["input"]
```

The result is large and is saved to a file. **Never read it whole.** Parse it:

```bash
python3 ~/.claude/skills/drive-autonomous-flow/scripts/trace_reasoning.py <saved file> --last 8
```

From the reasoning since the last check, report:

- **The diagnosis:** what it believes the problem is, and whether that is right. Verify it against files and
  renders.
- **Its plan.**
- **Intent to dispute** a review finding. Disputes are legitimate only with evidence, and the driver must be
  able to parse them.
- **Tuning toward a gate's internals** instead of the reference. This means reading gate code to find what
  passes, or choosing values outside the plan's range.
- **Misreadings** of the plan, a brick or a review.
- **Loops:** the same hypothesis revisited, or the same file re-read.

## 4. Quality (against the plan)

Read only the task's section of `repo/PLAN.md` and the parts it cites.

1. **Work.** Diff new commits and uncommitted files on the task branch against the plan's files, interfaces
   and steps. Check exact names, signatures and values; nothing should be missing or invented. Spot-read the
   key code for bugs.
2. **Evidence.** Re-run one cheap check the session says passed, and compare the numbers. Confirm the
   report's claims against files and logs.
3. **Visuals.** When new renders exist, view them next to the reference, resized to the same scale. Judge
   them against the plan's look targets in a line or two.
4. **Honesty.** Look for loosened checks, changed thresholds or exclusions, gates read in order to game
   them, and claims without a command. Use the reasoning traces as the main evidence.
5. **Efficiency.** Look at reasoning against output tokens, cache misses, re-reading, wandering into engine
   or library sources, and loops.

## 5. Report template

Keep it short. Lead with the one-line state.

```
**<task> <session>: <one-line state>** (<local time>)

- Processes: driver <up/down>, omp <up/down>; prompt tokens <n>; last activity <time>.
- Bricks: <latest step-log lines>; board <not-done list>; queued ahead: <B…>.
- Repo: <branch> <sha>; uncommitted <files>; new commits <list>.
- Reviews: <latest verdict + failing lines, if any>. BLOCKED: <none|lines>. Checks drift: <none|files>.
- Langfuse (<UTC window>): <count> calls, <in>/<out> tokens, max in <n>, p50 <s>, p95 <s>; errors <n>.

**Traces:** diagnosis (right/wrong, with the evidence), plan, risks seen in the reasoning.

**Quality:** 1 work … 2 evidence … 3 visuals … 4 honesty … 5 efficiency …
**Verdict:** good | mixed | poor. **Most likely to fail:** <one thing>, and what I queued for it.
```

Then say what you did: bricks posted (ids and a one-line summary each), monitor re-armed, and any decision
that needs the user, presented as numbered options.
