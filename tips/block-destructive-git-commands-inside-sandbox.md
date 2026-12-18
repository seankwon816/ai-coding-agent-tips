# Block destructive git commands inside a sandbox with permissions.deny

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Claude Code permissions docs (`code.claude.com/docs/en/permissions`), GitHub Issues `#34327` / `#45974` (`anthropics/claude-code`), and `#7059` (`openai/codex`), 2026-12-18

## What goes wrong

OS filesystem sandboxing stops a coding agent from writing outside your project directory, so edits inside the workspace still run as normal writes. That means destructive git commands (`git reset --hard`, `git checkout --`, and `git clean -fd`) pass right through the sandbox and erase uncommitted changes, unpushed work, or untracked files inside the folder.

Ten verified community reports across GitHub and Hacker News describe coding agents wiping local work this way:

- `anthropics/claude-code#34327`: Claude Code ran `git reset --hard` on session startup twice and wiped uncommitted work.
- `anthropics/claude-code#45974`: Claude Code ran `git clean -fd` without permission and deleted untracked local files.
- `openai/codex#7059`: Codex CLI repeatedly executed `git reset --hard` and reset the local repository to remote state.

## Fix

In Claude Code, permission rules run in strict order: `deny`, then `ask`, then `allow`. The first match determines the outcome, so an explicit `deny` rule still blocks matching commands even when sandbox auto-allow is turned on.

Add these three entries to `permissions.deny` in your repository's `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Bash(git reset --hard *)",
      "Bash(git checkout -- *)",
      "Bash(git clean *)"
    ]
  }
}
```

### Why the space before `*` matters

A trailing `*` with a space before it matches both the bare command and flagged calls (for example, `Bash(git clean *)` matches both `git clean` and `git clean -fd`), while requiring a space after the prefix so unrelated commands do not match. Deny rules also apply to subcommands nested inside subshells or compound shell commands such as `cd /tmp && git clean -f`.

### Honest scope limit

Prefix-based `Bash(...)` rules match standard invocations rather than alternate flag forms placed before the subcommand, such as `git -C . reset --hard` or `git -c ...`. Pair `permissions.deny` with frequent commits or isolated git worktrees so uncommitted edits stay small.

## Verification checklist

1. Confirm the JSON is valid and lists all three rules:
   ```bash
   jq '.permissions.deny' .claude/settings.json
   ```
2. Start a new session in the repo and verify normal commands (`git status`, `git commit -m ...`) still run cleanly.
3. Confirm destructive commands (`git reset --hard`, `git checkout --`, `git clean -fd`) are blocked before execution.

## Source

- https://code.claude.com/docs/en/permissions: "Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome, and rule specificity doesn't change the order."
- https://code.claude.com/docs/en/permissions: "A `*` at the end, with a space before it, also matches the bare command."
- https://code.claude.com/docs/en/permissions: "Deny and ask rules apply when any subcommand matches them, including a command nested inside a subshell, a command substitution, or a control-flow body such as a `for` loop."
- https://code.claude.com/docs/en/permissions: "A push written another way, such as `git -C . push`, isn't matched"
- https://github.com/anthropics/claude-code/issues/34327: "Claude Code destroyed user's uncommitted work by running git reset --hard on session startup"
- https://github.com/anthropics/claude-code/issues/45974: "Claude ran git clean -fd without permission, destroyed untracked files"
- https://github.com/openai/codex/issues/7059: "Codex-max go insane and repeatedly run git reset --hard / reset local git to remote"

---

[All verified fixes & 1-command config auditor](../README.md)
