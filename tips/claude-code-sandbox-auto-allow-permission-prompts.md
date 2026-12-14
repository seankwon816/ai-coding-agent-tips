# Stop Claude Code permission prompts with /sandbox on macOS

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Anthropic Claude Code sandboxing research and Claude Code Bash sandboxing and setup docs, 2026-12-14

## What goes wrong

Claude Code asks for approval on routine shell commands, and repeated prompts interrupt work. Anthropic reports that sandboxing safely reduces permission prompts by 84% in its internal usage. Sandboxing is off until you turn it on.

## Fix

On macOS, turn on Bash sandboxing from the `/sandbox` panel in three steps:

1. Type `/sandbox` in Claude Code and press Enter.
2. On the **Mode** tab, pick a sandbox mode:
   - **Sandbox commands, with auto-allow**: approves most sandboxed Bash commands so you see fewer prompts.
   - **Sandbox commands, with regular permissions**: asks for approval as your permission rules and permission mode say.
3. Check the limits before starting work:
   - Writes: sandboxed commands can write to the folder you started Claude Code in and to a temporary folder that Claude Code creates. Writes anywhere else, such as directly in your home folder, can fail.
   - Network: Claude Code can ask you before a command connects to a website or server you haven't allowed, such as a package registry.

Claude Code saves the sandbox mode you pick in the project's `.claude/settings.local.json` file.

If Claude asks to rerun a command outside the sandbox, read the command before approving. To make Claude Code refuse to start when sandboxing is unavailable, set `sandbox.failIfUnavailable` to `true` in `~/.claude/settings.json`. To set strict sandbox mode, set `sandbox.allowUnsandboxedCommands` to `false` in `~/.claude/settings.json`.

Bash sandboxing is not a full security boundary. Built-in tools such as Read, Edit, and Write run outside the Bash sandbox, so keep permission rules for those tools in place.

## Verification checklist

1. Open `/sandbox` and confirm the Mode tab shows the sandbox mode you picked.
2. Run a normal project build or test command and confirm it runs inside the sandbox.
3. Try a write outside the project folder and confirm it fails or asks first.
4. Check `.claude/settings.local.json` for the saved sandbox mode.

## Source

- https://www.anthropic.com/research/claude-code-sandboxing: "In our internal usage, we've found that sandboxing safely reduces permission prompts by 84%."
- https://code.claude.com/docs/en/sandboxing: "Sandboxing is off until you turn it on."
- https://code.claude.com/docs/en/sandboxing: "commands can write to the folder you started Claude Code in and to a temporary folder that Claude Code creates. Writes anywhere else, such as directly in your home folder, can fail."
- https://code.claude.com/docs/en/sandboxing: "Claude Code can ask you before a command connects to a website or server you haven't allowed, such as a package registry."
- https://code.claude.com/docs/en/sandboxing: "Bash sandboxing isn't a security boundary."
- https://code.claude.com/docs/en/sandbox-setup: "Claude Code saves the sandbox mode you pick in the project's .claude/settings.local.json file."
- https://code.claude.com/docs/en/sandbox-setup: "Claude Code approves most sandboxed Bash commands for you, so you see fewer prompts."
- https://code.claude.com/docs/en/sandbox-setup: "Claude Code asks for approval as your permission rules and permission mode say."
- https://code.claude.com/docs/en/sandbox-setup: "To make Claude Code refuse to start in that case, set sandbox.failIfUnavailable to true in ~/.claude/settings.json."
- https://code.claude.com/docs/en/sandbox-setup: "set sandbox.allowUnsandboxedCommands to false in ~/.claude/settings.json."
