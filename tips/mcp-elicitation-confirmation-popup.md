
# Pause destructive AI tool calls with MCP Elicitation confirmation pop-ups

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Model Context Protocol Specification (`2025-11-25`, Client Elicitation) and Claude Code Official MCP & Hooks Documentation, 2026-12-05

## What goes wrong

Writing `"please ask before deleting"` in a system prompt gives you zero hard stops once a long AI coding session drifts. Prompt text sits inside the same chat context the model is already juggling, so it can only advise the model and cannot freeze a tool call before execution.

In addition, collecting sensitive inputs like OAuth sign-ins, passwords, or payment details directly inside the chat loop leaks secrets through the MCP client and conversation history.

## Fix

Move destructive confirmation out of prompt text and onto the MCP server using **MCP Elicitation** (MCP `2025-11-25` specification). When a risky tool runs, the server pauses mid-call and sends an `elicitation/create` confirmation pop-up directly to the user with explicit `accept`, `decline`, and `cancel` choices.

```json
{
  "method": "elicitation/create",
  "params": {
    "mode": "form",
    "message": "Type repo name to confirm delete",
    "requestedSchema": {
      "type": "object",
      "properties": { "repo": { "type": "string" } },
      "required": ["repo"]
    }
  }
}
```

Apply the three-step confirmation pattern:

1. **Use Form Mode for in-app checks (`mode: "form"`):** Pause destructive actions (such as deleting a repo, dropping a table, or deploying to production) on the MCP server and require structured user confirmation validated against `requestedSchema` before the tool proceeds.
2. **Use URL Mode for sensitive logins (`mode: "url"`):** Route OAuth, API keys, passwords, and payment flows to an external browser page so sensitive data never passes through the MCP client or model context.
3. **Audit decisions with Claude Code hooks:** Wire Claude Code's native `Elicitation` and `ElicitationResult` hooks (exiting `0` with `hookSpecificOutput` JSON) to log approvals or enforce team policy before responses return to the server.

## Source

- https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation: "To request information from a user, servers send an elicitation/create request."
- https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation: "Provide UI that makes it clear which server is requesting information"
- https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation: "Respect user privacy and provide clear decline and cancel options"
- https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation: "For form mode, allow users to review and modify their responses before sending"
- https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation: "For URL mode, clearly display the target domain/host and gather user consent before navigation to the target URL"
- https://code.claude.com/docs/en/mcp: "Claude Code shows a dialog with form fields defined by the server, such as a project name and a due date. Fill in the fields and submit."
- https://code.claude.com/docs/en/hooks: "After a user responds to an MCP elicitation, before the response is sent back to the server"

---

[All verified fixes & 1-command config auditor](../README.md)
