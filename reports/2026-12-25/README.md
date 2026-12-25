# Did anyone tighten their agent config after AI Hulud?

A before and after check of 1,156 public GitHub repositories. Scan date: December 25, 2026 (UTC). Vendor disclosure: SJK Systems builds security and audit software for AI agents.

## Result

AIR Security published its AI Hulud report on December 10, 2026, describing a campaign that spreads through the config files coding agents load. We compared the same repositories before and after that date.

| Window | Flagged repos with new commits | Cleared at least one flag type |
|---|---:|---:|
| Nov 25 to Dec 10 (before) | 190 | 2 (1.1%) |
| Dec 10 to Dec 25 (after) | 178 | 2 (1.1%) |

We saw no measurable change in cleanup. Neither of the 2 repositories that cleared a flag mentioned AI Hulud in the commit messages for the changed file. One removed an example file.

Other findings on December 25:

- 197 of 635 repositories with an MCP config file (31.0%) start at least one MCP server through npx without an exact package version. "@latest" counts as no exact version.
- Among the 126 repositories with 100 or more stars, 17 have a CODEOWNERS file that covers agent config, and 3 name those files explicitly.
- We found none of AIR's published file indicators on the default branches we checked.

## Method

- **Cohort:** the 100 repositories from our December 6 scan, plus 1,056 others found with the same four GitHub code searches. The new group is public, not a fork, not archived, created before December 7, has at least one star, and keeps its agent config at the repository root.
- **Snapshots:** the last default-branch commit before November 25, December 7 03:16, and December 10 00:00 UTC, plus the branch head at scan time.
- **Checks:** the same static checks ran on every snapshot. Possible inline secrets were left out because placeholders cannot be told apart safely. Low-severity notes and reminders to add an ignore line were also left out.
- **Privacy:** `.env` contents were never requested. Repository names are not published.

## Correction to our December 6 numbers

The December 6 report said 12 of 100 repositories started MCP servers without a pinned version. The scanner undercounted for two reasons. It accepted tags such as "@latest" as pinned versions, which hid 4 repositories. It also missed npx launches without the "-y" flag or through a wrapper command, which hid 8 more. The corrected count for the same 100 repositories is 24.

An earlier version of this page, published the same day, gave "@latest" as the only reason. The counts have not changed. The scanner in this repository now catches both cases, and a separately written check gives the same totals: 24 of the original 100, and 197 across all 1,156.

## Limits

- These are static flags. They are not infections, breaches, or proof that a setup is exploitable. Fixing them would not by itself stop AI Hulud.
- The new group was found by searching on December 25. Repositories that deleted their agent config before then would be missing, which could hide some cleanup. The original 100 were chosen on December 6 and do not have this problem: 0 of 16 flagged, active repositories cleared a flag.
- The sample is not random. Most repositories in the new group are small, and one search looks for Cursor hooks, which raises that flag's count. Leaving that rule out gives 2 of 118 after and 2 of 125 before.
- Fifteen days is short, and the period includes holidays. Snapshots use commit dates, which can be changed by an author.
- CODEOWNERS only requires review when branch rules enforce it, and those rules are not visible to us.

Source for the campaign: https://www.air.security/blog-posts/ai-hulud

## Files in this folder

- [`aggregates.json`](aggregates.json): Anonymized counts and sensitivity checks (zero repository names, URLs, or secret fragments).
- [`verify.py`](verify.py): Zero-dependency arithmetic consistency check for `aggregates.json`.
- Prior baseline report and correction log: [`reports/2026-12-06/README.md`](../2026-12-06/README.md).
