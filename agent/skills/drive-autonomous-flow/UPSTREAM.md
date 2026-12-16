# Upstream provenance

- Source: the Claude Code personal skill `~/.claude/skills/drive-autonomous-flow/` (not in a git repo)
- Snapshot: files dated 2026-12-08 (SKILL.md 20:07, references/bricks.md 22:28)
- License: the user's own work

All files (`references/`, `scripts/`) are vendored verbatim except `SKILL.md`,
which uses an SDO-compliant `description` in its frontmatter and carries one
appended `## omp platform mapping` section. That section translates the
Claude Code specifics the verbatim references still use: `~/.claude/skills`
paths, `mcp__langfuse__*` tool names (in omp, `mcp__langfuse_*` direct MCP tools,
which need `tools.commands: false` in `agent/config.yml`), saved large results
(omp: `read` with a jq `?q=` query on the spill), the Monitor tool and memory.
`UPSTREAM.md` is a local addition.

## Update procedure

The mapping tells omp sessions to save lessons into `references/`, so the
omp copy can gain text the Claude copy lacks. Diff before copying and carry
any omp-only lessons across (or back to the Claude copy) first:

```sh
S=~/.claude/skills/drive-autonomous-flow
diff -r "$S/references" agent/skills/drive-autonomous-flow/references
cp -R "$S/references" "$S/scripts" agent/skills/drive-autonomous-flow/
# copy the body of $S/SKILL.md (after its frontmatter) over the body here, keeping this
# frontmatter description and the appended `## omp platform mapping` section, then:
./import.sh
```

Update the snapshot line above. If the new references name other Claude Code
tools (`mcp__langfuse__<tool>`, Monitor, ScheduleWakeup, memory), add their
omp equivalents to the mapping section; check each MCP tool's argument names against its schema in omp.
