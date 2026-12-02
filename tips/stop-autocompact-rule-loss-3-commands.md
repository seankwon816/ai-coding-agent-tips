# Stop Claude Code auto-compact from wiping path rules with three commands

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Claude Code Official Docs (Context Window, Model Configuration, Hooks Guide, Best Practices), 2026-12-01

## What goes wrong

On native 1M-window models, Claude Code compacts near 400K tokens by default (or at about 967K tokens when using `/autocompact 1M`). When automatic compaction fires mid-refactor, only a bounded slice of working context survives:

- Claude Code re-reads at most five recently modified files after compaction.
- Any file over 5,000 tokens returns as a bare path reference (`Referenced file`) without its body content.
- Path-scoped rules and nested `CLAUDE.md` files load into message history when their trigger files are read or edited, so compaction summarizes them away. Only project-root `CLAUDE.md` and unscoped rules re-inject cleanly from disk.

Leaving automatic compaction to fire at large thresholds means long sessions lose scoped constraints and large file contents right when edits get complex.

## Fix

Pair three official guardrails so context stays tight and project rules reload deterministically after every compaction:

1. Lower the auto-compact ceiling early by running `/autocompact 200k` inside your session or setting `autoCompactWindow` in `~/.claude/settings.json`:

```json
{
  "autoCompactWindow": 200000
}
```

2. Compact intentionally at task boundaries with explicit focus instructions instead of letting an automatic summary guess what to keep:

```text
/compact keep auth.ts paths and failing tests
```

3. Add a `SessionStart` hook with `"matcher": "compact"` in your project `.claude/settings.json` so critical rules print straight to stdout and re-enter context after every compaction:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "compact",
        "hooks": [
          {
            "type": "command",
            "command": "cat .claude/compact-rules.md"
          }
        ]
      }
    ]
  }
}
```

Keep rules that must survive compaction either in project-root `CLAUDE.md` (unscoped) or in the file printed by your `SessionStart` compact hook.

## Source

- https://code.claude.com/docs/en/model-config: "Current models with a native 1M window compact near 400K tokens by default or later in some cases. ... compaction runs at about 967K tokens. ... run /autocompact with a value ... set autoCompactWindow in a settings file, such as \"autoCompactWindow\": 200000 in ~/.claude/settings.json"
- https://code.claude.com/docs/en/context-window: "Right after compaction, Claude Code re-reads up to five of the files Claude has read or edited in the session, choosing the ones modified most recently. A file over 5,000 tokens comes back as a path reference without its content, shown as Referenced file instead of Read. Path-scoped rules and nested CLAUDE.md files load into message history when Claude reads, writes, or edits their trigger file, so compaction summarizes them away with everything else."
- https://code.claude.com/docs/en/hooks-guide: "Use a SessionStart hook with a compact matcher to re-inject critical context after every compaction. Claude Code adds plain text your command writes to stdout to Claude's context. ... Add this to .claude/settings.json in your project root"
- https://code.claude.com/docs/en/best-practices: "/compact with a focus, like /compact keep the API changes and the test commands"

---

[All verified fixes & 1-command config auditor](../README.md)
