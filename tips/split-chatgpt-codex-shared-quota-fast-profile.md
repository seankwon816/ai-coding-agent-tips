
# Stretch shared ChatGPT and Codex limits up to 20x with a 2-line fast profile

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** OpenAI Help Center (Dec 2026), OpenAI Codex Pricing & Config Docs, and OpenAI Codex Release v0.177.3, verified 2026-12-12, rechecked 2026-12-16

## What goes wrong

Starting December 2026, OpenAI merged ChatGPT and Codex on Plus ($20/mo), Pro, and Business plans into one shared token-based usage allowance. Heavy coding sessions in Codex and everyday prompts in ChatGPT now draw from the same 5-hour pool.

In Codex Release v0.177.3, the bundled default model is `GPT-6.3 Astra`. According to OpenAI's official Codex pricing table for Plus and Standard Business plans, estimated local messages per 5-hour window are:

| Model / Mode | Plus & Standard Business (5-hour local estimate) | Shared bucket impact |
| --- | --- | --- |
| GPT-6.2 Astra | 6 to 50 messages | Very high burn |
| GPT-6.3 Astra (default) | 18 to 150 messages | High burn |
| GPT-6 Luna (`codex -p fast`) | 350 to 3,000 messages | Up to ~20x lighter |
| ChatGPT Instant chat | Does not draw on your allowance | 0 allowance draw |

Leaving the default heavy reasoning model active for routine lint fixes, renames, and test checks drains the shared 5-hour bucket before architecture or debugging work begins.

## Fix

Split routine edits onto a lightweight Codex profile and keep quick Q&A on Instant chat:

1. **Create a 2-line fast profile in `~/.codex/fast.config.toml`:** Set `model = "gpt-6-luna"` and `model_reasoning_effort = "low"`.
2. **Route routine edits through `codex -p fast`:** Layer the fast profile on top of your base `config.toml` for lint fixes, renames, and quick checks, and save default `GPT-6.3 Astra` for complex architecture and hard bugs.
3. **Use ChatGPT Instant chat for quick Q&A and monitor combined usage:** Text chats on Instant are unlimited and do not draw on your allowance. Open `Settings -> Usage` to check your remaining allowance and reset time.

### Copy-paste `~/.codex/fast.config.toml`

```toml
# ~/.codex/fast.config.toml (lightweight routine profile)
model = "gpt-6-luna"
model_reasoning_effort = "low"
```

### Verification checklist

1. Confirm the fast profile loads cleanly without spending tokens:
   ```bash
   codex -p fast debug prompt-input "fix typo"
   ```
2. Run routine edits on the fast profile while keeping base `config.toml` for deep tasks:
   ```bash
   codex -p fast "fix lint in src/auth.ts"
   ```
3. Check your remaining ChatGPT and Codex allowance and reset time in `Settings -> Usage`.

## Source

- https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits: "Starting in December, Plus, Pro, and Business plans' usage allowance will be shared across ChatGPT and Codex"
- https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits: "Text chats on Instant are unlimited and don't draw on your allowance."
- https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits: "Open Settings → Usage to check your remaining allowance and reset times."
- https://developers.openai.com/codex/pricing: "GPT-6.3 Astra 18-150 18-150 GPT-6.2 Astra 6-50 6-50"
- https://developers.openai.com/codex/pricing: "GPT-6 Luna 350-3,000 350-3,000 Local messages and cloud chats share your plan's usage allowance."
- https://developers.openai.com/codex/config-basic: "Your personal defaults live in ~/.codex/config.toml"
- https://developers.openai.com/codex/config-basic: "Tune how much reasoning effort the model applies when supported."
- https://github.com/openai/codex/releases/tag/rust-v0.177.3: "GPT-6.3 Astra is now the default model in the bundled catalog"

---

[All verified fixes & 1-command config auditor](../README.md)
