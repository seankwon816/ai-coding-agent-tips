# Lock Claude Code permissions with deny rules instead of manual prompts

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Anthropic Auto Mode Study (n=1,053), Claude Code Best Practices Docs, and Claude Code Permissions Docs, 2026-11-28

## What goes wrong

Clicking "Approve" on every coding agent prompt feels safe until repetition turns it into muscle memory. In Anthropic's study of permission prompts, developers approved 97% of prompts automatically. When Anthropic injected dangerous commands in a blind test of 1,053 reviewers, manual human review caught only 13.6% (143 of 1,053), while the Auto Mode classifier blocked 89% (937 of 1,053) of the same commands.

Human catch rates also decay as a session runs longer: reviewers blocked about 17% of dangerous commands early in a session, dropping to about 5% after 50 or more prior prompts. Across sessions, 6.3% of manually approved sessions contained an unintended harmful action compared to 2.4% with Auto Mode. Putting "never read `.env` or run `rm -rf`" in `CLAUDE.md` is not enough either, because prompt instructions are probabilistic and can be skipped under long context.

## Fix

Pair Auto Mode with deterministic `permissions.deny` rules in `.claude/settings.json` so hard boundaries execute inside the harness before the classifier or tool runs:

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Bash(rm *)",
      "WebFetch"
    ]
  }
}
```

Use a 3-step permission hardening checklist on every repo:

```text
1. Keep Auto Mode enabled
   - Replaces fatigued manual clicking (13.6% catch) with consistent automated
     screening (89% catch; 6.3% -> 2.4% unintended harmful sessions).

2. Lock hard boundaries in .claude/settings.json permissions.deny
   - Rules evaluate in strict order: deny -> ask -> allow (first match wins).
   - Block secret reads (Read(./.env), Read(./.env.*)), destructive shell
     calls (Bash(rm *)), and unintended outbound fetches (WebFetch).

3. Apply the reversibility test to separate prose from harness rules
   - Reversible mistakes (naming, formatting, test style) -> CLAUDE.md.
   - Irreversible actions (secret leaks, recursive deletes, external calls) ->
     permissions.deny or a deterministic hook.
```

## Source

- https://claude.com/resources/articles/auto-mode-default-in-claude-code: "users approve 97% of permission prompts in Claude Code ... testers caught the dangerous command just 13.6% of the time (143 of 1,053), while auto mode blocked 89% of the same commands (937 of 1,053) ... they blocked about 17% of dangerous commands early in a session, dropping to about 5% after 50 or more prior prompts ... 6.3% of manually approved sessions contained a harmful action the user hadn't explicitly asked for, compared to 2.4% of auto mode sessions"
- https://code.claude.com/docs/en/best-practices: "Claude did something that must never happen in this repo, or skipped a step that must always happen. A prompt alone can't guarantee either of those. ... this can be a hook, a deny rule, or a managed setting. Claude Code applies this every time, no matter what the model decided to do."
- https://code.claude.com/docs/en/permissions: "Deny rules prevent Claude Code from using the specified tool. Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome ... Read(./.env)"

---

[All verified fixes & 1-command config auditor](../README.md)
