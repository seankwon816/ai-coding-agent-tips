# Lock down Codex and Claude Code sandbox defaults, network proxy, and MCP boundaries

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** OpenAI Codex Permissions and Approvals/Security Docs and Claude Code Sandboxing Docs, 2026-12-09

## What goes wrong

Enabling a local coding agent sandbox fences off workspace writes by default, yet both OpenAI Codex and Claude Code leave credential reads, domain allowlists, and non-shell tools exposed unless explicitly locked down.

Three OpenAI Codex configuration traps break `[permissions.<name>]` profiles silently:

1. Any leftover `sandbox_mode` key in a loaded config file, or a `--sandbox` CLI flag, takes precedence and causes Codex to ignore `default_permissions` completely.
2. Setting `network.enabled = true` and listing `[permissions.<name>.network.domains]` does not start the proxy by itself. Without `[features] network_proxy = true`, commands get direct outbound network access and domain rules are ignored.
3. On Linux, WSL, and native Windows (`MXC` or `elevated`), `deny` read globs such as `**/*.env` are enumerated when each sandboxed process starts. Matching files created afterward remain readable to that running process.

In Claude Code (v2.1.341+), enabling the Bash sandbox restricts writes to the workspace and hides common credential locations such as `~/.ssh` and `~/.aws` from sandboxed shell commands, while most of the rest of the machine plus credentials for npm, the GitHub CLI, Git over HTTPS, Docker, Kubernetes, environment variables, macOS Keychain, and `~/.claude.json` stay readable. Worse, the built-in `Read` tool, unsandboxed retries, and non-shell processes can still read `~/.ssh` and `~/.aws` unless mirrored in `permissions.deny`, and failed startup sandbox checks fall back to unsandboxed execution unless `sandbox.failIfUnavailable` is `true`.

In both tools, the OS command sandbox and network proxy wrap spawned shell commands only. Built-in file and web tools (`Read`, `Edit`, `Write`, `WebFetch`, web search), local MCP servers, command hooks, and browser or connector tool calls run outside the shell sandbox boundary.

## Fix

For OpenAI Codex (`config.toml`), remove any `sandbox_mode` key, turn on `features.network_proxy`, deny root reads outside `:minimal` and the workspace, and declare explicit allowed domains:

```toml
default_permissions = "workspace-only"

[features]
network_proxy = true

[permissions.workspace-only]
extends = ":workspace"

[permissions.workspace-only.filesystem]
":root" = "deny"
":minimal" = "read"

[permissions.workspace-only.filesystem.":workspace_roots"]
"**/*.env" = "deny"

[permissions.workspace-only.network]
enabled = true

[permissions.workspace-only.network.domains]
"api.openai.com" = "allow"
```

For Claude Code project settings (`.claude/settings.json` in the repo root, since `.` resolves to `~/.claude` if placed in `~/.claude/settings.json`), disable unsandboxed fallbacks, deny home-directory reads, and mirror sensitive paths in `permissions.deny` so the built-in `Read` tool cannot bypass Bash `denyRead`:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "filesystem": {
      "denyRead": ["~/"],
      "allowRead": ["."]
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

When running untrusted repositories with local MCP servers, hooks, or built-in web tools, run the coding agent process itself inside a container or VM so every tool and child server shares one isolation boundary.

## Source

- https://learn.chatgpt.com/docs/permissions.md: "If `sandbox_mode` appears in any loaded config file, you pass `--sandbox`, or the selected config profile sets `sandbox_mode`, Codex uses those older sandbox settings instead of `default_permissions`."
- https://learn.chatgpt.com/docs/permissions.md: "A profile's `network.enabled = true` permits command network access, but it does not start the network proxy. To enforce profile domain rules, also set `features.network_proxy = true` in `config.toml`"
- https://learn.chatgpt.com/docs/permissions.md: "Without an active proxy, profile domain rules do not restrict direct network access."
- https://learn.chatgpt.com/docs/permissions.md: "On Linux, WSL, and native Windows with MXC or `elevated`, deny-read glob matches are enumerated when each sandboxed process starts. Matching files created afterward are not added to that process's deny list and remain readable if its other permissions allow access."
- https://learn.chatgpt.com/docs/agent-approvals-security.md: "The network proxy filters scripts, programs, and child processes that run inside the local command sandbox. It does not filter web search, app or connector tool calls, MCP server connections, browser or Computer Use activity, Codex cloud tasks, or the client's model and authentication requests."
- https://code.claude.com/docs/en/sandbox-reference.md: "Most files you can read on the computer running Claude Code, including credential files such as `~/.npmrc` and `~/.kube/config`."
- https://code.claude.com/docs/en/sandbox-reference.md: "Sandboxing covers the shell commands Claude runs with the Bash, PowerShell, and Monitor tools, and the programs those commands start. Claude's file and web tools, such as Read, Edit, Write, WebFetch, and WebSearch, run outside"
- https://code.claude.com/docs/en/sandbox-reference.md: "The list applies only to sandboxed commands. Claude's Read tool, unsandboxed retries, and [other things that run outside the sandbox](#what-runs-outside-the-sandbox) can still read these locations."
- https://code.claude.com/docs/en/sandbox-reference.md: "Credentials for npm, the GitHub CLI, Git over HTTPS, Docker, and Kubernetes stay readable, because everyday commands use them."
- https://code.claude.com/docs/en/sandbox-setup.md: "To block Claude's Read tool too, add a [`Read` deny rule](https://code.claude.com/docs/en/permissions#read-and-edit)."

---

[All verified fixes & 1-command config auditor](../README.md)
