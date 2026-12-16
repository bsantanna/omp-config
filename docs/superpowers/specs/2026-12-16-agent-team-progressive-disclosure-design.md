# Agent team with progressive disclosure — design

Date: 2026-12-16 · Status: draft for approval

## Intent

omp's main session currently receives ~149 task agents in the `task` tool
description: the 11 in `agent/agents/` plus 138 from the eight installed
`voltagent-*` marketplace plugins (made visible by `migrate-claude-agents.sh`
copying pack-root files into `<pack>/agents/`). That floods every turn's
context and makes agent choice noisy. The goal is a small, varied visible
team, with the long tail of specialists reachable on demand through leads —
and removal of the plugin/migration structure that produced the flood.

## Goals

- Main session sees ~25 agents, not ~149.
- Every VoltAgent specialist stays reachable, via a lead, without appearing
  in the main session's listing.
- VoltAgent content is vendored into this repo (pinned, with provenance),
  like `security-audit` and `inference-optimisation`.
- The plugin-pack + migration-script structure is removed.

## Non-goals

- Rewriting specialist prompt bodies (vendored verbatim apart from
  frontmatter).
- Changing the 11 existing agents in `agent/agents/`.
- Changing `enabledProviders`, model roles, superpowers, or MCP config.

## Anti-goals

- A specialist that can no longer be reached at all.
- Using `task.disabledAgents` for hiding (it also blocks spawning, everywhere).
- Raising `task.maxRecursionDepth` globally just to make leads work.

## Constraints (verified in omp 19.7.0)

- The main session's spawn list is always `*`: every discovered agent is
  listed. No setting narrows it.
- `task.disabledAgents` hides *and* rejects at spawn preflight.
- Skills with frontmatter `hide: true` are omitted from the model's skill
  listing, but `skill://<name>` resolves against all skills, hidden included.
- Skill discovery is one level deep: `agent/skills/<name>/SKILL.md`.
- `task.maxRecursionDepth` defaults to 1: subagents cannot spawn.
- Agent frontmatter uses omp lowercase tool names (`read, glob, grep, write,
  edit, bash, …`). VoltAgent frontmatter has Claude names and
  `model: sonnet`, which does not resolve on the `lan-llm` gateway.
- `export.sh` rebuilds `agent/` and `plugins/` from `~/.omp`; `import.sh`
  does the reverse. Repo and live config must end in sync.

## Approaches

- **A. Leads + hidden specialist skills (chosen).** Visible: existing agents,
  a few promoted generalists, one lead per domain. Specialists become hidden
  skills a lead loads on demand. True progressive disclosure; larger
  restructure.
- **B. Curated visible set + `task.disabledAgents` for the rest.** Simple, but
  no leads, no on-demand loading; disabled agents are unreachable until
  re-enabled by hand.

User picked A, with cleanup of the dysfunctional structure.

## Design

### Visible team (main session, ~25)

1. **Existing 11** in `agent/agents/`, unchanged.
2. **Promoted generalists (6)**, converted to omp agents in `agent/agents/`:
   `debugger`, `refactoring-specialist`, `performance-engineer`,
   `devops-engineer`, `documentation-engineer`, `research-analyst`.
   Chosen to cover debugging, code health, perf, ops, docs and research —
   gaps the existing 11 leave.
3. **Leads (8)**, one per VoltAgent pack, in `agent/agents/`:

   | Lead | Pack | Specialists |
   |---|---|---|
   | `language-lead` | lang | 30 |
   | `platform-lead` | infra | 15 (minus devops-engineer) |
   | `quality-lead` | qa-sec | 14 (minus debugger, performance-engineer, and the two duplicates below) |
   | `data-ai-lead` | data-ai | 13 |
   | `devex-lead` | dev-exp | 14 (minus refactoring-specialist, documentation-engineer) |
   | `domain-lead` | domains | 16 |
   | `product-lead` | biz | 18 |
   | `research-lead` | research | 10 (minus research-analyst) |

### Hidden specialists (130)

Each remaining VoltAgent agent becomes `agent/skills/<name>/SKILL.md`:

```yaml
---
name: <name>
description: <original description>
hide: true
---
<original body, verbatim>
```

`tools` and `model` are dropped: the persona runs inside the lead, with the
lead's tools.

**Name clashes.** `code-reviewer` and `security-auditor` exist both locally
and in qa-sec. The local agents stay; the VoltAgent duplicates are **not**
vendored (my call: the local ones are the ones the feature-dev and
modernization flows were written against).

### Lead behaviour

Each lead's frontmatter: `name`, `description` (names the domain and says
"routes to N specialists"), `tools: read, glob, grep, write, edit, bash,
todo, web_search`, no `spawns`. Body:

1. One paragraph: role — pick the right specialist(s) for the assignment,
   load them, do the work.
2. **Roster**: a table of `name | when to use` (one line each, taken from
   the specialist description, trimmed).
3. **Protocol**: choose 1–2 specialists from the roster; `read
   skill://<name>` for each before acting; follow that guidance as your
   working method; state which specialists you used in the final report; if
   nothing in the roster fits, say so and proceed as a generalist.

Leads do the work in-process rather than spawning (recursion depth stays 1;
also cheaper on a single-gateway setup).

### Provenance

`docs/vendor/voltagent/UPSTREAM.md` (source repo
`VoltAgent/awesome-claude-code-subagents`, per-pack versions from
`installed_plugins.json`, conversion rules above, which agents were
promoted/dropped, update procedure) and `docs/vendor/voltagent/LICENSE`
(MIT, copied from the marketplace cache). Kept outside `agent/` because
`export.sh` rebuilds `agent/` from `~/.omp`.

A small generator script is **not** kept in the repo (non-goal: no
re-sync tooling); the update procedure in UPSTREAM.md describes the
conversion so it can be redone by hand or by an agent.

### Cleanup

- Uninstall the 8 `voltagent-*` plugins and remove the `voltagent-subagents`
  marketplace from live omp (`omp plugin uninstall …`, `omp plugin
  marketplace …`), so `plugins/cache/{plugins,marketplaces}/voltagent-*`,
  their `installed_plugins.json` entries and `marketplaces.json` go away.
- Delete `migrate-claude-agents.sh` (live `~/.omp` and repo) and its
  handling in `export.sh`, `import.sh` and the README table.
- README: update the "What travels" table (agents line describes the team;
  plugins line drops voltagent; skills line mentions hidden specialists),
  `omp plugin list` verify line, and add a short "Agent team" section
  explaining leads and `skill://` loading.
- If `marketplaces.json` ends up empty/absent after uninstall, export/import
  handling of it stays (it's generic), only the migrate script lines go.

### Sync order

Uninstall live → `./export.sh` (snapshot drops plugin dirs) → author agents
and skills in the repo → `./import.sh` (pushes to `~/.omp`) → verify →
`./export.sh` again must produce no diff.

### Verification

- `agent/agents/` contains 25 files; no `model: sonnet`, all tools lowercase.
- 130 `agent/skills/<name>/SKILL.md` with `hide: true`; every name in a lead
  roster has a matching skill dir, and every hidden skill is in exactly one
  roster (script check).
- `~/.omp/plugins/cache/plugins/` has no `voltagent-*`.
- One `omp -p` run asking it to list its task agents shows ~25, no
  specialists.
- One `omp -p` run delegating to `language-lead` with a small TypeScript
  question shows it reading `skill://typescript-pro`.
- Re-export is a no-op diff.

## Left to the builder

- Exact roster wording (trim descriptions to one line).
- Lead description wording.
- Exact `omp plugin` subcommands for uninstall/marketplace removal.
