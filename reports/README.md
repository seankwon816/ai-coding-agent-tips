# Empirical Reports and Corrections Index

This directory holds our anonymized public GitHub static configuration scans, verification scripts, and dated correction records.

Vendor disclosure: SJK Systems builds security and audit software for AI agents.

## Published Studies

| Study | Scan Date (UTC) | Sample | Headline Verified Counts | Scope & Caveats | Files |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [1,156-Repo Before-and-After Study](2026-12-25/README.md) | 2026-12-25 | 1,156 public repos (100 original + 1,056 added) | `2 / 190` (1.1%) active flagged repos cleared a flag before Dec 10 vs `2 / 178` (1.1%) after Dec 10; `197 / 635` (31.0%) repos with MCP configs used `npx` without an exact version; `17 / 126` 100+ star repos had CODEOWNERS coverage (`3` explicit); `0` AIR IoC matches | Non-random code-search sample; 15-day holiday window; static flags only (not runtime exploits or breaches). See open schema note below for `flags_dec25` entries `UNIGNORED_CLAUDE_LOCAL_SETTINGS` (57) and `CLAUDE_LOCAL_INLINE_SECRET` (1). | [`README.md`](2026-12-25/README.md), [`aggregates.json`](2026-12-25/aggregates.json), [`verify.py`](2026-12-25/verify.py) |
| [100-Repo Baseline Static Scan](2026-12-06/README.md) | 2026-12-06 | 100 public repos (top 100 by stars from 370 candidates; median 108 stars) | `37 / 100` raw (59 flags); `34 / 100` excluding 4 template `MCP_INLINE_SECRET` matches (24 HIGH repos / 31 HIGH flags, 55 flags total); `17 / 41` (41.5%) `.claude/settings.json` repos (`19 / 43`, 44.2% union) missing repo `.gitignore` rule; **`MCP_UNPINNED_NPX` corrected from `12 / 100` to `24 / 100`** on 2026-12-25 | Static default-branch files only; cannot observe developer-global gitignore or built Docker image contents; historical scanner commit SHA was not recorded; `24 / 100` overlaps other flags so it does not add linearly to `34 / 100`. | [`README.md`](2026-12-06/README.md), [`aggregates.json`](2026-12-06/aggregates.json), [`methodology.md`](2026-12-06/methodology.md), [`corrections.md`](2026-12-06/corrections.md), [`verify.py`](2026-12-06/verify.py) |

## Corrections Summary

All dated corrections and arithmetic relationships are tracked in [`corrections.json`](corrections.json) and verified by [`verify_corrections.py`](verify_corrections.py):

1. **2026-12-23 (Baseline framing, denominators, and median):**
   - Clarified static configuration flags vs runtime failures.
   - Corrected median stars for `n=100` from `109` to `108.0` (midpoint of 50th repo `109` and 51st repo `107`).
   - Corrected `UNIGNORED_CLAUDE_LOCAL_SETTINGS` denominator from `19/41 (46.3%)` to `17/41 (41.5%)` for `.claude/settings.json` repos (`19/43`, `44.2%` including two local-only repos).
   - Clarified HIGH-severity count after removing 4 template secret matches as `24` repos (`31` HIGH flags).
2. **2026-12-25 (`MCP_UNPINNED_NPX` undercount on the Dec 6 cohort):**
   - Original Dec 6 scan reported `12 / 100` repositories under `MCP_UNPINNED_NPX`.
   - Follow-up audit found the Dec 6 scanner missed `+4` repositories using floating tags such as `@latest` and `+8` repositories launching `npx` without `-y` or via a wrapper command (`12 + 4 + 8 = 24 / 100`).
   - Frozen `2026-12-06/aggregates.json` is preserved as originally scanned; cite `24 / 100` alongside [`2026-12-06/corrections.md`](2026-12-06/corrections.md) and [`2026-12-25/README.md`](2026-12-25/README.md).
3. **Open reconciliation note (`2026-12-25/aggregates.json` `flags_dec25` table):**
   - `2026-12-25/README.md` notes that possible inline secrets and ignore-line reminders were left out of the before/after comparison, while `flags_dec25` in `2026-12-25/aggregates.json` retains `UNIGNORED_CLAUDE_LOCAL_SETTINGS: 57` and `CLAUDE_LOCAL_INLINE_SECRET: 1`.
   - Frozen published aggregates are preserved unmodified; do not conflate the `flags_dec25` table entries with the filtered `before` (`190`) and `after` (`178`) comparison denominators without verifying against the raw scan record.

## Verify Locally (Safe Under `python3 -O`)

```sh
python3 -O reports/verify_corrections.py
python3 reports/2026-12-06/verify.py
python3 reports/2026-12-25/verify.py
```

These checks validate internal arithmetic and cross-file consistency across the published aggregate JSON files. They do not re-fetch live GitHub repositories.
