# Nest worktree.bgIsolation inside the worktree object in settings.json

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Claude Code Docs (Worktrees & Settings Reference), 2026-12-01

## What goes wrong

Putting `"bgIsolation": "none"` or `"baseRef": "head"` at the top level of `.claude/settings.json` does nothing because Claude Code reads both keys only under the nested `"worktree"` object. Background sessions still demand `EnterWorktree` or refuse edits in your main checkout when `permissions.blockWritesOutsideWorkingDirectories` is enabled.

## Fix

Nest both `bgIsolation` and `baseRef` inside `"worktree"` in `.claude/settings.json`:

```json
{
  "worktree": {
    "bgIsolation": "none",
    "baseRef": "head"
  }
}
```

## Source

- https://code.claude.com/docs/en/worktrees: "Claude Code refuses a background session's edits in your main checkout until the session calls EnterWorktree"
- https://code.claude.com/docs/en/settings-reference: "worktree.bgIsolation"

---

[All verified fixes & 1-command config auditor](../README.md)
