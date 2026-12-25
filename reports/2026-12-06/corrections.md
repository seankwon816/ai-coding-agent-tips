# Corrections Log (2026-12-06 Static Scan)

## 2026-12-23

Following an independent technical audit of the December 6, 2026 scan materials and the accompanying Dev.to write-up, we made the following corrections:

1. **Static flags vs. runtime failures:** Replaced "failed open silently" framing with "static configuration flags". The scan inspected static config files only and did not observe runtime failures.
2. **`.claude/settings.json` denominator (`19/41` corrected to `17/41` and `19/43`):** Earlier summaries reported `19/41 (46.3%)` for `UNIGNORED_CLAUDE_LOCAL_SETTINGS`. Cross-tabulation showed 2 of those 19 flagged repositories contained only `.claude/settings.local.json` and did not contain `.claude/settings.json`. Within the 41 repositories holding `.claude/settings.json`, the count is **17/41 (41.5%)**; across the 43 repositories holding either `.claude/settings.json` or `.claude/settings.local.json`, the count is **19/43 (44.2%)**.
3. **Median star count (`109` corrected to `108`):** For `n=100`, the 50th repository had 109 stars and the 51st had 107 stars, making the true median **108.0** rather than 109.
4. **HIGH-severity count clarification:** Clarified `24 HIGH` as **24 repositories (31 HIGH-severity flags total)** after excluding 4 template `MCP_INLINE_SECRET` matches.
5. **Scanner rule count transparency:** Noted that the historical scan header listed 24 rules while the current script contains 25 rules, and the exact historical commit SHA was not recorded.
6. **Public verification bundle:** Published [`aggregates.json`](aggregates.json), [`verify.py`](verify.py), [`methodology.md`](methodology.md), and this correction log at a permanent repository URL.

## 2026-12-25

During the follow-up 1,156-repository before-and-after rescan ([`reports/2026-12-25/README.md`](../2026-12-25/README.md)), we identified an undercount in the December 6 `MCP_UNPINNED_NPX` check:

1. **Unpinned MCP `npx` count (`12/100` corrected to `24/100`):** The December 6 scanner reported `12 of 100` repositories under `MCP_UNPINNED_NPX`. It treated floating tags such as `@latest` as pinned versions (4 repositories hidden) and missed npx launches without `-y` or through a wrapper command (8 more). The corrected count for the original 100-repository cohort is **24 of 100**. The frozen December 6 `aggregates.json` snapshot is preserved as scanned, and the December 25 follow-up report uses the corrected exact-version check.
