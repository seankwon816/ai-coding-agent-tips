# Corrections Log (2026-12-06 Static Scan)

## 2026-12-23

Following an independent technical audit of the December 6, 2026 scan materials and the accompanying Dev.to write-up, we made the following corrections:

1. **Static flags vs. runtime failures:** Replaced "failed open silently" framing with "static configuration flags". The scan inspected static config files only and did not observe runtime failures.
2. **`.claude/settings.json` denominator (`19/41` corrected to `17/41` and `19/43`):** Earlier summaries reported `19/41 (46.3%)` for `UNIGNORED_CLAUDE_LOCAL_SETTINGS`. Cross-tabulation showed 2 of those 19 flagged repositories contained only `.claude/settings.local.json` and did not contain `.claude/settings.json`. Within the 41 repositories holding `.claude/settings.json`, the count is **17/41 (41.5%)**; across the 43 repositories holding either `.claude/settings.json` or `.claude/settings.local.json`, the count is **19/43 (44.2%)**.
3. **Median star count (`109` corrected to `108`):** For `n=100`, the 50th repository had 109 stars and the 51st had 107 stars, making the true median **108.0** rather than 109.
4. **HIGH-severity count clarification:** Clarified `24 HIGH` as **24 repositories (31 HIGH-severity flags total)** after excluding 4 template `MCP_INLINE_SECRET` matches.
5. **Scanner rule count transparency:** Noted that the historical scan header listed 24 rules while the current script contains 25 rules, and the exact historical commit SHA was not recorded.
6. **Public verification bundle:** Published [`aggregates.json`](aggregates.json), [`verify.py`](verify.py), [`methodology.md`](methodology.md), and this correction log at a permanent repository URL.
