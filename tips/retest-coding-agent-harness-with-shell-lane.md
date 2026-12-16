# Retest coding-agent harnesses with a one-tool shell lane when models update

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** AI Engineer Code Summit 2026 talk (Philipp Schmid, Google DeepMind) and philschmid.de/code-mode, 2026-12-16

## What goes wrong

Teams keep adding specialized file-read, edit, search, and helper tools to their coding-agent harness to compensate for older model weaknesses. When a stronger model ships, the extra tool definitions and routing rules stay in every request, inflating token usage and cost per task even when pass rates stay flat.

In Philipp Schmid's comparison of four agent harnesses across roughly 350 coding, knowledge-work, and terminal tasks on Gemini 4 Argon:

- **Scores clustered within a narrow band** (69.4% to 74.9%, one run per task per harness), while **per-task cost varied by more than 2x** ($2.33 for Bash plus a media viewer vs. $5.33 for Bash alone; structured harnesses landed at $3.01 and $4.68).
- **Turn-zero setup overhead dropped by 21x**: a mid-2025 16-tool coding agent sent 12.4k tokens of system instructions and tool definitions on every request, while the 2026 one-tool setup (Bash plus an image viewer) sent 574 tokens at turn 0.
- **Stronger models benefit more from tool trimming**: in a recorded billing-code rename demo, Gemini 4 Carbon dropped from 65.3k tokens and 10 model calls with default tools to 28.9k tokens with Bash alone (batching edits into one inline Python call), whereas Gemini 3.5 Flash barely moved (113.7k vs. 112.7k tokens, 22 model calls in both runs). All four runs passed.

## Fix

Whenever you upgrade the underlying model, run a two-lane harness check on a task your agent already solves instead of assuming every legacy wrapper still helps:

1. **Pick one solved repository task** (such as a multi-file parameter rename plus tests) and verify your current setup passes it.
2. **Run two lanes with the same prompt**:
   - **Lane A**: your current multi-tool harness.
   - **Lane B**: one sandboxed shell tool (`Bash`), adding an image viewer only when the task inspects screenshots (`cat screenshot.png` floods context with binary data instead of rendering an image).
3. **Compare more than accuracy**: record pass/fail, model calls, tool calls, total tokens, cache hit rate, and dollars per task.
4. **Keep the leaner setup when pass rate holds**, and keep long-running process handles, log access, and sandbox/permission boundaries outside the prompt.

### Two-lane harness retest template

```text
# Retest on ONE task your agent already solves whenever a new model ships
Task: <multi-file edit + test verification task>
Model: <new model version>

Lane A (current multi-tool harness):
  pass_fail:      <pass|fail>
  turn0_tokens:   <static system prompt + tool schema tokens>
  model_calls:    <int>
  tool_calls:     <int>
  total_tokens:   <int>
  cache_hit_pct:  <pct>
  cost_usd:       <$>

Lane B (sandboxed Bash only, + image viewer if screenshots are needed):
  pass_fail:      <pass|fail>
  turn0_tokens:   <static system prompt + tool schema tokens>
  model_calls:    <int>
  tool_calls:     <int>
  total_tokens:   <int>
  cache_hit_pct:  <pct>
  cost_usd:       <$>

Decision: Keep Lane B if pass_fail holds and tokens/cost drop; keep dedicated tools only where tighter permission boundaries or media viewing require them.
```

## Verification checklist

1. Measure turn-zero static tokens (system prompt plus tool schemas) before and after trimming tools.
2. Confirm both lanes run the same verification suite (linter, type-checker, and tests) and pass.
3. Compare model calls, total tokens, cache hit rate, and dollar cost side by side rather than checking pass rate alone.
4. Ensure any Bash-only lane runs inside a sandbox with explicit filesystem and network boundaries.

## Source

- https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got: "Philipp Schmid compared four agent harnesses on roughly 350 tasks. Their scores looked much the same, yet one cost nearly half as much per task."
- https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got: "A 16-tool coding agent in mid-2025 sent 12.4k tokens of system instructions and tool definitions with every request. Schmid's 2026 one-tool agent sends 574."
- https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got: "With Gemini 4 Argon, Bash alone scored 2.2 percentage points higher than Bash plus view_media but used 39% more tokens and cost $5.33 versus $2.33 per task."
- https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got: "All four runs passed. With Bash alone, 3.5 Flash read files with cat and edited them with inline Python. It still made 22 model calls and 21 tool calls. Switching to Bash barely changed Flash's token use but cut 4 Carbon's from 65.3k to 28.9k."
- https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got: "Retest tools and persistent instructions when the model changes. Track task success alongside turns, token use, cache hits and cost per task so that a capable model's workarounds remain visible."
- https://www.philschmid.de/code-mode: "Instead of forcing the model to trigger tools one at a time across turns, the harness gives the model a single exec(code) tool."

---

[All verified fixes & 1-command config auditor](../README.md)
