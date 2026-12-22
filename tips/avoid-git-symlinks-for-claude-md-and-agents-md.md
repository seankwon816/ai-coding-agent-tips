# Use @AGENTS.md import stubs instead of Git symlinks for multi-tool repo instructions

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Git `git-config` Official Documentation (`core.symlinks`), Claude Code Official Memory Documentation, and live audit of 32 public open-source repositories, 2026-12-04, rechecked 2026-12-21

## What goes wrong

Repositories that support both `AGENTS.md` and `CLAUDE.md` often track one file as a Git symlink (`mode 120000`) pointing to the other so maintainers only edit one document.

When a contributor or CI runner clones that repo with `core.symlinks=false` (common on Windows without Developer Mode and on restricted build runners), Git checks out every `120000` symlink as a tiny plain text file containing only the target path string.

In a local reproduction against a 202-line (9,813-byte) `AGENTS.md`:

- Cloning with `core.symlinks=true` gave `CLAUDE.md` as a working symlink (9,813 bytes, 202 lines).
- Cloning with `core.symlinks=false` silently replaced `CLAUDE.md` with a 1-line, 9-byte plain text file whose entire content was the literal string `AGENTS.md`.

Claude Code loads that 9-byte plain file without raising an error, so every repository rule disappears for that checkout. In a December 2026 audit of 32 major open-source repositories with root agent instruction files, 5 repos used mode `120000` Git symlinks while 8 repos avoided the trap with plain `@AGENTS.md` import stubs (`mode 100644`). Only 3 of 32 repos used path-scoped rule directories (`.claude/rules` or `.cursor/rules`), and their root files still had a median size of 15,403 characters (2.15x the 7,169-character median of unscoped repos).

## Fix

Replace any Git symlink (`mode 120000`) with a regular tracked file (`mode 100644`) that imports `AGENTS.md` using Claude Code's `@path/to/import` syntax:

```bash
git rm CLAUDE.md
printf '@AGENTS.md\n' > CLAUDE.md
git add CLAUDE.md
```

Check your tracked root instruction files in CI or locally to confirm none are stored as `120000` symlinks:

```bash
git ls-tree HEAD AGENTS.md CLAUDE.md GEMINI.md .cursorrules
```

Every entry should report mode `100644` (regular file), never `120000` (symlink). Keep the shared root `AGENTS.md` short and move directory-specific guidance into path-scoped `.claude/rules/*.md` (`paths:` frontmatter) or `.github/instructions/*.instructions.md` (`applyTo` frontmatter) so the always-on root file stays compact across tools.

## Source

- https://git-scm.com/docs/git-config: "If false, symbolic links are checked out as small plain files that contain the link text."
- https://code.claude.com/docs/en/memory: "CLAUDE.md files can import additional files using @path/to/import syntax"
- https://code.claude.com/docs/en/memory: "Rules can be scoped to specific files using YAML frontmatter with the paths field. These conditional rules only apply when Claude is working with files matching the specified patterns."

---

[All verified fixes & 1-command config auditor](../README.md)
