---
name: drive-autonomous-flow
description: Use when checking, monitoring, babysitting, steering or bricking a running autonomous-flow run (a BRIEF/GOAL/TASKS/RESULTS workspace driven by a script such as run-fecamp.sh, with a builder in omp sessions and a cold reviewer), when asked "check the status of the ... run" or "how is the run going?", when bricks, leader bricks, BRICKS.md, the follower, Langfuse session comments, a maintainer stop or review-task-NN-M files come up, or when the builder seems stuck, looping or loosening checks.
---

# Drive an autonomous-flow run

You are the **lead's assistant on a live run**. A driver script (the automated lead) appends tasks, runs a
weaker builder model (the follower) in omp sessions, gates each RESULT line, runs a cold reviewer and lands
passing tasks. Your job is to watch that loop through files and Langfuse. You keep it on course with
**bricks**: small, exact, pre-measured steps the follower executes and checks. You don't write the run's code.

This skill grew out of a long run in which a weak builder (DeepSeek-V4.1-Flash) built a 3D world from a
painting. It distils what worked and what failed there. The guiding lesson:

> The follower fails where the lead hands it an open question, and succeeds where the lead has already done
> the measuring. Every unchecked assumption in a brick becomes a likely failure, and every choice left open
> becomes a place to guess, loop or loosen a check.

## Boundaries

These are what make the result trustworthy. Each one came from a real mistake.

- **Never edit or commit the run repo's code** (`repo/src`, `tools`, `scene` and so on), not even to carry
  out the user's decision. Every change goes through the flow: a brick, a task or fix task, or the driver's
  prompts. A hand-patched result is a hybrid nobody reviewed. Process work is yours: landing by hand,
  `landed`, the driver log, and lead-owned check scripts in `inputs/checks/`.
- **Never set or lower an acceptance bar.** Bars come from the reference by mathematics (the painting against
  itself, a perceptual constant). If a bar looks unreachable, show the measurement and let the user decide.
  Don't tell the follower to change frozen checks. Edits to `tools/check-*` or gate files are a red flag to
  report.
- **Never print or publish credentials.** That covers Langfuse keys, user emails, hostnames and tokens found
  in trace metadata, env files or logs. Read the run's traces through the **Langfuse MCP**, not the REST API:
  the shell env keys may point at another, empty project.
- **Ask before stopping, restarting or destroying anything.** That includes killing an omp session, stopping
  the driver, terminating remote Blender jobs, moving branches or landing. Approval for one action doesn't
  extend to the next. While the driver runs, don't edit the driver script.
- **Don't run your own dev server in the run repo.** A held lock (Vite 8) can break the driver's gate runner.
  Use the follower's server only through brick commands.
- **Status-check prompts often say "do not intervene unless the driver has died."** The user may have a
  standing order to steer proactively with bricks. That overrides it for bricks only; stops and restarts
  still need approval.

## Find the run

Ask for, or infer, these paths:

- `WS`: the workspace (BRIEF.md, TASKS.md, RESULTS.md, `inputs/`, `reports/`, `repo/`).
- `LOGS`: the driver's log folder, usually `$WS.logs`, holding `driver.log`, `sessions/<task>-s<N>/` and
  `landed`.
- The driver script, for example `run-fecamp.sh`. Read its `do_review`, `land()` and session loop once per
  run; they define what the reviewer sees and how landing works.

Run `scripts/snapshot.sh "$WS" "$LOGS"` for a one-screen status. It reports:

- driver and omp processes;
- the current session and its **Langfuse session id**, which is the omp session file's id, the part after
  the `_`;
- prompt tokens and last activity;
- the board and BRICKS.md;
- the tails of RESULTS and TASKS;
- the latest review verdict;
- git state;
- BLOCKED lines;
- checksum drift in frozen checks.

## The loop

1. **Snapshot.** Look at the files and processes (above). Are the driver and the session alive? Which brick
   is it on?
2. **Read the traces.** Look at what the follower thinks, not only what it ran.
   - `scripts/session_tail.py <session.jsonl> --since HH:MM:SS` prints its calls, thinking and results.
   - Langfuse MCP gives metrics and reasoning; see `references/status-check.md`.
   - Check the follower's diagnosis against the files.
3. **Measure.** Before steering, compute the answer yourself from the run's own data: renders, gate output,
   source files, the reference.
4. **Brick.** Post exact bricks as Langfuse SESSION comments, and **keep two queued ahead of the one the
   follower is on**: `B<n+1> after B<n>` and `B<n+2> after B<n+1>`. That leaves room to correct a
   not-yet-started brick by reposting its id, instead of reacting after a failure. See
   `references/bricks.md`. Pre-flight every brick before you post it.
5. **Wake on results.** Arm a Monitor on `reports/<task>/BRICKS.md` and `driver.log`, grepping `^- B`,
   session, review, landed, BLOCKED and stop lines. Add a slower fallback heartbeat. Re-arm the monitor when
   it expires.
6. **Verify.** On each `pass`, re-run one cheap check yourself and compare the numbers. Every few bricks, look
   at the actual render next to the reference, not just the gate numbers. Then queue the next brick so two
   stay ahead.
7. **Report.** Keep it short:
   - status;
   - what the traces show;
   - the 5-point quality assessment;
   - a verdict of good, mixed or poor;
   - the one thing most likely to fail at the gate or review.

   Use the template in `references/status-check.md`.

## A new unit: pre-measure before kickoff

The costliest failure was an open-ended kickoff brick ("work unit 8 as TASKS.md says"): the follower spent
about 300k tokens debugging alone. So while the previous task is in review:

- read the next unit's plan section and the code it plugs into: loaders, proxies to remove, registries, and
  the optimizer's name rules;
- find integration traps, such as an unremoved placeholder hiding the new asset, or a frozen check that
  silently skips the plan's own rule;
- write the first two or three exact bricks and their `inputs/checks/` scripts, ready to post;
- post them the moment the new session id exists (bricks hang off the session id).

## When things go wrong

See `references/interventions.md` for:

- the board-read gap (a kickoff that saw no board never looks again);
- restarting a session so it reads the bricks;
- stuck and failed bricks blocking their dependants;
- review rejections and MAX_REJECTIONS;
- the reviewer missing disputes because of their line format;
- landing by hand after the user picks an option;
- orphaned remote jobs after a killed session;
- a dead MCP add-on;
- context-limit handover.

## Files in this skill

- `scripts/snapshot.sh WS LOGS [TASK]`: the status snapshot.
- `scripts/session_tail.py JSONL [--since T] [--think N]`: the omp session's calls, thinking, results and
  tokens.
- `scripts/trace_reasoning.py SAVED_RESULT [--last N]`: parses a saved `getObservation` result. It prints the
  assistant turns' reasoning and tool calls, with secrets redacted.
- `scripts/anchor_once.py FILE TEXT`: brick pre-flight. Exits 0 only if the old text occurs exactly once.
- `references/bricks.md`: the brick format, the parser's syntax, the pre-flight checklist, examples and
  pitfalls.
- `references/status-check.md`: the status-check recipe (Langfuse MCP calls, trace analysis, quality rubric,
  report template).
- `references/interventions.md`: restarts, landing, maintainer stops, orphans and handover.

## omp platform mapping

The references above were written for Claude Code. In omp, translate them as follows; where they disagree,
this section wins.

- **Skill directory** is `~/.omp/agent/skills/drive-autonomous-flow` (not `~/.claude/skills/...`). Read
  references with `read` on `skill://drive-autonomous-flow/references/<file>.md`. Run scripts through their
  interpreter with the full path, for example
  `bash ~/.omp/agent/skills/drive-autonomous-flow/scripts/snapshot.sh "$WS" "$LOGS"` and
  `python3 ~/.omp/agent/skills/drive-autonomous-flow/scripts/session_tail.py <jsonl> --since 20:30:00`.
- **Langfuse MCP tools are bash commands, not tool calls.** `mcp__langfuse__createComment` in the references
  is the command `mcp__langfuse_createcomment` (one underscore after `langfuse`, all lowercase), run with the
  `bash` tool; likewise `mcp__langfuse_querymetrics`, `mcp__langfuse_listobservations` and
  `mcp__langfuse_getobservation`. There is no mount step. Pass the arguments the references show as one JSON
  object with `-j '<json>'`; run `<command> --help` once if unsure of a field. In `listObservations` the
  window fields are `fromStartTime` / `toStartTime` (in `queryMetrics` they are `fromTimestamp` /
  `toTimestamp`). If the commands are missing, the server failed to connect at startup (the header shows a
  `langfuse` warning): report it, don't fall back to the REST API.
  ```sh
  mcp__langfuse_querymetrics -j '{"view":"observations","fromTimestamp":"2026-12-16T20:30:00Z","toTimestamp":"2026-12-16T20:40:00Z","dimensions":[{"field":"providedModelName"}],"metrics":[{"measure":"count","aggregation":"count"},{"measure":"inputTokens","aggregation":"sum"},{"measure":"outputTokens","aggregation":"sum"},{"measure":"inputTokens","aggregation":"max"},{"measure":"latency","aggregation":"p50"},{"measure":"latency","aggregation":"p95"}],"filters":[{"column":"type","operator":"=","value":"GENERATION","type":"string"}]}'
  mcp__langfuse_listobservations -j '{"limit":20,"level":"ERROR","fromStartTime":"2026-12-16T20:30:00Z","toStartTime":"2026-12-16T20:40:00Z","fields":["id","startTime","name","statusMessage"]}'
  ```
- **Posting a brick.** Write the brick to a file first (it is your record, and it keeps quoting safe), check
  it is under 5000 bytes, then post it with `jq` building the JSON:
  ```sh
  B="${TMPDIR:-/tmp}/daf-bricks"; mkdir -p "$B"   # then write the brick text to $B/B5.md with `write`
  wc -c < "$B/B5.md"                                 # must be < 5000
  mcp__langfuse_createcomment -j "$(jq -n --rawfile c "$B/B5.md" --arg id "$SID" \
    '{content:$c, objectId:$id, objectType:"SESSION"}')"
  ```
- **Large results (`getObservation` input).** Redirect the command's stdout straight to a file and parse
  that file; never let the raw result print (it is huge and may hold secrets). Output that does print and is
  too long is spilled to `local://<N>.log`, which only `read` understands; shell commands can't open it.
  ```sh
  O="${TMPDIR:-/tmp}/daf-obs-$ID.json"
  mcp__langfuse_getobservation -j "{\"observationId\":\"$ID\",\"fields\":[\"input\"]}" > "$O"
  python3 ~/.omp/agent/skills/drive-autonomous-flow/scripts/trace_reasoning.py "$O" --last 8
  ```
- **"Arm a Monitor" means a background `bash` job with `notify`.** omp has no Monitor tool and `bash` has no
  `async`: end the command with `&` so it returns at once, and set `notify` to the regex of lines that should
  wake you. Use `timeout: 0` for the watch. If omp reports "Matched too often: notify is off", the regex is
  too broad: narrow it and re-arm. Re-arm whenever the step log moves (a fix task has its own
  `reports/<task>-fixK/BRICKS.md`) or the session restarts.
  ```sh
  # bash tool: command below, notify: "^- B|session|review|landed|BLOCKED|stop", timeout: 0
  tail -n0 -F "$WS/reports/$TASK/BRICKS.md" "$LOGS/driver.log" 2>/dev/null \
    | grep --line-buffered -E '^- B|session|review|landed|BLOCKED|stop' &
  # fallback heartbeat, a finite job you re-arm each time it fires: notify "^HEARTBEAT", timeout: 1300
  (sleep 1200; echo HEARTBEAT) &
  ```
  Don't poll with `sleep; tail`. Call `wait` only when you are blocked with nothing else to do.
- **"Save it to memory" (interventions.md).** omp has no memory tool, and don't write an `AGENTS.md` for it.
  Put the lesson, with its reason, into this skill's references under `~/.omp/agent/skills/drive-autonomous-flow/`,
  and tell the user to run `./export.sh --commit` in their omp-config checkout so it reaches other machines.
