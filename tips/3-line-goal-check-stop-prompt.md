# Replace "think step by step" prompts with a 3-line Goal + Check + Stop contract

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** OpenAI Official Reasoning Best Practices and Anthropic Official Claude Prompting Best Practices, 2026-12-03

## What goes wrong

Many users still paste 2024 prompt rituals into modern reasoning models like OpenAI o-series and Claude: instructions such as "think step by step", "explain every step", "double-check everything", and long walls of "NEVER..." rules.

Both official frontier lab guides warn against this pattern:

- OpenAI's Reasoning Best Practices states that instructing reasoning models to "think step by step" may not improve performance and can hinder it, because these models already perform reasoning internally.
- Anthropic's Claude Prompting Best Practices advises using general instructions over prescriptive step-by-step plans, noting that Claude's native reasoning frequently exceeds what a human prescribes.
- Stuffing prompts with long negative rule lists ("NEVER do X") gives the model less useful guidance than explaining why a constraint matters and stating concrete success criteria.

## Fix

Cut bloated 10-line defensive prompt rituals down to a 3-line contract (70% fewer lines) that states the deliverable, one verifiable pass check, and a clear stop condition. This works in ChatGPT, Claude, Cursor, and Codex with no extra tooling:

```text
GOAL:  Build a clean 3-tier pricing table in HTML
CHECK: Mobile-ready, zero horizontal scroll
STOP:  Pause and ask me if any copy is missing
```

1. **GOAL:** Name the exact finished output instead of writing vague requests or micromanaging intermediate reasoning steps.
2. **CHECK:** Give one concrete pass condition the model can verify against instead of generic filler like "double-check everything".
3. **STOP:** State when the model should pause and ask you before guessing missing requirements or inputs.
4. Remove "think step by step", "explain your reasoning", and stacked "NEVER..." micro-rule walls unless a specific downstream constraint requires one (and if it does, state the reason briefly).

## Source

- https://developers.openai.com/api/docs/guides/reasoning-best-practices: "Some prompt engineering techniques, like instructing the model to \"think step by step,\" may not enhance performance (and can sometimes hinder it)."
- https://developers.openai.com/api/docs/guides/reasoning-best-practices: "The models excel at understanding and responding to brief, clear instructions."
- https://developers.openai.com/api/docs/guides/reasoning-best-practices: "Since these models perform reasoning internally, prompting them to \"think step by step\" or \"explain your reasoning\" is unnecessary."
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices: "Prefer general instructions over prescriptive steps. A prompt such as \"think thoroughly\" often produces better reasoning than a hand-written step-by-step plan. Claude's reasoning frequently exceeds what a human would prescribe."
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices: "Provide clear success criteria: Define what constitutes a successful answer to your research question."

---

[All verified fixes & 1-command config auditor](../README.md)
