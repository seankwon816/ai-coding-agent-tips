# Cap 1M auto-compaction earlier when long sessions drive up token spend

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Claude Code model configuration & env vars docs and tokendoctor README, 2026-12-22

## What goes wrong

On older Claude Code builds (or when a saved `/autocompact 1M` override or legacy `autoCompactWindow` keeps the threshold high), waiting until ~967K tokens to compact pushes two thirds of main-thread spend into requests above 400K context. Since Claude Code 2.1.334, most 1M-window models default to compacting near 400K, yet an existing `autoCompactWindow` entry or a `/autocompact 1M` override still holds sessions above that default, and keeping subagents on the top model can still drive a large share of token spend (39% of 30-day cost in the tokendoctor author's logs). Smaller windows trade token savings for more frequent compaction pauses (median 54 seconds on Opus 5.6 in the same benchmark). Watch the configuration unit difference too: bare numbers in `CLAUDE_CODE_AUTO_COMPACT_WINDOW` are read as raw tokens (`200` means 200 tokens even though `/autocompact 200` means 200,000), and `autoCompactWindow` in `settings.json` expects 100000 to 1000000.

## Fix

Remove any stale `1M` override or cap `autoCompactWindow` at `400000` in `~/.claude/settings.json`, and assign subagents to a smaller model:

```json
{
  "autoCompactWindow": 400000,
  "env": {
    "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"
  }
}
```

In shell scripts or CI launches, pass an integer token count like `400000` (or `400k` on current Claude Code releases) and audit local settings for out-of-range numbers:

```bash
CLAUDE_CODE_AUTO_COMPACT_WINDOW=400k CLAUDE_CODE_SUBAGENT_MODEL=sonnet claude
# From a local clone of this repo (or using the pinned audit.py from README):
python3 -IS scripts/audit_agent_configs.py /path/to/your-project
```

## Source

- https://code.claude.com/docs/en/model-config: "A number with no suffix is read as that many tokens, so `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200` means 200 tokens even though `/autocompact 200` means 200,000."
- https://code.claude.com/docs/en/settings-reference: "Set how full the context window gets before Claude Code compacts automatically."
- https://code.claude.com/docs/en/env-vars: "Set the auto-compact window, which is how full the context gets before compaction, to a token count of `100000` or more."
- https://code.claude.com/docs/en/costs: "compacting a large context is itself a large request."
- https://raw.githubusercontent.com/localixai/tokendoctor/main/plugins/tokendoctor/README.md: "Claude Code compacted only near 967K tokens then, and two thirds of my main-thread cost went to requests with more than 400K in context."
- https://raw.githubusercontent.com/localixai/tokendoctor/main/plugins/tokendoctor/README.md: "Since version 2.1.334 Claude Code compacts near 400K by itself on most models with a 1M window."
- https://raw.githubusercontent.com/localixai/tokendoctor/main/plugins/tokendoctor/README.md: "In my last 30 days they made 39% of all cost."
- https://raw.githubusercontent.com/localixai/tokendoctor/main/plugins/tokendoctor/README.md: "a summary on Opus 5.6 paused the work for 54 seconds (the median of 35)."

---

[All verified fixes & 1-command config auditor](../README.md)
