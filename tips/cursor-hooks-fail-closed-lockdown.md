# Set failClosed: true on Cursor and Grok Build gating hooks so guard errors block instead of failing open

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Cursor / Grok Build Official Agent Hooks Documentation (`docs.grok.com/build/agents-window/hooks`, redirected from `cursor.com/docs/agent/hooks`), 2026-12-06

## What goes wrong

In `.cursor/hooks.json`, every pre-execution guardrail hook (`beforeShellExecution`, `beforeMCPExecution`, `beforeReadFile`, `beforeTabFileRead`, `beforeSubmitPrompt`, `preToolUse`) defaults to `failClosed: false`.

If your policy script crashes, times out, hits a missing binary, or exits with a non-zero code other than `2`, the editor logs the error and lets the shell command, file read, or MCP tool call run anyway. That means a broken safety check silently turns into an open door.

## Fix

Set `"failClosed": true` explicitly on every security-critical pre-execution hook in `.cursor/hooks.json` (and keep a short `timeout` so stalled scripts fail closed cleanly instead of hanging):

```json
{
  "version": 1,
  "hooks": {
    "beforeShellExecution": [
      {
        "command": ".cursor/hooks/block-dangerous-shell.sh",
        "timeout": 10,
        "failClosed": true
      }
    ],
    "beforeMCPExecution": [
      {
        "command": ".cursor/hooks/check-mcp-call.sh",
        "timeout": 10,
        "failClosed": true
      }
    ],
    "beforeReadFile": [
      {
        "command": ".cursor/hooks/block-secret-reads.sh",
        "timeout": 5,
        "failClosed": true
      }
    ]
  }
}
```

Then run the zero-dependency local auditor against your project folder (from a local clone of this repo, or with the pinned `audit.py` in [README](../README.md)) to flag any pre-execution hook in `.cursor/hooks.json` that omits `failClosed: true` (alongside Claude Code `PreToolUse` hooks missing `onFailure: "block"`):

```bash
python3 -IS scripts/audit_agent_configs.py /path/to/your-project
```

## Source

- https://docs.grok.com/build/agents-window/hooks: "hook failures (crash, timeout, non-zero exit code, no output) block the action instead of allowing it through."
- https://docs.grok.com/build/agents-window/hooks: "Crashes, timeouts, and non-zero exit codes other than 2 are logged and the read is allowed through by default. Set failClosed: true on the hook definition to block the read on those failures too."
- https://adversa.ai/blog/top-ai-coding-agent-security-resources-december-2026/: "Workspace Trust is off by default, hooks default to failClosed: false"

---

[All verified fixes & 1-command config auditor](../README.md)
