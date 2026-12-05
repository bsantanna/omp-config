# Blender MCP (opt-in) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a `blender` MCP server in `agent/mcp.json` that is off unless `BLENDER_MCP_ENABLED` is true/1.

**Architecture:** omp-native `enabled` field holding `${BLENDER_MCP_ENABLED:-false}`; export.sh normalizes it back to that reference so a machine's literal value never lands in the repo.

**Tech Stack:** bash, perl (existing export.sh idioms), omp 19.4.4 mcp.json.

**Spec:** `docs/superpowers/specs/2026-12-05-blender-mcp-design.md`

## Global Constraints

- Server name `blender`; `"command": "uvx"`, `"args": ["--from", "git+https://projects.blender.org/lab/blender_mcp.git@v1.0.3#subdirectory=mcp", "blender-mcp"]`.
- Exact value: `"enabled": "${BLENDER_MCP_ENABLED:-false}"`.
- import.sh is not changed (no prompt for Blender).

## Review Focus

- Live mcp.json with literal `"enabled": true` (boolean) or `"true"` → export rewrites to the `${…}` reference.
- Live mcp.json without a `blender` block → export succeeds, no error, no block added.
- Langfuse rewrite still lands when `blender` block is present (perl block regex must not cross servers).
- `agent/.env` with `BLENDER_MCP_ENABLED=true` → omp loads the server; unset → omp lists it disabled.

---

### Task 1: mcp.json entry + export.sh normalization + docs

**Files:**
- Modify: `agent/mcp.json`, `export.sh` (after the langfuse rewrite block, and the `.env.example` heredoc), `agent/.env.example`, `README.md` ("What travels" row, "Endpoints" section)
- Test: scratch omp homes under the session scratchpad (no test framework in repo)

- [ ] **Step 1: Failing check.** Build a fake omp home `$H` = copy of a minimal `agent/config.yml`, `agent/models.yml`, and an `agent/mcp.json` containing langfuse + `"blender": {"command":"uvx","args":["--from","git+https://projects.blender.org/lab/blender_mcp.git@v1.0.3#subdirectory=mcp","blender-mcp"],"enabled": true}`. Run `./export.sh $H` in a throwaway clone of the repo; assert `grep -F '"enabled": "${BLENDER_MCP_ENABLED:-false}"' agent/mcp.json` → currently FAILS.
- [ ] **Step 2: Implement.** Add the `blender` block to `agent/mcp.json`. In export.sh add a perl rewrite scoped to the `blender` block (same recursive-block regex as langfuse) replacing any `"enabled"` value not already `"${…}"` with `"${BLENDER_MCP_ENABLED:-false}"`, plus a guard that aborts if a non-`${` enabled survives. Add to the `.env.example` heredoc (and the committed file):
  ```
  # Opt-in MCP servers (resolved at runtime by omp; restart omp).
  # BLENDER_MCP_ENABLED=true   # needs uv, Blender 5.1+ and the Blender Lab "MCP" add-on (localhost:9876)
  ```
  README: add Blender to the mcp.json row; add a `BLENDER_MCP_ENABLED` row (`false`, at runtime by omp) and a sentence noting it toggles the server.
- [ ] **Step 3: Pass checks.** Rerun Step 1 (boolean `true`, string `"1"`, no blender block) → enabled normalized / no error; langfuse url still `${LANGFUSE_MCP_URL:-…}`; `jq . agent/mcp.json` valid. `./import.sh $H2` into a scratch home succeeds.
- [ ] **Step 4: Runtime check.** With mcp.json in a scratch project, confirm omp reports blender disabled by default and enabled with `BLENDER_MCP_ENABLED=true` (via `omp -p` asking for MCP status, or code inspection if no non-interactive listing exists — report which).
- [ ] **Step 5: Commit** spec, plan, and changed files: `feat: add opt-in blender-mcp server (BLENDER_MCP_ENABLED)`.
