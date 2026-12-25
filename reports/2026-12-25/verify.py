#!/usr/bin/env python3
"""Verify internal consistency of aggregates.json for the 2026-12-25 before/after scan."""

import json
from pathlib import Path
import sys


def main() -> int:
    agg_path = Path(__file__).with_name("aggregates.json")
    data = json.loads(agg_path.read_text(encoding="utf-8"))

    n = data["repos"]
    assert n == 1156, f"Expected repos=1156, got {n}"
    assert data["original_cohort"] + data["new_cohort"] == n, "Cohort split mismatch"
    assert (data["original_cohort"], data["new_cohort"]) == (100, 1056), "Unexpected cohort split"

    assert data["control"]["flagged_active"] == 190 and data["control"]["cleared"] == 2
    assert data["after"]["flagged_active"] == 178 and data["after"]["cleared"] == 2
    assert data["sensitivity"]["all|control"][0] == data["control"]["cleared"]
    assert data["sensitivity"]["all|control"][2] == data["control"]["flagged_active"]
    assert data["sensitivity"]["all|after"][0] == data["after"]["cleared"]
    assert data["sensitivity"]["all|after"][2] == data["after"]["flagged_active"]

    assert data["mcp_no_exact_version"] == data["flags_dec25"]["MCP_NO_EXACT_VERSION"] == 197
    assert data["repos_with_mcp_file"] == 635
    assert data["mcp_no_exact_version"] <= data["repos_with_mcp_file"] <= n

    stars100 = data["stars100"]
    assert stars100["owner_explicit"] <= stars100["owner_covered"] <= stars100["repos"] <= n
    assert (stars100["repos"], stars100["owner_covered"], stars100["owner_explicit"]) == (126, 17, 3)
    assert data["ioc_repos"] == 0

    for label, triple in data["sensitivity"].items():
        cleared_cat, cleared_item, denom = triple
        assert 0 <= cleared_cat <= cleared_item <= denom <= n, f"Invalid sensitivity triple for {label}: {triple}"

    print(
        f"[PASS] aggregates.json verified: n={n} ({data['original_cohort']}+{data['new_cohort']}), "
        f"before={data['control']['cleared']}/{data['control']['flagged_active']} "
        f"({data['control']['cleared']/data['control']['flagged_active']*100:.1f}%), "
        f"after={data['after']['cleared']}/{data['after']['flagged_active']} "
        f"({data['after']['cleared']/data['after']['flagged_active']*100:.1f}%), "
        f"mcp_no_exact_version={data['mcp_no_exact_version']}/{data['repos_with_mcp_file']} "
        f"({data['mcp_no_exact_version']/data['repos_with_mcp_file']*100:.1f}%), "
        f"stars100_codeowners={stars100['owner_covered']}/{stars100['repos']} "
        f"(explicit={stars100['owner_explicit']}), ioc_repos={data['ioc_repos']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
