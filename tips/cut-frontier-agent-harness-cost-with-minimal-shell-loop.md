
# Cut frontier agent harness cost with a self-timed shell and editable transcript

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Microsoft Research Freehand v2 (`arXiv:2612.02442v2`), 2026-12-11

## What goes wrong

Wrapping frontier coding models in multi-thousand-word system prompts, dozens of specialized wrappers, fixed 30-second command timeouts, and 90% threshold auto-compaction often lowers accuracy while nearly doubling token cost.

Across 5 benchmarks and 191 evaluation rounds in the Freehand v2 study (`arXiv:2612.02442v2`), harness effects flipped by model tier:

- **Lower-tier models** still gained 5.1 to 6.7 points from first-party scaffolding on Terminal-Bench 4 (Codex led Freehand by 5.7 points on GPT-6 Sol, Claude Code led by 6.7 points on Claude Sonnet 5.5, and DeepSeek Harness led by 5.1 points on DeepSeek V4.1 Flash).
- **Frontier models** (GPT-6-astra, Claude Opus 5.5, and Gemini 4 Carbon) scored higher without heavy wrappers in all 11 settings, averaging +5.1 points at 45% lower per-task cost ($3.89 vs. $7.14) while running faster (other harnesses took 17% to 62% longer).
- **Hardcoded short timeouts** caused runaway polling loops: `mini-swe-agent` trailed by 3.5 points on Terminal-Bench 4 because its 30-second cutoff interrupted long builds, turning one optimization run into 334 polling calls across 403 calls for $71.45 (versus 42 calls and $2.47 with a self-timed shell).
- **Heavy file wrappers and behavioral prompts** inflated context and caused false refusals: loading a 78-page SEC 10-K through a dedicated read tool burned 44 calls and 9.09M input tokens ($13.09) compared to 27 calls and 1.16M tokens ($2.66) via shell tools, and swapping Codex's system prompt into Freehand triggered Turn-1 refusals in 10 of 10 runs on a benign structural-biology task.

## Fix

Split harness design by model tier, and separate task execution from OS-level safety boundaries:

1. **Keep structured wrappers for lower-tier models, and strip them for frontier models.** Replace multi-thousand-word prompt prefixes and redundant read/edit wrappers with a short runtime description (~200 words) and a single shell tool inside an isolated container or VM.
2. **Let the model choose per-command timeouts.** Expose an optional `timeout_s` parameter (for example, default 120 seconds, allowed range 1 to 86,400 seconds) so long builds, test suites, or training runs wait in one call instead of polling hundreds of times.
3. **Replace 90% auto-compaction with an editable transcript and per-turn meter.** In ablations, 90% threshold auto-compaction raised cost by 18% on Agents' Last Exam ($2.43 vs. $2.06) without improving accuracy, while models left history untouched on 97.8% to 99.8% of short tasks and pruned stale logs themselves on long runs.
4. **Enforce permissions, network isolation, and spend caps at the container boundary.** Keep hard guardrails outside the prompt so the runtime restricts what the agent can touch without prescribing how it solves the task.

### Minimal frontier harness interface

```text
# Tool schema exposed inside an isolated container or VM
bash(command: string, timeout_s?: integer)
# Default timeout_s: 120 (from config.json), allowed range: 1 to 86,400 seconds

# Per-turn status line appended after each tool result
[harness] turn <t> | context <c> tokens | total in <i> (cached <k>) out <o> | $<d> | <m> min elapsed
```

### Verification checklist

1. Measure your static prompt + tool schema prefix per turn; flag any frontier setup shipping 5K+ static tokens before user input.
2. Confirm long-running builds or test suites can pass an explicit `timeout_s` rather than getting killed at 30 seconds and polled in a loop.
3. Check that large PDFs, logs, or filings are sliced on disk (`pdftotext`, `grep`, `sed`) instead of dumped whole into conversation context.
4. Keep filesystem, network, and spend caps enforced by the container or runtime outside the system prompt.

## Source

- https://arxiv.org/abs/2612.02442: "It outscores the first-party harness of every model (Codex, Claude Code, and Gemini CLI) in all 11 settings, by 5.1 points on average at 45% lower cost, and runs fastest on average: in a controlled side-by-side rerun, each of the other harnesses takes 17-62% longer."
- https://arxiv.org/html/2612.02442v2: "Codex leads Freehand by 5.7 ... Claude Code leads by 6.7 ... DeepSeek Harness leads by 5.1 ... while cutting mean per-task cost by 45% ($3.89 vs. $7.14 ... polls 334 times across 403 calls for $71.45 ... 44 calls totaling 9.09M input tokens, $13.09 ... triggers Turn-1 refusals in 10/10 runs vs. 10/10 passes in unmodified Freehand ... the default timeout is 120 seconds ... between 1 and 86,400 seconds ... while raising per-task cost by 18% ($2.43 vs. $2.06 ... models leave history untouched on 97.8"

---

[All verified fixes & 1-command config auditor](../README.md)
