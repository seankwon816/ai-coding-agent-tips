# Stop coding agents from pinning stale package versions with a 3-step hook playbook

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** arXiv:2611.23314 (YUL: Bringing Software Supply Chain Security to Coding Agents) and Claude Code Official Docs (Hooks Guide), 2026-11-30

## What goes wrong

When coding agents edit package manifests or workflow YAML files directly from training memory instead of querying live registries, they pin outdated or vulnerable versions.

In the `arXiv:2611.23314` benchmark (60 dependency-aware coding tasks, 720 runs across Maven, GitHub Actions, PyPI, npm, Go modules, and Cargo):

- Claude Opus 5.5 declared a stale package version in 29% of runs (42 of 146) and DeepSeek V4.1 Flash in 39% of runs (54 of 139).
- Both agents wrote stale floating major tags (such as `actions/checkout@v4` when `v7.0.1` was already out) in 100% of GitHub Actions runs (30 of 30 runs each).
- Ecosystems with native installer CLIs (npm, Cargo, PyPI, Go) failed far less often because the agent ran package manager commands that query the live registry instead of guessing version numbers from memory.

Because GitHub Actions workflow YAML has no native package manager CLI, agents fall back to memory every time.

## Fix

Use three deterministic guardrails so package versions come from live registries and stale writes get blocked before they land:

1. Require native CLI installers in your `AGENTS.md` / `CLAUDE.md` rules instead of hand-editing manifests:

```text
Always add or upgrade dependencies through native CLI installers (`npm install`, `cargo add`, `uv add`, `go get @latest`). Do not hand-edit version numbers in manifest files from memory.
```

2. Pin GitHub Actions workflow entries to verified latest release commit SHAs instead of floating major tags:

```yaml
# Avoid floating tags guessed from memory
# uses: actions/checkout@v4

# Pin verified release commit SHAs queried from the live release
uses: actions/checkout@<verified-latest-release-sha> # v7.0.1
```

3. Wire a `PreToolUse` hook on `Write|Edit` in `.claude/settings.json` that checks touched manifest or workflow files against live registries and exits with code `2` on stale tags so Claude Code reads `stderr` and retries automatically:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "check-registry"
          }
        ]
      }
    ]
  }
}
```

In `arXiv:2611.23314`, adding a pre-tool registry hook caused agents to finish on the latest release in 93% of previously stale Claude Opus 5.5 runs (39 of 42) and 96% of previously stale DeepSeek V4.1 runs (52 of 54).

## Source

- https://arxiv.org/abs/2611.23314: "We evaluate YUL on 60 tasks across six ecosystems with Claude Code running Claude Opus 5.5 and OpenCode running DeepSeek V4.1 Flash. Without YUL, Opus declares a stale version in 29% of runs and DeepSeek in 39%, and both declare a stale version in every GitHub Actions run. With YUL, the coding agents end on the latest release in 93% of stale Opus runs and in 96% of stale DeepSeek runs."
- https://arxiv.org/html/2611.23314v1: "An evaluation of yul on 60 tasks and 720 runs, which shows that yul mitigates 93% and 96% of the stale dependency cases."
- https://code.claude.com/docs/en/hooks-guide: "Add a PreToolUse hook to .claude/settings.json that runs the script before any Edit or Write tool call"

---

[All verified fixes & 1-command config auditor](../README.md)
