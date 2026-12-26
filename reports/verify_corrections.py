#!/usr/bin/env python3
"""Explicit (non-assert) verification of reports/corrections.json and both aggregate bundles.

Safe under `python3 -O`: uses explicit ValueError checks instead of `assert`.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def verify_reports(reports_dir: Path) -> str:
    corr_path = reports_dir / "corrections.json"
    dec06_path = reports_dir / "2026-12-06" / "aggregates.json"
    dec25_path = reports_dir / "2026-12-25" / "aggregates.json"

    for p in (corr_path, dec06_path, dec25_path):
        _require(p.is_file(), f"Missing required report file: {p}")

    corr = json.loads(corr_path.read_text(encoding="utf-8"))
    dec06 = json.loads(dec06_path.read_text(encoding="utf-8"))
    dec25 = json.loads(dec25_path.read_text(encoding="utf-8"))

    # Verify required file paths referenced in corrections.json exist relative to repo root
    repo_root = reports_dir.parent
    for study_key in ("2026-12-06", "2026-12-25"):
        study = corr["studies"][study_key]
        for field in ("report", "aggregates", "corrections_log"):
            if field in study:
                _require((repo_root / study[field]).is_file(), f"Missing referenced file: {study[field]}")

    # Verify 2026-12-06 frozen aggregates (explicit non-assert checks)
    cohort = dec06["cohort"]
    _require(cohort["sample_size"] == 100, f"Dec 6 sample_size mismatch: {cohort['sample_size']}")
    median_calc = (cohort["stars_50th_repo"] + cohort["stars_51st_repo"]) / 2
    _require(median_calc == cohort["stars_median"] == 108.0, f"Dec 6 median mismatch: {median_calc}")

    dist = dec06["raw_flags_per_repo_distribution"]
    raw = dec06["summary_conditions"]["raw_all_flags"]
    _require(sum(dist.values()) == 100, "Dec 6 flag distribution repo sum != 100")
    _require(sum(int(k) * v for k, v in dist.items()) == raw["total_flags"] == 59, "Dec 6 raw flag total mismatch")
    _require(sum(v for k, v in dist.items() if int(k) > 0) == raw["repos_flagged"] == 37, "Dec 6 raw repos mismatch")

    for name, cond in dec06["summary_conditions"].items():
        _require(
            cond["high_flags"] + cond["medium_flags"] == cond["total_flags"],
            f"Dec 6 {name}: severity flag sum mismatch",
        )
        _require(
            cond["high_repos"] + cond["medium_repos"] - cond["both_high_and_medium_repos"] == cond["repos_flagged"],
            f"Dec 6 {name}: inclusion-exclusion mismatch",
        )

    ct = dec06["unignored_claude_local_settings_crosstab"]
    proj_total = ct["project_only"]["repos"] + ct["both"]["repos"]
    proj_flagged = ct["project_only"]["flagged"] + ct["both"]["flagged"]
    union_total = proj_total + ct["local_only"]["repos"]
    union_flagged = proj_flagged + ct["local_only"]["flagged"]
    _require((proj_flagged, proj_total) == (17, 41), f"Dec 6 project ratio mismatch: {proj_flagged}/{proj_total}")
    _require((union_flagged, union_total) == (19, 43), f"Dec 6 union ratio mismatch: {union_flagged}/{union_total}")

    # Verify 2026-12-25 frozen aggregates (explicit non-assert checks)
    _require(dec25["repos"] == 1156, f"Dec 25 repos mismatch: {dec25['repos']}")
    _require(
        dec25["original_cohort"] + dec25["new_cohort"] == dec25["repos"],
        "Dec 25 cohort sum mismatch",
    )
    _require((dec25["original_cohort"], dec25["new_cohort"]) == (100, 1056), "Dec 25 cohort split mismatch")
    _require(dec25["control"]["flagged_active"] == 190 and dec25["control"]["cleared"] == 2, "Dec 25 control mismatch")
    _require(dec25["after"]["flagged_active"] == 178 and dec25["after"]["cleared"] == 2, "Dec 25 after mismatch")
    _require(
        dec25["mcp_no_exact_version"] == dec25["flags_dec25"]["MCP_NO_EXACT_VERSION"] == 197,
        "Dec 25 MCP no-exact-version mismatch",
    )
    _require(dec25["repos_with_mcp_file"] == 635, f"Dec 25 repos_with_mcp_file mismatch: {dec25['repos_with_mcp_file']}")
    _require(
        dec25["mcp_no_exact_version"] <= dec25["repos_with_mcp_file"] <= dec25["repos"],
        "Dec 25 MCP bounds mismatch",
    )
    s100 = dec25["stars100"]
    _require((s100["repos"], s100["owner_covered"], s100["owner_explicit"]) == (126, 17, 3), "Dec 25 stars100 mismatch")
    _require(dec25["ioc_repos"] == 0, f"Dec 25 ioc_repos mismatch: {dec25['ioc_repos']}")

    for label, triple in dec25["sensitivity"].items():
        cleared_cat, cleared_item, denom = triple
        _require(
            0 <= cleared_cat <= cleared_item <= denom <= dec25["repos"],
            f"Dec 25 invalid sensitivity triple for {label}: {triple}",
        )

    # Verify corrections arithmetic matches both studies
    by_id = {entry["id"]: entry for entry in corr["corrections"]}
    c_med = by_id["dec06-median-stars"]
    _require(
        (c_med["derivation"]["stars_50th_repo"] + c_med["derivation"]["stars_51st_repo"]) / 2
        == c_med["corrected_value"]
        == cohort["stars_median"],
        "Correction median check failed",
    )

    c_den = by_id["dec06-unignored-claude-denominator"]
    _require(
        (c_den["corrected_project_ratio"]["flagged"], c_den["corrected_project_ratio"]["denominator"]) == (17, 41),
        "Correction project denominator mismatch",
    )
    _require(
        (c_den["corrected_union_ratio"]["flagged"], c_den["corrected_union_ratio"]["denominator"]) == (19, 43),
        "Correction union denominator mismatch",
    )

    c_high = by_id["dec06-high-severity-clarification"]
    excl = dec06["summary_conditions"]["excluding_template_secret_flags"]
    _require(
        (c_high["repos_flagged"], c_high["flags_total"], c_high["overall_repos_flagged_as_scanned"], c_high["overall_flags_as_scanned"])
        == (excl["high_repos"], excl["high_flags"], excl["repos_flagged"], excl["total_flags"]),
        "Correction HIGH clarification mismatch",
    )

    c_npx = by_id["dec06-mcp-unpinned-npx-undercount"]
    frozen_npx = dec06["findings_by_code"]["MCP_UNPINNED_NPX"]["repos"]
    _require(c_npx["initial_repos_flagged"] == frozen_npx == 12, "Correction initial npx count != frozen 12")
    npx_sum = (
        c_npx["initial_repos_flagged"]
        + c_npx["added_floating_tags_such_as_latest"]
        + c_npx["added_no_y_or_wrapper_launches"]
    )
    _require(npx_sum == c_npx["corrected_repos_flagged"] == 24, f"Correction npx arithmetic mismatch: {npx_sum} != 24")
    _require(c_npx["additive_to_34_of_100"] is False, "Correction must mark 24/100 non-additive to 34/100")

    # Verify open reconciliation note matches frozen dec25 flags table
    open_notes = {entry["id"]: entry for entry in corr.get("open_reconciliation_notes", [])}
    note_25 = open_notes["dec25-flags-table-exclusion-scope"]
    for code, expected_val in note_25["observed_entries"].items():
        actual_val = dec25["flags_dec25"].get(code)
        _require(actual_val == expected_val, f"Open note mismatch for {code}: {actual_val} != {expected_val}")

    return (
        f"[PASS] reports verified (non-assert): dec06=34/100 excl-templates (npx corrected 12+4+8=24/100), "
        f"dec25=1156 (before 2/190, after 2/178, mcp_no_exact_version 197/635)"
    )


def main() -> int:
    reports_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    try:
        summary = verify_reports(reports_dir)
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
