# Upstream provenance

- Source: https://github.com/sybil-solutions/inference-optimisation-skill
- Path: `skills/inference-optimisation/`
- Commit: `fda968e7fc1996aa23c67139c755fe541c9d4be0` (2026-11-16)
- License: MIT (see `LICENSE`)

All files (`references/`, `scripts/`, `examples/`) are vendored verbatim except
`SKILL.md`, which uses an SDO-compliant `description` in its frontmatter and
carries one appended `## omp platform mapping` section. `UPSTREAM.md` and
`LICENSE` are local additions.

## Update procedure

```sh
git clone --depth 1 https://github.com/sybil-solutions/inference-optimisation-skill.git /tmp/ios
cp -R /tmp/ios/skills/inference-optimisation/. agent/skills/inference-optimisation/
cp /tmp/ios/LICENSE agent/skills/inference-optimisation/LICENSE
# re-apply the SDO frontmatter description and appended `## omp platform mapping` section in SKILL.md, then:
./import.sh
```

Update the commit line above to the new `git -C /tmp/ios rev-parse HEAD`.
