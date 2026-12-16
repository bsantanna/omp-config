# Interventions

Every action here that stops, restarts, moves or deletes something needs the **user's explicit OK each time**.
Present the choice as numbered options with a recommendation, then wait.

## Board-read gap: the follower ignores the bricks

A kickoff session reads `inputs/bricks-<task>.md` once at start. Bricks hang off the session id, so they can
only be posted after the session starts. If the board didn't exist at that first read, the follower may
conclude "no bricks" and never look again.

Before restarting, check:

- the step log, `reports/<task>/BRICKS.md`: a `- B1 start` line means it picked them up;
- the session's reasoning, for "board does not exist yet … when the file exists";
- `grep -c 'bricks-<task>' <session.jsonl>` and its recent read calls.

The follower often does pick the board up a few minutes later. Restart only when ready bricks have sat
unread past the session's first build step.

To restart, with the user's OK:

1. Make sure the unstarted bricks are exact. Replace any open-ended brick first.
2. `pgrep -fl "omp -p"` and kill **only that PID**, never the driver.
3. The driver resumes with session N+1 and logs `bricks: K not done`. The new session reads the board at
   start, and all `<task>-s*` sessions feed one board.
4. The new session has a new Langfuse session id. Post later bricks on it, and pass its id when you check
   comments.
5. Check for orphaned remote jobs (below).

A lasting fix needs the user to agree to change BRIEF.md or the driver's prompt, for example "re-read the
board after every build or gate step". Don't make that change yourself mid-run. Adding notices to gate
scripts to nudge the follower was refused as undermining oversight; don't go that way.

## Bricks that block

- **Stuck** (`- B<n> stuck`): its dependants never run. Post a new brick id that replaces the path, or repost
  the dependants without the `after`.
- **`fail 1/1`** (tries 1): not marked stuck, so dependants wait forever. Post a new id: "run B<x> and B<y>
  as written".
- **A brick fails twice with the same numbers:** your measurement or model was wrong. Re-measure from the
  real artifact before posting again.

## Reviews and maintainer stops

Know your driver's `do_review` and limits. In the reference driver:

- The reviewer sees only report lines that start exactly with `- disputed: `, and only images on `- look: `
  lines. A dispute written in any other format is invisible, and the next review repeats its findings.
- Approval needs every rubric answer YES and every score ≥ 4.
- After `MAX_REJECTIONS` CHANGES verdicts (4 in the reference driver), the driver stops for the maintainer.

When a finding is wrong, give the follower an evidence brick:

- a lead script that renders a side-by-side sheet (the reference crop over the render, with measured lines);
- a `- look:` line pointing at the sheet;
- a `- disputed:` line in the exact format.

When the driver stops for the maintainer, give the user numbered options: accept as is and land, run another
fix with specific bricks, or stop.

## Landing by hand (after the user picks "land")

Mirror the driver's `land()`:

1. Close the open fix task with a RESULT line saying the maintainer landed it, so the queue doesn't resume
   it.
2. `git -C repo checkout -q <task>`, `git -C repo branch -f main <task>`, `git -C repo checkout -q main`.
3. If the driver commits lead-owned tuned files on landing (for example `scene/look.json`), commit them the
   same way it does.
4. `echo <task> >> $LOGS/landed`, `git -C repo rev-parse main > $LOGS/main.sha`, and append a log line to
   `driver.log` in its format.
5. Restart the driver with its original flags (read them from the first `lead start` line or the
   `ps`/nohup log). It skips landed units and appends the next task.
6. **Pre-measure the next unit now** (SKILL.md) so its first bricks are ready when its session starts.

## Orphaned remote jobs and a dead MCP add-on

The reference run used a Blender on another machine, reached through an MCP add-on and a `bmcp.py`
bridge.

- Killing an omp session or hitting a local timeout does **not** stop remote background jobs. They keep
  running and starve each other, and their stdout is block-buffered, so logs look frozen. Probe read-only
  first: list the bridge's job table with each job's poll status. Terminating them needs the user's OK.
- If the add-on's port still listens but every connection is reset, the add-on died. A UI restart on that
  machine brings it back; that also needs the user's OK. Move files over the bridge's side channel, never
  inside MCP requests or replies, which are size-limited.

## Context limits and handover

- Watch prompt tokens against the driver's `--ctx-limit`. Before the limit, a brick should commit the
  work in progress with a clear message.
- After a handover the new session has a new id. Re-point your monitor and your comments at it.

## Saving lessons

When the user gives steering feedback ("propose two bricks ahead", "steer for success", "you are just
spectating"), save it to memory as feedback with the reason. Also update this skill's references if the
lesson is general.
