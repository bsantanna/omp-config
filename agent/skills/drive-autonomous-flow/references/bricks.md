# Leader bricks

A brick is one action and one check. The lead posts it as a Langfuse comment on the follower's session. The
lead's sync (`lead/langfuse_sync.py watch`, run by the driver) writes the board,
`inputs/bricks-<task>.md`, every 45–120 s. The follower logs `- B<n> start|pass|fail|stuck <numbers>` in
`reports/<task id>/BRICKS.md`.

## Posting

`mcp__langfuse__createComment` with:

- `objectType: "SESSION"`;
- `objectId: <omp session id>`, the UUID after the `_` in the session `.jsonl` file name;
- `content`: the brick text.

Don't pass `authorUserId`. Comments are capped at **5000 characters**, so keep bricks compact.

## Header syntax (the sync's regex)

```
^\s*(B\d+)\b(?:\s+after\s+([B\d,\s]+?))?\s*:
```

- `B7:` is ready now.
- `B7 after B6:` or `B7 after B5, B6:` waits until those bricks pass.
- Anything else is **silently dropped**. `B7 now:` was lost this way.
- A later comment with the same id **replaces** the brick. Never replace one the follower has already
  started.
- A reused id that is already done counts as done and never runs again. Number new bricks after the highest
  id on the board.
- Fix tasks (`task-NN-fixK`) share the parent's board, `inputs/bricks-task-NN.md`, and continue its
  numbering. Each fix task has its **own step log**, `reports/task-NN-fixK/BRICKS.md`, so point the monitor
  there.
- A new dependency only lands at the next refresh. Post prerequisites first, under lower numbers.

## Template

```
B<n> after B<m>: (task-NN) <one action, one sentence>.
Lead's measurements: <the facts you measured, with numbers and where they came from>.
Steps, from repo/ (<env such as GATES=../inputs/gates>):
1. <exact edit: file, the old text (found once at HEAD), the new text; or an exact command>
2. ...
check: <the command(s); the exact lines that mean pass>. Log `- B<n> pass` with <which numbers/lines>.
Files you may change: <explicit list>.
tries: 2. Try 2: <the preset alternative value or edit, not "investigate">.
why: <one line: the measured problem and the plan rule behind it>.
```

## Pre-flight (do all of this before posting)

1. **Measure and compute the values yourself.** Give exact numbers, edits and expected results. Never write
   "find", "fit", "detect" or "tune until" for the follower. Each time a brick delegated a method, it caused
   a regression, a stuck brick or a loosened check. Each time it carried lead-computed values, it passed
   first try in under about 40k tokens.
2. **Anchor every edit.** Run `scripts/anchor_once.py repo/<file> '<old text>'` on each old text; it must
   occur exactly once at the current HEAD of the follower's branch.
3. **Read the rules the change passes through:**
   - the frozen checks' thresholds, allow-lists and naming rules;
   - asset pipeline behaviour (an optimizer that reparents or renames nodes);
   - size or triangle limits;
   - the text formats the driver or reviewer parse.

   Show any parsed format verbatim in the brick.
4. **Simulate uncertain outcomes on a real artifact.** Run the real gate on a real frame and post the setting
   that passes, with a preset try-2 value. When a task looks likely to fail, steer to the passing setting. A
   dispute or an "open row" is the last resort.
5. **Ship the check as a lead script**, `inputs/checks/<name>.py|mjs`:
   - It prints one PASS or FAIL line per bar and a final `<NAME> PASS|FAIL` line.
   - It fails if the brick changed any file outside its allowed list.
   - The follower logs that final line verbatim.

   Syntax-check the script, and run it on the current state if the inputs exist.
6. **Name the base commit and the allowed files.**
7. **Fill the gaps the frozen checks leave.** If the plan states a rule the frozen check doesn't enforce, add
   a lead check for it. For example, `check_asset.py` never read `perPropMin` or `perPropMax`, so a lead
   script counts the triangles.
8. **Never invent a bar.** A pass condition comes from the plan, the gates or a measurement of the reference.

## Size and cadence

- After the first diagnosis, prefer one brick that measures, changes and verifies (tries 3) over chains of
  measure-only bricks. Keep measure-only bricks for real unknowns.
- **Two ahead:** while the follower is on B<n>, B<n+1> and B<n+2> should already be on the board with their
  `after` dependencies. Recheck them when B<n> reports, and repost one by id if the result changed the plan.
- Put a **commit brick** in before the session's context runs out (watch prompt tokens against `--ctx-limit`).
- Every few bricks, look at the render next to the reference yourself.

## Failure modes seen

| Symptom | Cause | Fix |
|---|---|---|
| Ready bricks sit unread for 50+ min | The kickoff read the board before it existed | Restart the session (needs user OK); see interventions |
| Dependants wait forever | A brick with `tries: 1` failed and shows `fail 1/1`, not stuck | Post a new id: "run B<x> and B<y> as written" |
| A brick vanished | Its header wasn't `B<n>:` or `B<n> after …:` | Repost with valid syntax |
| The follower passed a brick against its own check | The check was the follower's own, or vague | Ship lead check scripts with a fixed final line |
| A value is tuned outside the plan's range to pass a gate | The brick left the value open | Give the value and its allowed range; the check enforces the range |
| A wrong target is picked (a stripe, a stay line instead of a yard) | A method was delegated | Measure the target yourself and give coordinates |

## Example (shape from a real run; numbers abridged)

```
B30 after B29: (task-08) Extend the far quay wall to the harbour mouth so the top slab no longer floats.
Lead's measurements: ray-casts toward -z at y 2.5 for x 25..325 hit nothing past x 22; the slab top_far
spans x -180..330. quay_front.py checks every hit within 0.6 m of z -129.43.
Steps, from repo/:
1. blender/scripts/terrain.py: after the line `((19.5, 20.7),)),` add
   `(22.0, 330.0, FAR_QUAY_Z, FAR_QUAY_Z - 0.8, 0.05, 5.08, 5.02, 5.28, None, ((61.0, 62.2), (140.0, 141.2), (205.0, 206.2))),`
2. same file: `blocks = _wall_blocks(...)` -> `blocks = [] if x0 >= 22.0 else _wall_blocks(...)`
3. rebuild terrain; `python3 ../inputs/checks/quay_front.py`
check: `QUAY FRONT PASS`; check-size PASS. Log `- B30 pass` with both lines.
Files you may change: blender/scripts/terrain.py, assets/raw/terrain.glb, assets/opt/terrain.glb.
tries: 2. Try 2: z offset 0.6 instead of 0.8.
why: the review saw the slab floating over open water at the mouth (PLAN: quay wall continuous to the mouth).
```

## Lessons from the Fécamp task-09 fixes (2026-12-08)

- **A brick already running does not re-read its text.** Changes for it (stronger disputes, new report lines) must be on the board before it starts. Once it is running, the only reliable channel is a new brick that runs before the RESULT step, and the RESULT step belongs to the last brick.
- **Never repost a failed brick with fewer tries than it has used.** "fail 1/1" reads as exhausted and blocks everything after it. To re-run, post a fresh brick id (ready, no dependency) and repost the next brick `after` it.
- **The follower's board poll often breaks only on `(ready)` or `(start)`.** A "fail 1/2" brick does not wake it, so give it a fresh ready brick.
- **A lead check's allowed-file list must cover every later brick's files** (or diff against the latest commit). Otherwise the follower honestly fails a correct brick.
- **Kill stale bricks when the driver moves to a fix task.** The board is shared across the task family, so an old brick that writes a RESULT would end the new session at once. Replace it under the same id first.
- **Simulate before you brick a visual change.** Paste the intended change into the latest gate capture (painted marks blended with the local background, plus a shadow row) and run the art gate. Pick the variant with margin on the tightest measurements; full-strength pastes double-count texture the render already has.
- **Measure against the painting before you hold or reverse a brick on a visual hunch.** On task-09-fix2 I held delivery because the weed "looked smaller". The painting's clump was smaller still, and B14 had moved toward it on area and raggedness. Bars for any visual check come from the reference, never from "the last render".
- **At each new task's kickoff, check the inputs its Interfaces "Consumes" against the real files before the session reaches them.** On Fécamp task-10 (walking), three earlier units had landed with gaps that would have failed task-10's own checks:
  - town.glb had no colliders: the collection was built but never exported;
  - every stair or slipway collider started away from its quay edge, leaving 0.43–5.28 m jumps;
  - the quay walls ran across the stairs.

  A cheap sampler over the glb (`stairs_check.py`) found all of it in minutes; the follower would have spent a session tuning the walker.
