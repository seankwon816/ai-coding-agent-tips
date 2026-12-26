"""Repository hygiene and Markdown integrity tests for ai-coding-agent-tips."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"
AUDITOR_PATH = REPO_ROOT / "scripts" / "audit_agent_configs.py"
TIPS_DIR = REPO_ROOT / "tips"
REPORTS_DIR = REPO_ROOT / "reports"

PRODUCT_RE = re.compile(
    r"\b(?:for[- ]?agent|clev[- ]?agent|giv[- ]?agent)\b|foragent\.io|clevagent\.io|givagent\.io|foragent-skills|givagent-mcp",
    re.I,
)
REMOTE_PIPE_EXEC_RE = re.compile(r"\b(?:curl|wget)\b[^\n]*\|\s*(?:python3?|sh|bash)\b", re.I)
SRC_LINE_RE = re.compile(r'^- \S+: ".*"\s*$', re.M)
RULE_CODE_RE = re.compile(r'code="([A-Z][A-Z0-9_]+)"')


class RepoIntegrityTest(unittest.TestCase):
    def test_all_tips_are_linked_in_readme_and_count_matches(self) -> None:
        readme = README_PATH.read_text(encoding="utf-8")
        tip_files = sorted(p.name for p in TIPS_DIR.glob("*.md") if not p.name.startswith("_"))
        linked = set(re.findall(r"tips/([a-z0-9\-]+\.md)", readme))
        self.assertEqual(set(tip_files), linked, "README.md tip links must exactly match tips/*.md")

        m_count = re.search(r"(?m)^## Verified Field Fixes \((\d+)\)$", readme)
        self.assertIsNotNone(m_count, "README.md must display total verified tip count")
        self.assertEqual(int(m_count.group(1)), len(tip_files))

    def test_readme_topic_index_and_badges_match_sections(self) -> None:
        readme = README_PATH.read_text(encoding="utf-8")
        tip_count = sum(1 for p in TIPS_DIR.glob("*.md") if not p.name.startswith("_"))

        m_badge = re.search(r"Verified_Fixes-(\d+)-059669\.svg\)\]\(#verified-field-fixes-(\d+)\)", readme)
        self.assertIsNotNone(m_badge, "README.md Verified Fixes badge missing or malformed")
        self.assertEqual(int(m_badge.group(1)), tip_count)
        self.assertEqual(int(m_badge.group(2)), tip_count)

        m_nav = re.search(r"\[All (\d+) Fixes\]\(#verified-field-fixes-(\d+)\)", readme)
        self.assertIsNotNone(m_nav, "README.md All Fixes nav link missing or malformed")
        self.assertEqual(int(m_nav.group(1)), tip_count)
        self.assertEqual(int(m_nav.group(2)), tip_count)

        actual_counts: dict[str, int] = {}
        for sec in re.split(r"(?m)^### ", readme)[1:]:
            title = sec.splitlines()[0].strip()
            rows = [
                ln
                for ln in sec.splitlines()
                if ln.strip().startswith("|")
                and not ln.strip().startswith("| Area |")
                and not ln.strip().startswith("|---")
            ]
            actual_counts[title] = len(rows)

        topic_block_m = re.search(r"(?ms)^## Browse by Topic\s+(.*?)(?=^## )", readme)
        self.assertIsNotNone(topic_block_m, "README.md Browse by Topic section missing")
        topic_counts: dict[str, int] = {}
        for m in re.finditer(r"(?m)^\|\s*\[([^\]]+)\]\(#[^)]+\)\s*\|\s*(\d+)\s*\|", topic_block_m.group(1)):
            topic_counts[m.group(1).strip()] = int(m.group(2))

        self.assertEqual(topic_counts, actual_counts, "Browse by Topic counts must match category table row counts")
        self.assertEqual(sum(topic_counts.values()), tip_count)

    def test_readme_opens_with_three_starting_points_and_safe_pinned_audit(self) -> None:
        readme = README_PATH.read_text(encoding="utf-8")
        first_section = re.search(r"(?m)^## (.+)$", readme)
        self.assertIsNotNone(first_section)
        self.assertEqual(first_section.group(1), "Pick Your Starting Point")
        block = re.search(r"(?ms)^## Pick Your Starting Point\n(.*?)(?=^## )", readme).group(1)
        self.assertEqual(re.findall(r"(?m)^\*\*(\d)\. ", block), ["1", "2", "3"])
        self.assertIn("reports/2026-12-25/README.md", block)
        self.assertIn("rules/AGENTS.minimal-diffs.md", block)
        self.assertIn("(#browse-by-topic)", block)

        # Enforce safe pinned download: never pipe curl into python3 or point raw download at /main/
        self.assertIsNone(REMOTE_PIPE_EXEC_RE.search(readme), "README.md must not pipe remote downloads directly into python/shell")
        self.assertNotIn(
            "raw.githubusercontent.com/seankwon816/ai-coding-agent-tips/main/scripts/audit_agent_configs.py",
            readme,
            "README.md must pin a 40-char commit SHA instead of /main/ for raw auditor downloads",
        )
        m_pin = re.search(
            r"raw\.githubusercontent\.com/seankwon816/ai-coding-agent-tips/([0-9a-f]{40})/scripts/audit_agent_configs\.py",
            block,
        )
        self.assertIsNotNone(m_pin, "README.md must include a 40-char pinned commit SHA raw download URL")

        actual_sha256 = hashlib.sha256(AUDITOR_PATH.read_bytes()).hexdigest()
        m_sha = re.search(r"`SHA-256`:\s*`([0-9a-f]{64})`", block)
        self.assertIsNotNone(m_sha, "README.md must document the SHA-256 of scripts/audit_agent_configs.py")
        self.assertEqual(
            m_sha.group(1),
            actual_sha256,
            "README.md SHA-256 does not match scripts/audit_agent_configs.py on disk",
        )

        # Ensure exit-code documentation covers NO_TARGETS and ERROR (exit 2)
        self.assertIn("NO_TARGETS", readme)
        self.assertIn("ERROR", readme)
        self.assertIn("`2`", readme)

    def test_category_tables_are_collapsed(self) -> None:
        """Each category heading stays visible and its table sits inside a <details> block."""
        readme = README_PATH.read_text(encoding="utf-8")
        start = readme.index("## Verified Field Fixes (")
        block = readme[start : readme.index("_Last checked:", start)]
        sections = re.split(r"(?m)^### ", block)[1:]
        self.assertGreater(len(sections), 0)
        for sec in sections:
            title = sec.splitlines()[0]
            self.assertRegex(
                sec,
                r"\A.+\n\n<details>\n<summary>[^<]+</summary>\n\n(?:\|.*\n)+\n</details>\n+\Z",
                f"{title}: keep the whole table inside one <details> block with blank lines around it",
            )

    def test_internal_links_resolve(self) -> None:
        """Relative file links and #anchors in root README and reports/*.md must point to something real."""
        readme = README_PATH.read_text(encoding="utf-8")
        anchors = set()
        for heading in re.findall(r"(?m)^#{1,6} (.+)$", re.sub(r"(?ms)^```.*?^```", "", readme)):
            slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
            anchors.add(slug)
        for target in re.findall(r"\]\(([^)\s]+)\)", readme):
            if target.startswith("#"):
                self.assertIn(target[1:], anchors, f"Broken anchor {target}")
            elif not target.startswith(("http://", "https://")):
                self.assertTrue((REPO_ROOT / target.split("#")[0]).exists(), f"Broken link {target}")

        for md_file in sorted(REPORTS_DIR.rglob("*.md")):
            txt = md_file.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]+)\)", txt):
                if target.startswith(("#", "http://", "https://")):
                    continue
                rel_target = target.split("#")[0]
                resolved = (md_file.parent / rel_target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link {target} in {md_file.relative_to(REPO_ROOT)}",
                )

    def test_readme_rule_count_matches_auditor(self) -> None:
        auditor_src = AUDITOR_PATH.read_text(encoding="utf-8")
        unique_rules = sorted(set(RULE_CODE_RE.findall(auditor_src)))
        self.assertGreater(len(unique_rules), 0, "Expected Finding(code=...) rules in auditor script")

        readme = README_PATH.read_text(encoding="utf-8")
        m_rules = re.search(r"What the auditor checks \((\d+) built-in rules\)", readme)
        self.assertIsNotNone(m_rules, "README.md must display built-in auditor rule count")
        self.assertEqual(
            int(m_rules.group(1)),
            len(unique_rules),
            f"README rule count ({m_rules.group(1)}) != auditor rules ({len(unique_rules)}): {unique_rules}",
        )
        m_index = re.search(r"(?ms)<summary>Auditor rule-to-fix index \(all (\d+) rule codes\)</summary>(.*?)</details>", readme)
        self.assertIsNotNone(m_index, "README.md must include an Auditor rule-to-fix index")
        self.assertEqual(int(m_index.group(1)), len(unique_rules))
        indexed_codes = set(re.findall(r"`([A-Z][A-Z0-9_]+)`", m_index.group(2)))
        self.assertEqual(indexed_codes, set(unique_rules), "README rule-to-fix index must cover all auditor rule codes")

    def test_readme_tables_have_no_stray_blank_lines(self) -> None:
        lines = README_PATH.read_text(encoding="utf-8").splitlines()
        for idx in range(1, len(lines) - 1):
            prev_l = lines[idx - 1].strip()
            curr_l = lines[idx].strip()
            next_l = lines[idx + 1].strip()
            if prev_l.startswith("|") and curr_l == "" and next_l.startswith("|"):
                self.fail(f"Blank line breaks Markdown table at README.md line {idx + 1}: {next_l}")

    def test_readme_table_rows_are_not_truncated(self) -> None:
        for idx, line in enumerate(README_PATH.read_text(encoding="utf-8").splitlines(), start=1):
            s = line.strip()
            if not s.startswith("|") or s.startswith("| Area |") or s.startswith("|---"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 3 and cells[2].endswith("..."):
                self.fail(f"Truncated summary cell in README.md line {idx}: {cells[2]}")

    def test_community_health_files_exist(self) -> None:
        required = [
            REPO_ROOT / "LICENSE",
            REPO_ROOT / "CITATION.cff",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "CODE_OF_CONDUCT.md",
            REPO_ROOT / "SECURITY.md",
            REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md",
            REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "report-or-rule-correction.yml",
            REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml",
        ]
        for p in required:
            self.assertTrue(p.is_file() and p.stat().st_size > 20, f"Missing community file: {p.relative_to(REPO_ROOT)}")

    def test_no_em_or_en_dashes_or_product_mentions(self) -> None:
        paths = [
            README_PATH,
            REPO_ROOT / "CITATION.cff",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "CODE_OF_CONDUCT.md",
            REPO_ROOT / "SECURITY.md",
            REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md",
            *sorted((REPO_ROOT / ".github" / "ISSUE_TEMPLATE").glob("*.yml")),
            *sorted((REPO_ROOT / "rules").glob("*.md")),
            *sorted((REPO_ROOT / "scripts").glob("*.py")),
            *sorted(TIPS_DIR.glob("*.md")),
            *sorted(REPORTS_DIR.rglob("*.md")),
            *sorted(REPORTS_DIR.rglob("*.json")),
            *sorted(REPORTS_DIR.rglob("*.py")),
        ]
        for p in paths:
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", txt, f"Em dash found in {p.relative_to(REPO_ROOT)}")
            self.assertNotIn("\u2013", txt, f"En dash found in {p.relative_to(REPO_ROOT)}")
            if p in (README_PATH, AUDITOR_PATH) or p.parent == TIPS_DIR:
                self.assertIsNone(
                    REMOTE_PIPE_EXEC_RE.search(txt),
                    f"Unsafe remote pipe-to-exec command found in {p.relative_to(REPO_ROOT)}",
                )
            check_txt = txt
            if p == README_PATH:
                lines = txt.rstrip().splitlines()
                self.assertTrue(lines and lines[-1].startswith("Built by the maker of "), "README footer line missing")
                allowed_footer = "Built by the maker of [ForAgent (foragent.io)](https://foragent.io)."
                if lines and lines[-1].strip() == allowed_footer:
                    check_txt = "\n".join(lines[:-1])
            self.assertIsNone(PRODUCT_RE.search(check_txt), f"Product mention found in {p.relative_to(REPO_ROOT)}")

    def test_reports_verifiers_pass_under_optimize_and_fail_on_tamper(self) -> None:
        required_reports = [
            REPORTS_DIR / "README.md",
            REPORTS_DIR / "corrections.json",
            REPORTS_DIR / "verify_corrections.py",
            REPORTS_DIR / "2026-12-06" / "verify.py",
            REPORTS_DIR / "2026-12-25" / "verify.py",
        ]
        for p in required_reports:
            self.assertTrue(p.is_file(), f"Missing required report artifact: {p.relative_to(REPO_ROOT)}")

        for cmd in (
            [sys.executable, "-O", str(REPORTS_DIR / "verify_corrections.py")],
            [sys.executable, str(REPORTS_DIR / "2026-12-06" / "verify.py")],
            [sys.executable, str(REPORTS_DIR / "2026-12-25" / "verify.py")],
        ):
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"Verifier failed ({cmd}): {proc.stdout}\n{proc.stderr}")

        # Negative test: verify_corrections.py must fail even under -O when numbers are tampered with
        with tempfile.TemporaryDirectory() as td:
            tmp_repo = Path(td)
            tmp_reports = tmp_repo / "reports"
            shutil.copytree(REPORTS_DIR, tmp_reports)
            corr_path = tmp_reports / "corrections.json"
            data = json.loads(corr_path.read_text(encoding="utf-8"))
            for item in data["corrections"]:
                if item["id"] == "dec06-mcp-unpinned-npx-undercount":
                    item["corrected_repos_flagged"] = 25
            corr_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

            bad_proc = subprocess.run(
                [sys.executable, "-O", str(tmp_reports / "verify_corrections.py"), str(tmp_reports)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(bad_proc.returncode, 0, "Tampered corrections.json must fail verification under -O")

    def test_every_tip_has_required_sections_sources_and_backlink(self) -> None:
        for p in sorted(TIPS_DIR.glob("*.md")):
            if p.name.startswith("_"):
                continue
            txt = p.read_text(encoding="utf-8")
            self.assertIn("## What goes wrong", txt, f"{p.name} missing '## What goes wrong'")
            self.assertIn("## Fix", txt, f"{p.name} missing '## Fix'")
            self.assertIn("## Source", txt, f"{p.name} missing '## Source'")
            self.assertTrue(SRC_LINE_RE.search(txt), f"{p.name} missing verifiable source quote line")
            self.assertIn("../README.md", txt, f"{p.name} missing backlink to ../README.md")
            self.assertNotIn("star to bookmark", txt.lower(), f"{p.name} contains star solicitation")


if __name__ == "__main__":
    unittest.main()
