# Mirror sandbox denyRead rules in permissions.deny and disable unsandboxed retries

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Anthropic sandboxing engineering write-up and Claude Code sandboxing and permissions docs, 2026-11-19

## What goes wrong

OS sandboxing via macOS Seatbelt and Linux bubblewrap cuts Claude Code permission prompts by 84%, which helps teams avoid approval fatigue and `--dangerously-skip-permissions`. Three configuration gaps still leave credential paths exposed even when `"sandbox": { "enabled": true }` is active:

1. `sandbox.filesystem.denyRead` wraps shell subprocesses only. Built-in tools such as `Read`, `Edit`, `Write`, `WebFetch`, and `WebSearch` run outside the sandbox and follow permission rules instead, so a `denyRead` entry does not stop the `Read` tool from opening `~/.ssh` or `~/.aws`.
2. Leaving `sandbox.allowUnsandboxedCommands` enabled allows blocked commands to retry outside the sandbox. In `bypassPermissions` mode, that retry runs without a prompt.
3. Commands listed in `sandbox.excludedCommands` bypass the sandbox completely, and unlocked repository settings can change `autoAllowBashIfSandboxed` or deny entries unless enforced through managed settings.

## Fix

Enable sandboxing, block unsandboxed retries, require startup failure if sandbox dependencies are missing (`failIfUnavailable`), and mirror sensitive `denyRead` paths inside `permissions.deny`:

```json
{
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "autoAllowBashIfSandboxed": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["~/.ssh", "~/.aws"]
    },
    "network": {
      "allowedDomains": ["github.com", "*.npmjs.org"]
    }
  },
  "permissions": {
    "deny": [
      "Read(~/.ssh/**)",
      "Read(~/.aws/**)"
    ]
  }
}
```

Enforce the `sandbox` keys in managed settings so checked-in repository configs cannot loosen them, and scan your project's `.claude/settings*.json` files (from a local clone of this repo, or with the pinned `audit.py` in [README](../README.md)) for unmirrored `denyRead` paths, unsandboxed escape hatches, or `bypassPermissions` defaults:

```bash
python3 -IS scripts/audit_agent_configs.py /path/to/your-project
```

## Source

- https://www.anthropic.com/engineering/claude-code-sandboxing: "sandboxing safely reduces permission prompts by 84%."
- https://www.anthropic.com/engineering/claude-code-sandboxing: "Linux bubblewrap and MacOS seatbelt to enforce these restrictions at the OS level."
- https://code.claude.com/docs/en/sandbox-reference.md: "Claude's file and web tools, such as Read, Edit, Write, WebFetch, and WebSearch, run outside"
- https://code.claude.com/docs/en/sandbox-reference.md: "The command can run with no prompt"
- https://code.claude.com/docs/en/sandbox-admin-config.md: "commands matching an `excludedCommands` entry from you or"
- https://code.claude.com/docs/en/sandbox-admin-config.md: "Require Bash sandboxing with managed settings, limit which settings developers can change, and test your policy."
- https://code.claude.com/docs/en/permissions: "with `Read(./project/**)` allowed and `Read(~/.ssh/**)` denied, a symlink at `./project/key` pointing to `~/.ssh/id_rsa` is blocked"

---

[All verified fixes & 1-command config auditor](../README.md)
