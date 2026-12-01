# Lock agent rules and skills folders against self-edits with permissions.deny and immutable flags

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** macOS 26.2 (`chflags`), Claude Code Permissions & Permission Modes Docs, 2026-11-29

## What goes wrong

Coding agents with file edit or shell access can modify `AGENTS.md`, `CLAUDE.md`, or `.claude/skills/` during a long session, poisoning every run that follows. Setting `chmod 444` on those files stops direct overwrites, shell redirects, and `os.truncate`, blocking only 3 of 8 local mutation vectors in our macOS test. Because POSIX rename and unlink depend on parent directory permissions, `mv -f`, `rm -f && cp`, `sed -i ''`, and dropping new files into `.claude/skills/` all bypass `chmod 444` silently.

## Fix

Layer deterministic tool deny rules in `.claude/settings.json` (covering both rule files and flag-changing shell commands) with OS-level immutable flags on the rule files and skills directory:

```json
{
  "permissions": {
    "deny": [
      "Edit(./AGENTS.md)",
      "Edit(./CLAUDE.md)",
      "Edit(./.claude/skills/**)",
      "Edit(./.claude/settings.json)",
      "Bash(chflags *)",
      "Bash(chattr *)",
      "Bash(chmod *)"
    ]
  }
}
```

Lock the files and `.claude/skills/` directory at the OS level so atomic renames and new skill drops fail with `Operation not permitted`:

```bash
# macOS (blocks 8/8 tested write, mv, rm, sed -i, and new-file vectors)
chflags uchg AGENTS.md CLAUDE.md .claude/skills .claude/skills/*

# Unlock temporarily before running git merge or editing rules yourself
chflags nouchg AGENTS.md CLAUDE.md .claude/skills .claude/skills/*

# Linux equivalent (requires root / CAP_LINUX_IMMUTABLE)
sudo chattr +i AGENTS.md CLAUDE.md .claude/skills .claude/skills/*
```

Trade-off to keep in mind: `git merge` and `git checkout` cannot replace a `uchg`-locked file until you run `chflags nouchg` first. Keep a short lock/unlock helper script outside the agent's writable path or unlock only during deliberate rule updates.

## Source

- https://code.claude.com/docs/en/permissions: "Deny rules prevent Claude Code from using the specified tool. Rules are evaluated in order: deny, then ask, then allow."
- https://code.claude.com/docs/en/permission-modes: "Deny rules block in every mode, including bypassPermissions."
- https://man.freebsd.org/cgi/man.cgi?query=chflags&sektion=1: "uchg , uchange , uimmutable set the user immutable flag (owner or super-user only)"

---

[All verified fixes & 1-command config auditor](../README.md)
