# Upstream provenance

- Source: https://github.com/StarKnightt/world-taste
- Path: `skills/world-taste/`
- Commit: `397c8eccdb0a0eb5302373880935e7083ad13c3b` (2026-11-30)
- License: MIT (see `LICENSE`)

All files (`references/`, `scripts/`, `assets/`, `templates/`) are vendored
verbatim except:

- `SKILL.md`, which uses an SDO-compliant `description` in its frontmatter and
  carries one appended `## omp platform mapping` section.
- `templates/valley/src/main.js`, where `const hud = ...` is moved above
  `createDirector(...)` (with a one-line comment). Upstream declares it after
  `director.select()`, whose synchronous `onCut` → `showLabel` reads `hud`, so
  every world opened without `?hud=0` throws `Cannot access 'hud' before
  initialization` (shown as the "needs WebGPU" failure box).
`UPSTREAM.md` and `LICENSE` are local additions. The upstream repo's
top-level `examples/` and `tests/` are not vendored.

## Update procedure

```sh
git clone --depth 1 https://github.com/StarKnightt/world-taste.git /tmp/wt
cp -R /tmp/wt/skills/world-taste/. agent/skills/world-taste/
cp /tmp/wt/LICENSE agent/skills/world-taste/LICENSE
# re-apply the SDO frontmatter description and appended `## omp platform mapping` section in SKILL.md,
# and the `hud` declaration move in templates/valley/src/main.js (unless upstream fixed it), then:
./import.sh
```

Update the commit line above to the new `git -C /tmp/wt rev-parse HEAD`.
Re-check the macOS notes in the mapping section against the new
`scripts/capture.mjs` (ANGLE backend) and `scripts/world-check.mjs`
(headless renderer, flat `--refs` scan); drop any that upstream has fixed.
