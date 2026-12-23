# Methodology and Limitations (2026-12-06 Scan)

## Cohort selection

On December 6, 2026 (22:16 ET / 2026-12-07 03:16 UTC), we ran four read-only GitHub public code searches:

1. `permissions filename:settings.json path:.claude`
2. `mcpServers filename:.mcp.json`
3. `mcpServers filename:mcp.json path:.cursor`
4. `hooks filename:hooks.json path:.cursor`

Those four queries surfaced 370 non-fork, non-archived public repositories after excluding our own repositories and test/example fixture directories. We then sorted candidates by star count and scanned the top 100 repositories (47 to 12,649 stars; 50th repo had 109 stars, 51st had 107 stars, median 108.0 stars; 55 repos with 100+ stars, 2 repos with 1,000+ stars).

## Scanner version transparency

The December 6 scan output recorded `24` rules in its summary metadata, while the December 6 commit (`6ef9f98`) to `scripts/audit_agent_configs.py` brought the repository script to `25` rules (including the Cursor hook check that appeared in the results). Because the exact commit SHA executed during the December 6 run was not stored in the original output header, exact scanner commit identity for that historical run is unrecorded. Future scans will log both the exact scanner commit SHA and per-rule applicability counts.

## Limitations

- **Non-random cohort:** Selecting the top 100 repositories by star count from four specific config queries is a point-in-time case study, not a random sample of all repositories or private enterprise codebases.
- **Observation opportunity varies with file count:** Repositories where 1 to 2 config files were scanned had flags in 4/24 (16.7% raw, 3/24 excluding template secrets); 3 to 4 files had 18/54 (33.3% raw, 17/54 excluding templates); 5 or more files had 15/22 (68.2% raw, 14/22 excluding templates).
- **Static inspection only:** Remote default-branch files cannot reveal developer-local global `.gitignore` rules, `.git/info/exclude`, organization-managed policy overrides, actual MCP server execution, or final multi-stage Docker runtime images.
- **Historical candidate list:** The full list of 370 candidate repositories and per-repository commit SHAs from December 6 were not archived publicly, so external readers can audit the published aggregates via `verify.py` but cannot replay the exact December 6 search snapshot.

## Responsible disclosure and anonymization

To avoid singling out individual maintainers, published files in this directory omit repository names, URLs, file contents, and secret fragments. See [`SECURITY.md`](../../SECURITY.md) for private security reporting and correction requests.
