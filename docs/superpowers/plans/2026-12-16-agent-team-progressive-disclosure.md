# Agent Team with Progressive Disclosure — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cut the omp main session's task-agent listing from ~149 to 25 (11 existing + 6 promoted + 8 leads), with the other 130 VoltAgent specialists vendored as hidden skills loaded on demand by leads, and remove the VoltAgent plugin + migration-script structure.

**Architecture:** VoltAgent agent files are converted once into `agent/skills/<name>/SKILL.md` (`hide: true`) and `agent/agents/<name>.md` (promoted). Eight lead agents carry a roster and load specialists via `read skill://<name>`. The live `~/.omp` is then brought in line (import, uninstall plugins, export) so repo and live config match.

**Tech Stack:** omp 19.7.0 config files (Markdown + YAML frontmatter), bash, ruby (`-ryaml`, for frontmatter validation; PyYAML is not installed).

**Spec:** `docs/superpowers/specs/2026-12-16-agent-team-progressive-disclosure-design.md`

## Global Constraints

- Source of VoltAgent files: `plugins/cache/plugins/voltagent-subagents___voltagent-<pack>___<ver>/agents/*.md` in this repo (read them **before** Task 4 deletes them).
- Promoted (become agents): `debugger`, `refactoring-specialist`, `performance-engineer`, `devops-engineer`, `documentation-engineer`, `research-analyst`.
- Not vendored at all: qa-sec `code-reviewer`, qa-sec `security-auditor` (local agents of the same name win).
- Every other VoltAgent agent (130) becomes a hidden skill.
- Hidden skill frontmatter is exactly three keys: `name`, `description` (original value), `hide: true` (boolean). Body verbatim.
- Promoted agent frontmatter: `name`, `description` (original), `tools` mapped Read→read, Write→write, Edit→edit, Bash→bash, Glob→glob, Grep→grep, WebSearch→web_search, WebFetch→(dropped; `read` fetches URLs). No `model:` key anywhere.
- The 11 existing files in `agent/agents/` are not modified.
- Do not touch `task.maxRecursionDepth`, `task.disabledAgents`, `enabledProviders`, model roles, superpowers, MCP.
- One-off generator/check scripts live in the scratchpad `/private/tmp/claude-501/s/983800133242/scratchpad/`, not in the repo.
- Lead ↔ pack mapping: `language-lead`=lang, `platform-lead`=infra, `quality-lead`=qa-sec, `data-ai-lead`=data-ai, `devex-lead`=dev-exp, `domain-lead`=domains, `product-lead`=biz, `research-lead`=research.

## Review Focus

1. A description containing `: `, `#`, or quotes breaks YAML frontmatter → omp silently drops the skill. Expect every generated file to parse with Ruby YAML, with `name` matching the dir. (Check in Task 1.)
2. `hide` written as a string (`"true"`) → specialist leaks into main listing. Expect `hide` to parse as boolean `true`. (Task 1.)
3. A roster name with a typo or a specialist in no roster → unreachable specialist. Expect roster names ≡ hidden skill dirs, each exactly once. (Task 3.)
4. `import.sh` overwrites live `~/.omp/agent/{agents,skills,commands}` → any live-only change is lost. Expect a clean `./export.sh` diff before importing. (Task 4 step 1.)
5. After uninstall, a stale `voltagent-*` dir or the migrate script reappears via export. Expect `export.sh` twice in a row to leave `git status` clean and no `voltagent`/`migrate-claude-agents` strings outside `docs/`. (Task 4.)

---

### Task 1: Vendor the 130 hidden specialist skills + provenance

**Files:**
- Create: `agent/skills/<name>/SKILL.md` ×130
- Create: `docs/vendor/voltagent/UPSTREAM.md`, `docs/vendor/voltagent/LICENSE`
- Scratch: `$SCRATCH/vendor.sh`, `$SCRATCH/check-skills.rb` (`SCRATCH=/private/tmp/claude-501/s/983800133242/scratchpad`)

**Interfaces:**
- Produces: hidden skill dirs named exactly as the VoltAgent `name:`; `$SCRATCH/packs.tsv` with lines `<pack>\t<name>\t<description>` for every hidden skill (Task 3 builds rosters from it).

- [ ] **Step 1: Write `$SCRATCH/check-skills.rb`** — for each `agent/skills/*/SKILL.md` whose frontmatter has `hide`: parse frontmatter with `YAML.safe_load`; assert keys == `["name","description","hide"]`, `hide == true` (boolean), `name == dir basename`, description non-empty String; body after frontmatter non-empty. Print `OK <count>` or each failure; exit 1 on any failure.
- [ ] **Step 2: Run it** — `ruby $SCRATCH/check-skills.rb 130` (the arg is the expected count of hidden skills) → FAIL: found 0, expected 130.
- [ ] **Step 3: Write and run `$SCRATCH/vendor.sh`** — loops packs, skips the 6 promoted and qa-sec `code-reviewer`/`security-auditor`, writes each SKILL.md: the description is emitted via Ruby `{"name"=>..,"description"=>..,"hide"=>true}.to_yaml` (so quoting is always valid), then `---`, then the original body byte-for-byte. Also writes `$SCRATCH/packs.tsv`.
- [ ] **Step 4: Run check** — `ruby $SCRATCH/check-skills.rb 130` → `OK 130`. Also `ls agent/skills | wc -l` = 130 + 6 pre-existing = 136.
- [ ] **Step 5: Provenance** — `LICENSE` copied from `plugins/cache/marketplaces/voltagent-subagents/LICENSE`. `UPSTREAM.md` in the style of `agent/skills/security-audit/UPSTREAM.md`: source `VoltAgent/awesome-claude-code-subagents`; pack versions (biz 1.0.5, data-ai 1.0.2, dev-exp 1.0.3, domains 1.0.4, infra 1.0.1, lang 1.0.4, qa-sec 1.1.2, research 1.0.4); conversion rules from Global Constraints; promoted and dropped lists; lead ↔ pack mapping; update procedure (clone repo, re-run the conversion described, regenerate rosters, `./import.sh`).
- [ ] **Step 6: Commit** — `git add agent/skills docs/vendor && git commit -m "feat: vendor VoltAgent specialists as hidden skills"`

### Task 2: Promote the 6 generalist agents

**Files:**
- Create: `agent/agents/{debugger,refactoring-specialist,performance-engineer,devops-engineer,documentation-engineer,research-analyst}.md`
- Scratch: `$SCRATCH/check-agents.rb`

**Interfaces:**
- Consumes: source files as in Global Constraints.
- Produces: 17 files in `agent/agents/` (Task 3 adds 8 → 25).

- [ ] **Step 1: Write `$SCRATCH/check-agents.rb`** — for each `agent/agents/*.md`: YAML parses; `name` == basename; description non-empty; no `model` key; every `tools` entry in `%w[read write edit bash glob grep todo web_search]`. Takes expected count as `ARGV[0]`. Exit 1 on failure.
- [ ] **Step 2: Run** `ruby $SCRATCH/check-agents.rb 17` → FAIL (11 files).
- [ ] **Step 3: Generate the 6 files** with the tool mapping (e.g. `research-analyst` → `tools: read, grep, glob, web_search`), frontmatter emitted via Ruby `to_yaml`-safe quoting for description, body verbatim.
- [ ] **Step 4: Run** `ruby $SCRATCH/check-agents.rb 17` → `OK 17`; `git diff --stat agent/agents` shows only the 6 new files.
- [ ] **Step 5: Commit** — `git commit -m "feat: promote six VoltAgent generalists to omp agents"`

### Task 3: Write the 8 lead agents

**Files:**
- Create: `agent/agents/{language,platform,quality,data-ai,devex,domain,product,research}-lead.md`
- Scratch: `$SCRATCH/check-rosters.rb`

**Interfaces:**
- Consumes: `$SCRATCH/packs.tsv` (Task 1); `check-agents.rb` (Task 2).

- [ ] **Step 1: Write `$SCRATCH/check-rosters.rb`** — collects backticked names from the `## Roster` table of every `*-lead.md`; asserts the multiset equals the set of hidden skill dir names (each exactly once, none missing, none extra) and that each lead's roster equals its pack's rows in `packs.tsv`. Exit 1 on failure.
- [ ] **Step 2: Run** it → FAIL (no leads).
- [ ] **Step 3: Generate the leads** from `packs.tsv` using this fixed shape:

```markdown
---
name: <area>-lead
description: Leads the <area words> specialists (<N> on call: <5–6 representative names>…). Give it any <area words> task; it picks and loads the right specialist and does the work.
tools: read, glob, grep, write, edit, bash, todo, web_search
---

You lead a team of <area words> specialists. Their full guidance is not in
your context: each lives in a hidden skill you load on demand.

## Protocol

1. Read the assignment and pick the 1–2 roster entries that fit best.
2. Before acting, `read skill://<name>` for each one you picked.
3. Work by that guidance, using your own tools.
4. End your report with `Specialists used: <names>` (or `none`).
5. If nothing fits, say so and proceed as a careful generalist.

## Roster

| Specialist | When to use |
|---|---|
| `<name>` | <description trimmed to its first sentence, ≤140 chars> |
```

Area words: language=programming-language and framework, platform=infrastructure/cloud/ops, quality=quality, testing and security, data-ai=data and AI/ML, devex=developer-experience and tooling, domain=industry-domain, product=product, business and content, research=research and analysis.

- [ ] **Step 4: Run** `ruby $SCRATCH/check-rosters.rb` → OK, and `ruby $SCRATCH/check-agents.rb 25` → `OK 25`.
- [ ] **Step 5: Commit** — `git commit -m "feat: add eight lead agents with specialist rosters"`

### Task 4: Remove the plugin/migration structure and sync live omp

**Files:**
- Modify: `export.sh:67,86,201,209` (drop `migrate-claude-agents.sh`), `import.sh:78` (same), `README.md` (table rows, verify line, new "Agent team" section)
- Delete (via export): `migrate-claude-agents.sh`, `plugins/cache/{plugins,marketplaces}/voltagent-*`, voltagent entries in `plugins/installed_plugins.json`, `marketplaces.json` content

- [ ] **Step 1: Precondition (live has no unsynced changes)** — run `./export.sh`, then `git status --short -- . ':!.claude'`. Expected: only the Task 1–3 files listed as deleted (` D`), because live doesn't have them yet. Restore them with `git checkout -- agent docs`. If any other path changed, stop and report it to the user before importing.
- [ ] **Step 2: Push repo → live** — `./import.sh` → exits 0 (backups written by the script). `ls ~/.omp/agent/agents | wc -l` = 25.
- [ ] **Step 3: Uninstall live** — for each of the 8 plugins: `omp plugin uninstall voltagent-<pack>@voltagent-subagents`; then `omp plugin marketplace remove voltagent-subagents`; `rm ~/.omp/migrate-claude-agents.sh`. Verify: `omp plugin list` shows no voltagent; `ls ~/.omp/plugins/cache/plugins ~/.omp/plugins/cache/marketplaces 2>/dev/null | grep -c volt` = 0.
- [ ] **Step 4: Edit scripts** — remove `migrate-claude-agents.sh` from the four `export.sh` lines and `import.sh:78` (keep `marketplaces.json` handling). README: drop the `migrate-claude-agents.sh` row; `plugins/` row → "superpowers (manifests, `bun.lock`; npm deps are reinstalled on import)"; `agent/agents/` row → "task agents: 17 visible specialists + 8 leads"; skills row adds "130 hidden VoltAgent specialists (see `docs/vendor/voltagent/`)"; `omp plugin list` comment → `# superpowers`; add `## Agent team` (≤10 lines: main session sees 25 agents; leads load hidden specialists via `skill://<name>`; how to add a specialist: new hidden skill dir + roster row).
- [ ] **Step 5: Export** — `./export.sh` → then `git status --short`: voltagent dirs/migrate script deleted, 25 agents and 136 skills present. Run `./export.sh` again → `git status` unchanged from previous run (idempotent). `git grep -l -e voltagent -e migrate-claude-agents -- ':!docs'` → empty.
- [ ] **Step 6: Live smoke tests (2 model calls)** — `omp -p "List the names of every subagent kind your task tool offers, comma-separated, nothing else."` → 25 names, includes `language-lead`, excludes `typescript-pro`. Then `omp -p "Use the language-lead agent to answer: what does the TypeScript 'satisfies' operator do? Report which specialists it used."` → report contains `Specialists used: typescript-pro`.
- [ ] **Step 7: Commit** — `git add -A && git commit -m "chore: drop VoltAgent plugins and migration script; agents are vendored"` (exclude `.claude/` — it is untracked and unrelated: use `git add -A -- . ':!.claude'`).

### Task 5: Commit spec and plan

- [ ] **Step 1:** `git add docs/superpowers/specs/2026-12-16-agent-team-progressive-disclosure-design.md docs/superpowers/plans/2026-12-16-agent-team-progressive-disclosure.md && git commit -m "docs: agent team progressive disclosure spec and plan"`
