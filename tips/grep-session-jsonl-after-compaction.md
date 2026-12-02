# Grep the session JSONL transcript after compaction instead of trusting summaries

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** arXiv:2611.39334v1 (You Don't Need Long Context, You Need the Record, 2026-11-29) and Claude Code Official Docs (Memory & CLAUDE.md), 2026-12-02

## What goes wrong

When a coding agent runs `/compact` to shrink a growing session, it pauses work and replaces prior turns with a compressed summary. That summary keeps high-level current state, while quietly dropping almost every exact command, error line, and number from earlier in the run.

In `arXiv:2611.39334v1` (analyzing 1,069 real Claude Code and Codex engineering sessions, 2,236 MB, 170.4k rows, 46.0k shell calls, and 72 compaction points):

- Post-compaction context kept only 6% of exact answers (0% of commands and error lines, 4% of numbers) and 40% of gist answers.
- Across the 72 Claude Code compactions, each compaction paused the agent for a median of 61 seconds (90th percentile 129s, max 206s) at a median 336k tokens.
- On Table 4 (100 Detail recall questions per model family), summary-only recall fell to 23% on Claude Haiku (11% exact), 22% on Claude Sonnet (9% exact), 29% on Codex Luna (11% exact), and 35% on Codex Sol (13% exact).
- Claude Code already prints the raw JSONL transcript path inside its compaction summary, yet without an explicit standing rule Haiku answered 60% and Sonnet 62% of gist questions without opening the transcript. On Codex, 0 of 32 compaction entries named the session file path.
- Stuffing longer context instead of searching did not fix recall: on 50 questions, Haiku with a 186k-token window scored 56% at `$0.24` per question (cold cache) versus 90% with transcript search at `$0.005` per question (48x lower cost).

## Fix

Keep active context short and add a one-line standing rule that forces the agent to search the raw session JSONL transcript before answering questions about earlier work:

1. Add a standing instruction to project-root `CLAUDE.md` (which Claude Code re-reads from disk after `/compact`) or pass it via `--append-system-prompt`:

```markdown
# CLAUDE.md
Compaction summaries drop exact details.
Before answering about earlier work,
grep -F the session JSONL transcript.
Never guess from the summary alone.
```

2. Keep active context lean (8K to 48K tokens) and search the JSONL transcript on demand rather than carrying 186K-token windows across turns.

3. Route historical detail lookups to a smaller model paired with transcript search. On Table 4 of `arXiv:2611.39334v1`, plain JSONL `grep -F` lifted Detail recall to:
   - Claude Haiku: 81% (95% exact, `$0.006/question`), beating Sonnet with summary alone (22% at `$0.073/question`) by +59 percentage points at 12x lower cost.
   - Claude Sonnet: 83% (95% exact, `$0.083/question`).
   - Codex Luna: 77% (81% exact, `$0.003/question`).
   - Codex Sol: 94% (93% exact, `$0.059/question`) once the session transcript path is exposed.

## Source

- https://arxiv.org/html/2611.39334v1: "the post-compaction context held 6% of exact answers and 40% of gist answers."
- https://arxiv.org/html/2611.39334v1: "The agent stopped for a median of 61 s (90th percentile 129 s, longest 206 s), at a median of 336k tokens of context, and 37 of the compactions were triggered automatically."
- https://arxiv.org/html/2611.39334v1: "The retained context preserved current state (60% survival) more often than commands and error lines (0%), numbers (4%) and the other details that led to it."
- https://arxiv.org/html/2611.39334v1: "Haiku (60%) and Sonnet (62%) answered without opening the transcript, and scored 51% and 58% on gist overall."
- https://arxiv.org/html/2611.39334v1: "On 50 questions, Haiku with a median of 186k tokens of context scored 56%, against 90% with search."
- https://arxiv.org/html/2611.39334v1: "The median prompt was 186k tokens and the cost $0.24 per question with a cold cache, against $0.005 for the store."
- https://code.claude.com/docs/en/memory: "Give Claude persistent instructions with CLAUDE.md or AGENTS.md files, and let Claude accumulate learnings automatically with auto memory."

---

[All verified fixes & 1-command config auditor](../README.md)
