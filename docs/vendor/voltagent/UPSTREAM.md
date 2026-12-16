# Upstream provenance — VoltAgent subagents

- Source: https://github.com/VoltAgent/awesome-claude-code-subagents
- Installed until 2026-12-17 as omp marketplace plugins (`voltagent-subagents`),
  now vendored into `agent/`.
- Pack versions vendored: biz 1.0.5, data-ai 1.0.2, dev-exp 1.0.3,
  domains 1.0.4, infra 1.0.1, lang 1.0.4, qa-sec 1.1.2, research 1.0.4
- License: MIT (see `LICENSE`)

## How it is vendored

| What | Where | Count |
|---|---|---|
| Hidden specialist skills | `agent/skills/<name>/SKILL.md` | 130 |
| Promoted generalist agents | `agent/agents/<name>.md` | 6 |
| Leads (local, one per pack) | `agent/agents/<area>-lead.md` | 8 |

Conversion rules:

- **Hidden skill:** frontmatter is exactly `name`, `description` (original
  text), `hide: true`; the body is the original, byte for byte. `tools` and
  `model` are dropped — the specialist runs inside its lead with the lead's
  tools. `hide: true` keeps it out of the main session's skill listing; a
  lead loads it with `read skill://<name>`.
- **Promoted agent:** `debugger`, `refactoring-specialist`,
  `performance-engineer`, `devops-engineer`, `documentation-engineer`,
  `research-analyst`. Frontmatter `name`, `description`, `tools` mapped
  Read→read, Write→write, Edit→edit, Bash→bash, Glob→glob, Grep→grep,
  WebSearch→web_search, WebFetch dropped (`read` fetches URLs); no `model`.
- **Dropped:** qa-sec `code-reviewer` and `security-auditor` — local agents
  of the same name take precedence.

Lead ↔ pack: `language-lead`=lang, `platform-lead`=infra,
`quality-lead`=qa-sec, `data-ai-lead`=data-ai, `devex-lead`=dev-exp,
`domain-lead`=domains, `product-lead`=biz, `research-lead`=research. Each
lead's `## Roster` lists exactly its pack's hidden skills, one line each
(the description's first sentence).

## Update procedure

```sh
git clone --depth 1 https://github.com/VoltAgent/awesome-claude-code-subagents.git /tmp/volt
# For each agent file under /tmp/volt/categories/<pack-category>/:
#   - apply the conversion rules above (new agents: decide hidden vs promoted,
#     add a roster row to the pack's lead);
#   - keep every hidden skill in exactly one lead roster.
cp /tmp/volt/LICENSE docs/vendor/voltagent/LICENSE
./import.sh
```
