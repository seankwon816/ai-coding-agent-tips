# Replace bloated AGENTS.md and CLAUDE.md files with path-scoped rules

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** arXiv:2602.11988 (Evaluating AGENTS.md), arXiv:2610.14216 (Cortex: Context Engineering for Coding Agents), and Claude Code Official Docs (Memory & Rules), 2026-12-01, rechecked 2026-12-21

## What goes wrong

Pasting repository overviews, folder conventions, and every past correction into a root `AGENTS.md` or `CLAUDE.md` reloads that entire block on every turn, even when the agent edits an unrelated directory.

Two benchmark papers quantify the penalty:

- In `arXiv:2602.11988` (Evaluating `AGENTS.md` across Claude Code Sonnet 4.5, Codex GPT-5.2 and GPT-5.1 mini, and Qwen Code Qwen3-30B-Coder), LLM-generated repository context files increased average inference cost by 20% on SWE-bench and 23% on CTXbench (`p < 0.001%`) while lowering task resolution in 5 of 8 settings. On CTXbench Table 2, per-task cost rose from `$0.38` to `$0.57` (+50%) on Codex GPT-5.2, `$1.15` to `$1.33` (+16%) on Claude Code Sonnet 4.5, and `$0.13` to `$0.15` (+15%) on Qwen3-30B-Coder.
- In `arXiv:2610.14216` (Cortex), an always-on `SKILL.md` candidate listed on every turn was offered across 198 attempts and opened 0 times (`0/198`).
- In the same Cortex evaluation, keeping root `CLAUDE.md` lean at 559 characters plus path-scoped rules beat a 2,519-character kitchen-sink root file by `+11.1` percentage points.

## Fix

Move directory-specific rules out of the root context file and into path-scoped rule files so they load only when matching files open:

1. Create `.claude/rules/*.md` files with YAML `paths:` globs (or `.cursor/rules/*.mdc` globs in Cursor) for directory-level conventions:

```markdown
---
paths:
  - "src/api/**/*.ts"
---
- Run `npm test` after route edits
- Check auth in `src/auth/jwt.ts`
```

2. Trim root `CLAUDE.md` and `AGENTS.md` under 600 characters of strictly global build, test, and commit commands (remove directory trees and boilerplate repo overviews).

3. Prune unused always-on `SKILL.md` entries that never trigger (`0/198` in Cortex) and keep concrete CLI checks backed by automated tests.

In `arXiv:2610.14216`, path-scoped `.claude/rules/*.md` files with YAML `paths:` headers lifted pass rates by `+55.0` percentage points (`95% CI [+34.1, +74.1]`, `p = 0.0001`) over the no-rules baseline while adding zero always-on text to unrelated turns.

## Source

- https://arxiv.org/abs/2602.11988: "Surprisingly, we find that providing context files does not generally improve task success rates, while increasing inference cost by over 20% on average."
- https://arxiv.org/html/2602.11988: "cost increase of 20% and 23% on average, respectively (see Table 2 )."
- https://arxiv.org/html/2610.14216: "An always-on candidate, a skill listed on every turn, was listed in 198 attempts, likewise in its own sweeps and in the gate test, and opened in none of them."
- https://arxiv.org/html/2610.14216: "the evolved harness beats a harness with no skills or rules by +55.0 points of pass rate (95% CI [+34.1, +74.1], permutation p = 0.0001"
- https://arxiv.org/html/2610.14216: "Always-on characters, in that order: 559, 2,519 and 728."
- https://code.claude.com/docs/en/memory: "Rules can be scoped to specific files using YAML frontmatter with the paths field. These conditional rules only apply when Claude is working with files matching the specified patterns."

---

[All verified fixes & 1-command config auditor](../README.md)
