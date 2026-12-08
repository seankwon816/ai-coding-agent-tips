# Set CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS to 0 when you only want isolated subagents

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Claude Code Official Documentation (`agent-teams.md`, `sub-agents.md`, `costs.md`), 2026-12-07

## What goes wrong

Leaving `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` in `~/.claude/settings.json` changes ordinary subagent delegation even when you never ask for a team. Whenever Claude spawns a named subagent from the main conversation, Claude Code launches it as a full teammate instead, without a confirmation prompt. Both subagents and teammates share the same agent panel, so the panel alone does not show that a team formed.

That automatic swap has four side effects:

1. **Dropped worktree isolation:** A named call stays an ordinary subagent only if the call itself is a fork or passes `isolation` on the Agent tool call. An `isolation` field inside the subagent's markdown frontmatter does not stop it from becoming a teammate, so it runs in the main session's working directory instead of a separate worktree.
2. **Higher token spend and a 5-minute cache cliff:** Each teammate runs as a separate Claude Code instance with its own context window, reloading `CLAUDE.md`, MCP servers, and skills without inheriting the lead's history. When teammates run in plan mode, agent teams use approximately 7x more tokens than standard sessions, and each active teammate keeps consuming tokens until it exits or the session ends. In-process teammates also fall outside the main conversation's prompt cache TTL bucket, so their cache holds for five minutes by default even on a Claude subscription unless `subagentPromptCacheTtl` is set to `"1h"`.
3. **Permission mode and frontmatter overrides:** If the lead session is in `acceptEdits`, `auto`, or `bypassPermissions` mode, an in-process teammate outside plan mode runs in the lead's mode even if you switch the teammate's status bar to `Manual`. Teammates also ignore `skills` from `.claude/agents/` definitions in both display modes, and in-process teammates ignore `mcpServers` and load your project and user MCP servers instead.
4. **Lost state on resume:** `/resume` and `/rewind` do not restore in-process teammates, so after resuming a session the lead may try to message teammates that no longer exist.

## Fix

Set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `"0"` in `~/.claude/settings.json` unless you specifically need a shared task list and direct peer messaging:

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "0"
  }
}
```

You do not need to restart Claude Code. Saving the file reapplies `env` values to the running session, and the next subagent Claude names launches as a regular subagent. Check project settings, local settings, `--settings` payloads, and managed settings as well, because any `env` entry setting the variable to `"1"` in those files overrides user settings.

Disabling agent teams does not break `SendMessage`: Claude can still name ordinary subagents and resume or message them by name. For lightweight custom subagents in `.claude/agents/`, add `model: haiku` and `omitClaudeMd: true` to frontmatter so they skip loading user, project, and local `CLAUDE.md` files:

```yaml
---
name: fast-reviewer
description: Read-only diff and test checker
model: haiku
omitClaudeMd: true
---
```

## Source

- https://code.claude.com/docs/en/agent-teams.md: "Enabling agent teams also changes ordinary delegation. Claude may name a subagent on its own, and while agent teams are enabled, a subagent that Claude names launches as a teammate, so teams can form even when you didn't ask for one."
- https://code.claude.com/docs/en/agent-teams.md: "Claude Code doesn't ask you to confirm the launch."
- https://code.claude.com/docs/en/agent-teams.md: "Subagents appear in the same agent panel as teammates, so the panel alone doesn't confirm a team formed."
- https://code.claude.com/docs/en/sub-agents.md: "An isolation value in the subagent's frontmatter doesn't prevent it, and the teammate then runs in the main session's working directory."
- https://code.claude.com/docs/en/costs.md: "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode, because each teammate maintains its own context window and runs as a separate Claude instance."
- https://code.claude.com/docs/en/costs.md: "Each active teammate continues consuming tokens until it exits or the session ends."
- https://code.claude.com/docs/en/agent-teams.md: "An in-process teammate's requests fall outside the main conversation's cache TTL bucket, so its cache holds for five minutes by default, including on a Claude subscription."
- https://code.claude.com/docs/en/agent-teams.md: "Switching the teammate to Manual doesn't change that, even if its status bar shows Manual."
- https://code.claude.com/docs/en/agent-teams.md: "Claude Code doesn't apply the definition's skills to a teammate in either display mode. The teammate loads skills from your project and user settings."
- https://code.claude.com/docs/en/agent-teams.md: "An in-process teammate ignores the field and loads MCP servers from your project and user settings."
- https://code.claude.com/docs/en/agent-teams.md: "/resume and /rewind do not restore in-process teammates. After resuming a session, the lead may attempt to message teammates that no longer exist."
- https://code.claude.com/docs/en/agent-teams.md: "You don't need to start a new session: Claude Code reapplies settings-file env values to the running session when you save, and rereads the variable each time Claude spawns a subagent, so the next subagent Claude names launches as a subagent."
- https://code.claude.com/docs/en/sub-agents.md: "SendMessage doesn't require agent teams to be enabled."
- https://code.claude.com/docs/en/sub-agents.md: "To launch one of your own subagents without the user, project, and local CLAUDE.md files, set omitClaudeMd: true in its frontmatter or --agents JSON."

---

[All verified fixes & 1-command config auditor](../README.md)
