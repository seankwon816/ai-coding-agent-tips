# 100 Public AI Coding Agent Repositories: Static Configuration Scan (2026-12-06)

This folder holds the corrected aggregate summary, methodology, correction log, and arithmetic verification script for our December 6, 2026 read-only static scan of 100 public GitHub repositories containing Claude Code, MCP, or Cursor configuration files.

**Scope note:** This scan inspected static configuration files on public default branches only. We did not run agents against these repositories and did not observe runtime failures or confirmed live secret leaks.

## Verified summary

Of 100 public repositories selected by star count from four GitHub configuration searches (47 to 12,649 stars, median 108 stars):

- **Raw static scan:** 37 of 100 repositories triggered at least one static flag (59 flags total: 35 HIGH across 28 repos, 24 MEDIUM across 15 repos; 6 repos had both).
- **Excluding 4 template/placeholder secret flags (`MCP_INLINE_SECRET`):** 34 of 100 repositories had at least one static configuration flag (55 flags total: 31 HIGH across 24 repos, 24 MEDIUM across 15 repos; 5 repos had both).
- **Sensitivity to `.gitignore` and `Dockerfile` static rules:** Because a remote default-branch scan cannot observe developer-local global `.gitignore` files, `.git/info/exclude`, or whether a multi-stage `Dockerfile` copies `.claude/` into its final runtime stage, the table below also reports counts with those static rules separated.

| Aggregation condition | Repos flagged | Total flags | HIGH (repos / flags) | MEDIUM (repos / flags) | Both HIGH & MEDIUM |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Raw static scan | 37 / 100 | 59 | 28 / 35 | 15 / 24 | 6 |
| Excluding 4 template `MCP_INLINE_SECRET` flags | 34 / 100 | 55 | 24 / 31 | 15 / 24 | 5 |
| Also excluding `UNIGNORED_CLAUDE_LOCAL_SETTINGS` | 22 / 100 | 36 | 10 / 12 | 15 / 24 | 3 |
| Also excluding `DOCKER_COPY_EXPOSES_CLAUDE_SETTINGS` | 21 / 100 | 32 | 7 / 8 | 15 / 24 | 1 |

## Flags by rule code

| Rule code | Severity | Repos flagged | Total flags | Scope note |
| :--- | :---: | :---: | :---: | :--- |
| `UNIGNORED_CLAUDE_LOCAL_SETTINGS` | HIGH | 19 | 19 | 17/41 (41.5%) of repos with `.claude/settings.json`; 19/43 (44.2%) of repos with `.claude/settings.json` or `.claude/settings.local.json`. Cannot verify developer global gitignore. |
| `MCP_UNPINNED_NPX` | MEDIUM | 12 | 17 | `npx -y` entries in `.mcp.json` or `.cursor/mcp.json` without an `@` suffix as scanned on Dec 6. **2026-12-25 correction:** that scanner treated floating tags like `@latest` as pinned and missed npx launches without `-y` or through a wrapper; the corrected check raises this cohort to **24 / 100** (see [`corrections.md`](corrections.md) and [`reports/2026-12-25/README.md`](../2026-12-25/README.md)). |
| `DOCKER_COPY_EXPOSES_CLAUDE_SETTINGS` | HIGH | 4 | 4 | `Dockerfile` uses `COPY . .` or `ADD . .` without `.claude/` in `.dockerignore`; final built image contents were not inspected. |
| `PERMISSIONS_BROAD_ALLOW_WILDCARD` | HIGH | 4 | 4 | 4/41 (9.8%) of repos with `.claude/settings.json` declare `Bash`, `Bash(*)`, or `WebFetch(*)` in `permissions.allow`. |
| `MCP_AUTO_APPROVE_ALL_PROJECT_SERVERS` | HIGH | 3 | 3 | Declares `enableAllProjectMcpServers: true`. |
| `CURSOR_HOOK_FAIL_OPEN` | MEDIUM | 2 | 4 | 2/4 repos with `.cursor/hooks.json` omit `failClosed: true` on 4 gating hooks. |
| `PRETOOLUSE_MISSING_ONFAILURE_BLOCK` | MEDIUM | 1 | 1 | Blocking `PreToolUse` command hook omits `onFailure: "block"`. |
| `PERMISSIONS_BYPASS_DEFAULT` | HIGH | 1 | 1 | Committed `.claude/settings.json` declares `defaultMode: "bypassPermissions"`. |
| `SANDBOX_EXCLUDED_COMMANDS` | MEDIUM | 1 | 1 | Declares `sandbox.excludedCommands` entries. |
| `CLAUDE_ENV_READ_NOT_DENIED` | MEDIUM | 1 | 1 | `.env` file observed alongside Claude settings without `Read(./.env)` in `permissions.deny`. |
| `MCP_INLINE_SECRET` *(separated)* | HIGH | 4 | 4 | Manual inspection showed template/placeholder strings rather than confirmed live keys. |

Fourteen additional rules in `scripts/audit_agent_configs.py` produced 0 flags in this cohort. Zero flags does not prove absence of risk because applicability varies by config file presence.

## Cross-tabulation of `UNIGNORED_CLAUDE_LOCAL_SETTINGS`

| Files observed on default branch | Repos | Flagged |
| :--- | :---: | :---: |
| `.claude/settings.json` only | 37 | 14 |
| `.claude/settings.local.json` only | 2 | 2 |
| Both files | 4 | 3 |
| Neither file | 57 | 0 |
| **Total** | **100** | **19** |

## Verify the aggregates locally

```bash
python3 reports/2026-12-06/verify.py
```

Running `verify.py` checks every sum, severity split, cross-tabulation, and cohort statistic inside [`aggregates.json`](aggregates.json). Note that verifying these published aggregates checks arithmetic consistency only; re-running the original GitHub code search would yield a different live repository list over time.

## Files in this folder

- [`aggregates.json`](aggregates.json): Anonymized counts, distributions, and cross-tabulations (zero repo names, URLs, or secret fragments).
- [`verify.py`](verify.py): Zero-dependency verification script for `aggregates.json`.
- [`methodology.md`](methodology.md): Search queries, filtering rules, scanner version notes, and cohort limitations.
- [`corrections.md`](corrections.md): Dated log of corrections made on 2026-12-23 and 2026-12-25.
