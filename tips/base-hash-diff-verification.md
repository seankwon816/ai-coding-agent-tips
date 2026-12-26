# Verify base commit OIDs and run git apply --check before applying delayed agent edits

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Git Documentation (git-apply & git-update-ref), 2026-12-01, updated 2026-12-26

## What goes wrong

When two parallel agents work on the same repository or an edit sits waiting for human approval, writing a cached full-file buffer back to disk overwrites commits that landed in the meantime. Even non-overlapping edits clobber upstream lines if the agent flushes an entire stale file instead of verifying a patch against the current tree and ref state.

## Fix

Store a unified diff alongside the base `HEAD` commit OID when proposing changes, verify applicability with `git apply --check`, commit on a review branch, and compare-and-swap that branch ref against `BASE_OID` with `git update-ref`:

```bash
# 1. Record the base commit and patch when the agent proposes an edit
BASE_OID="$(git rev-parse HEAD)"
git diff > pending_change.patch

# 2. After approval, confirm the patch still applies cleanly before touching the tree
git apply --check pending_change.patch

# 3. Apply and commit in an isolated worktree or branch, then capture NEW_OID
git apply pending_change.patch
git add -A
git commit -m "Apply approved agent edit"
NEW_OID="$(git rev-parse HEAD)"

# 4. Atomically advance a dedicated feature branch only if it still points to BASE_OID
git update-ref refs/heads/agent-review "$NEW_OID" "$BASE_OID"
```

## Source

- https://git-scm.com/docs/git-apply/2.18.0: "Instead of applying the patch, see if the patch is applicable to the current working tree and/or the index file and detects errors."
- https://git-scm.com/docs/git-update-ref: "possibly dereferencing the symbolic refs, after verifying that the current value of the"

---

[All verified fixes & 1-command config auditor](../README.md)
