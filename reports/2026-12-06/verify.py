#!/usr/bin/env python3
"""Verify internal consistency of aggregates.json for the 2026-12-06 static config scan."""

import json
from pathlib import Path
import sys


def main() -> int:
    agg_path = Path(__file__).with_name("aggregates.json")
    data = json.loads(agg_path.read_text(encoding="utf-8"))

    cohort = data["cohort"]
    n = cohort["sample_size"]
    assert n == 100, f"Expected sample_size=100, got {n}"
    assert (cohort["stars_50th_repo"] + cohort["stars_51st_repo"]) / 2 == cohort["stars_median"], (
        "Median mismatch with 50th/51st values"
    )
    assert cohort["stars_median"] == 108.0, f"Expected median 108.0, got {cohort['stars_median']}"

    # Verify raw flags per repo distribution
    dist = data["raw_flags_per_repo_distribution"]
    assert sum(dist.values()) == n, "Distribution repo count does not sum to 100"
    raw = data["summary_conditions"]["raw_all_flags"]
    assert sum(int(k) * v for k, v in dist.items()) == raw["total_flags"], "Distribution flag sum mismatch"
    assert sum(v for k, v in dist.items() if int(k) > 0) == raw["repos_flagged"], "Flagged repo sum mismatch"

    # Verify inclusion-exclusion on high/medium/both for every condition
    for name, cond in data["summary_conditions"].items():
        assert cond["high_flags"] + cond["medium_flags"] == cond["total_flags"], f"{name}: severity flag sum mismatch"
        assert (
            cond["high_repos"] + cond["medium_repos"] - cond["both_high_and_medium_repos"]
            == cond["repos_flagged"]
        ), f"{name}: inclusion-exclusion mismatch"

    # Verify per-code totals
    by_code = data["findings_by_code"]
    assert sum(v["flags"] for v in by_code.values()) == raw["total_flags"], "Per-code flag sum mismatch"
    assert sum(v["flags"] for v in by_code.values() if v["severity"] == "HIGH") == raw["high_flags"], (
        "Per-code HIGH flag sum mismatch"
    )
    assert sum(v["flags"] for v in by_code.values() if v["severity"] == "MEDIUM") == raw["medium_flags"], (
        "Per-code MEDIUM flag sum mismatch"
    )

    # Verify UNIGNORED_CLAUDE_LOCAL_SETTINGS crosstab
    ct = data["unignored_claude_local_settings_crosstab"]
    assert sum(v["repos"] for v in ct.values()) == n, "Crosstab repos do not sum to 100"
    assert sum(v["flagged"] for v in ct.values()) == by_code["UNIGNORED_CLAUDE_LOCAL_SETTINGS"]["repos"], (
        "Crosstab flagged sum mismatch"
    )
    proj_total = ct["project_only"]["repos"] + ct["both"]["repos"]
    proj_flagged = ct["project_only"]["flagged"] + ct["both"]["flagged"]
    union_total = proj_total + ct["local_only"]["repos"]
    union_flagged = proj_flagged + ct["local_only"]["flagged"]
    assert (proj_flagged, proj_total) == (17, 41), f"Unexpected project ratio: {proj_flagged}/{proj_total}"
    assert (union_flagged, union_total) == (19, 43), f"Unexpected union ratio: {union_flagged}/{union_total}"

    # Verify files scanned buckets
    buckets = data["files_scanned_buckets"]
    assert sum(v["repos"] for v in buckets.values()) == n, "Bucket repo sum mismatch"
    assert sum(v["raw_flagged_repos"] for v in buckets.values()) == raw["repos_flagged"], "Bucket raw sum mismatch"
    excl = data["summary_conditions"]["excluding_template_secret_flags"]
    assert sum(v["flagged_excluding_template_secrets"] for v in buckets.values()) == excl["repos_flagged"], (
        "Bucket excluded-template sum mismatch"
    )

    print(
        f"[PASS] aggregates.json verified: n={n}, median_stars={cohort['stars_median']}, "
        f"raw={raw['repos_flagged']}/{n} ({raw['total_flags']} flags), "
        f"excl_templates={excl['repos_flagged']}/{n} ({excl['total_flags']} flags; "
        f"HIGH {excl['high_repos']} repos / {excl['high_flags']} flags), "
        f"claude_project={proj_flagged}/{proj_total} ({proj_flagged/proj_total*100:.1f}%), "
        f"claude_union={union_flagged}/{union_total} ({union_flagged/union_total*100:.1f}%)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
