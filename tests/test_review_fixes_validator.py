# SPDX-License-Identifier: Apache-2.0
"""Mutation tests for the 2026-12-28 validator review fixes.

Each test feeds a deliberately broken input and asserts the validator
rejects it with the expected finding code (or, for parser rules, that
the construct is not recognised). Licensed under Apache-2.0.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from naabcheck.checks import (  # noqa: E402
    _MALFORMED_AUTOLINK_RE,
    check_asvs_citations,
    check_checklist_structure,
    check_control_ids,
    check_control_references,
    check_internal_links,
    check_mappings,
    check_markdown_hygiene,
    check_org_consistency,
    check_orphaned_documents,
    check_publishable_web_files,
    check_source_registry,
)
from naabcheck.model import (  # noqa: E402
    HTML_LINK_RE,
    REF_LINK_USE_RE,
    ROOT_DOCUMENTS,
    Report,
)
from naabcheck.parser import parse_document  # noqa: E402
from naabcheck.registry import ControlRecord, load_asvs_requirements  # noqa: E402
from naabcheck.report import iter_document_paths, load_documents  # noqa: E402

ASVS = {"V6.2.1": "x", "V1.1.1": "x", "V6.2.5": "x", "V6.2.10": "x"}


def parse(tmp_path: Path, name: str, content: str):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return parse_document(path, name, content)


def codes(report: Report) -> set[str]:
    return {finding.code for finding in report.findings}


def record(status: str = "Draft", **overrides) -> ControlRecord:
    values = dict(
        control_id="WEB-SESS-001",
        title="Session Cookies Are Secure",
        checklist_id="WEB-SESS",
        domain_code="WEB",
        status=status,
        first_published="2026-11-12",
        last_reviewed="2026-11-12",
        successor_id="",
    )
    values.update(overrides)
    return ControlRecord(**values)


CONTROL_FIELDS = """- **Requirement:** The session cookie carries the Secure attribute.
- **Security Objective:** The cookie is not transmitted over plaintext.
- **Risk:** An intercepted session cookie allows impersonation.
- **Applicability:** Applies to all session-bearing cookies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Capture the Set-Cookie header.
  2. Confirm the attribute is present.
- **Expected Result:** The attribute is present on the session cookie.
- **Evidence:** Captured header excerpt.
- **Remediation:** Set the attribute in the session configuration.
- **References:** OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/
"""


def checklist(
    *,
    version: str = "1.0.0",
    frequency: str = "Annual",
    created: str = "2026-11-12",
    reviewed: str = "2026-11-12",
    domain: str = "04 · Web Application Security",
    purpose: str = "This checklist covers session cookies.",
    extra_field: str = "",
    control_section: str = "5. Security Checklist",
) -> str:
    control = (
        "### WEB-SESS-001 Session Cookies Are Secure\n\n"
        + CONTROL_FIELDS
        + extra_field
    )
    sections = {
        "1. Purpose": purpose + "\n",
        "2. Scope": "In scope: session cookies.\n",
        "3. Applicability": "Applies to session-bearing cookies.\n",
        "4. Prerequisites": "Access to the application.\n",
        "5. Security Checklist": control if control_section == "5. Security Checklist" else "See below.\n",
        "6. Assessment Summary": (
            "| Control ID | Control Title | Priority | Status |\n"
            "|---|---|---|---|\n"
            "| WEB-SESS-001 | Session Cookies Are Secure | Required | NOT-TESTED |\n\n"
            "| Total controls | 1 |\n"
            "| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |\n"
            "| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n"
            "| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n"
        ),
        "7. References": "- OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/\n",
    }
    if control_section != "5. Security Checklist":
        sections[control_section] += "\n" + control
    body = "\n".join(
        f"## {name}\n\n{text}" for name, text in sections.items()
    )
    return (
        "# Session Checklist\n\n"
        "## Metadata\n\n"
        "- **Checklist ID:** WEB-SESS\n"
        f"- **Domain:** {domain}\n"
        f"- **Version:** {version}\n"
        "- **Status:** Draft\n"
        "- **Review State:** Authoring Complete\n"
        f"- **Created:** {created}\n"
        f"- **Last Reviewed:** {reviewed}\n"
        f"- **Review Frequency:** {frequency}\n"
        "- **Applicable Environments:** Web applications\n"
        "- **Maintainer:** NaaB Security Checklist Maintainers\n\n"
        + body
    )


def structure_report(tmp_path: Path, text: str, name: str = "docs/04-web-application-security/sample.md") -> Report:
    doc = parse(tmp_path, name, text)
    report = Report()
    check_checklist_structure(tmp_path, {name: doc}, report)
    return report


# --------------------------------------------------------------------------- #
# 1. Backticked citations
# --------------------------------------------------------------------------- #


class TestCodeSpanCitations:
    def test_backticked_unknown_control_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\nSee `WEB-AUTH-999` for details.\n")
        report = Report()
        check_control_references({"a.md": doc}, {}, report)
        assert "UNKNOWN-CONTROL-REFERENCE" in codes(report)

    def test_backticked_defined_control_passes(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n### WEB-SESS-001 Session Cookies Are Secure\n\n"
            + CONTROL_FIELDS
            + "\nSee `WEB-SESS-001`.\n",
        )
        report = Report()
        check_control_references(
            {"a.md": doc}, {"WEB-SESS-001": record()}, report
        )
        assert "UNKNOWN-CONTROL-REFERENCE" not in codes(report)
        assert "REFERENCE-TO-UNDEFINED-CONTROL" not in codes(report)

    def test_fenced_unknown_control_is_exempt(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\n```\nWEB-AUTH-999\n```\n")
        report = Report()
        check_control_references({"a.md": doc}, {}, report)
        assert "UNKNOWN-CONTROL-REFERENCE" not in codes(report)

    def test_backticked_unknown_asvs_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\nSee `ASVS v5.0.0-V98.98.98`.\n")
        report = Report()
        check_asvs_citations({"a.md": doc}, ASVS, report)
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)


# --------------------------------------------------------------------------- #
# 2. Quadratic regexes
# --------------------------------------------------------------------------- #


class TestRegexBounds:
    @pytest.mark.parametrize(
        "pattern,text",
        [
            (HTML_LINK_RE, "<a " * 16666),
            (REF_LINK_USE_RE, "[" * 50000),
            (_MALFORMED_AUTOLINK_RE, "<https://a" * 5000),
        ],
    )
    def test_crafted_50kb_line_is_fast(self, pattern, text: str) -> None:
        start = time.perf_counter()
        list(pattern.finditer(text))
        assert time.perf_counter() - start < 2.0

    def test_normal_link_parsing_unchanged(self) -> None:
        assert HTML_LINK_RE.search('<a class="x" href="a.md">y</a>').group("dq") == "a.md"
        assert REF_LINK_USE_RE.search("[text][label]").groups() == ("text", "label")
        assert _MALFORMED_AUTOLINK_RE.search("<https://example.com.>").group("url") == (
            "https://example.com."
        )


# --------------------------------------------------------------------------- #
# 3. Vendor scope and publishable web files
# --------------------------------------------------------------------------- #


class TestVendorAndWebFiles:
    def test_vendor_outside_references_is_scanned(self, tmp_path: Path) -> None:
        evil = tmp_path / "docs/04-web-application-security/vendor/evil.md"
        evil.parent.mkdir(parents=True)
        evil.write_text("# Evil\n", encoding="utf-8")
        vendored = tmp_path / "docs/references/vendor/upstream.md"
        vendored.parent.mkdir(parents=True)
        vendored.write_text("# Upstream\n", encoding="utf-8")
        found = {p.relative_to(tmp_path).as_posix() for p in iter_document_paths(tmp_path)}
        assert "docs/04-web-application-security/vendor/evil.md" in found
        assert "docs/references/vendor/upstream.md" not in found

    @pytest.mark.parametrize("name", ["evil.html", "evil.htm", "evil.js"])
    def test_publishable_web_file_outside_assets_is_an_error(
        self, tmp_path: Path, name: str
    ) -> None:
        target = tmp_path / "docs/04-web-application-security" / name
        target.parent.mkdir(parents=True)
        target.write_text("<script>alert(1)</script>", encoding="utf-8")
        report = Report()
        check_publishable_web_files(tmp_path, report)
        assert "PUBLISHABLE-WEB-FILE" in codes(report)

    def test_web_file_inside_assets_is_allowed(self, tmp_path: Path) -> None:
        target = tmp_path / "docs/assets/app.js"
        target.parent.mkdir(parents=True)
        target.write_text("console.log(1)", encoding="utf-8")
        report = Report()
        check_publishable_web_files(tmp_path, report)
        assert "PUBLISHABLE-WEB-FILE" not in codes(report)


# --------------------------------------------------------------------------- #
# 4. ASVS citation evasions
# --------------------------------------------------------------------------- #


class TestAsvsEvasions:
    @pytest.mark.parametrize(
        "citation",
        [
            "ASVS v99.99.99",
            "asvs v99.99.99",
            "ASVS-5.0.0-V98.98.98",
            "ASVS\u200bv5.0.0-V98.98.98",
            "ASVS v5.0.0\u200b-V98.98.98",
            "ASVS v5.0.0-V1.1.1.4",
            "ASVS (v5.0.0) V98.98.98",
            "ASVS v5.0.0/V98.98.98",
            "ASVS v5.0.0; V98.98.98",
            "ASVS: v5.0.0 V98.98.98",
        ],
    )
    def test_evasion_is_caught(self, tmp_path: Path, citation: str) -> None:
        doc = parse(tmp_path, "a.md", f"# T\n\nPer {citation} this applies.\n")
        report = Report()
        check_asvs_citations({"a.md": doc}, ASVS, report)
        assert codes(report) & {
            "ASVS-UNKNOWN-REQUIREMENT",
            "ASVS-UNKNOWN-VERSION",
        }, citation

    @pytest.mark.parametrize(
        "citation",
        [
            "ASVS v5.0.0, V6.2.1",
            "ASVS v5.0.0-V6.2.1",
            "ASVS V6.2.1",
            "ASVS v6.2.1",
            "ASVS v5.0.0",
            "ASVS v5.0.0 Level 2",
            "ASVS V6.2.5/V6.2.10",
        ],
    )
    def test_legitimate_forms_pass(self, tmp_path: Path, citation: str) -> None:
        doc = parse(tmp_path, "a.md", f"# T\n\nPer {citation} this applies.\n")
        report = Report()
        check_asvs_citations({"a.md": doc}, ASVS, report)
        assert not codes(report), citation

    def test_real_corpus_citations_still_verify(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path, "a.md", "# T\n\nOWASP ASVS v5.0.0, V7.2.1 applies.\n"
        )
        report = Report()
        check_asvs_citations(
            {"a.md": doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert not codes(report)


# --------------------------------------------------------------------------- #
# 5. Reserved / Retired controls
# --------------------------------------------------------------------------- #


class TestReservedRetired:
    @pytest.mark.parametrize("status", ["Reserved", "Retired"])
    def test_reference_to_undefined_control_is_an_error(
        self, tmp_path: Path, status: str
    ) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\nSee WEB-SESS-001.\n")
        report = Report()
        check_control_references(
            {"a.md": doc}, {"WEB-SESS-001": record(status=status)}, report
        )
        assert "REFERENCE-TO-UNDEFINED-CONTROL" in codes(report)

    @pytest.mark.parametrize("status", ["Reserved", "Retired"])
    def test_mapping_to_undefined_control_is_an_error(
        self, tmp_path: Path, status: str
    ) -> None:
        mappings = tmp_path / "docs/mappings"
        mappings.mkdir(parents=True)
        (mappings / "x.csv").write_text(
            "internal_control_id,external_standard,external_control_id,"
            "external_version,relationship,notes\n"
            "WEB-SESS-001,Some Standard,X-1,1.0,Direct,\n",
            encoding="utf-8",
        )
        report = Report()
        check_mappings(
            tmp_path, {}, {"WEB-SESS-001": record(status=status)}, ASVS, report
        )
        assert "MAPPING-UNDEFINED-CONTROL" in codes(report)


# --------------------------------------------------------------------------- #
# 6. Unicode divergence
# --------------------------------------------------------------------------- #


class TestUnicode:
    @pytest.mark.parametrize("separator", ["\u2028", "\u0085", "\v", "\f"])
    def test_exotic_separator_does_not_split_lines(
        self, tmp_path: Path, separator: str
    ) -> None:
        doc = parse(
            tmp_path, "a.md", f"# Title{separator}## Not A Heading\n\nText.\n"
        )
        assert [text for _l, text, _n in doc.headings] == [
            f"Title{separator}## Not A Heading"
        ]

    def test_nbsp_after_hashes_is_not_a_heading(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# Title\n\n##\u00a01. Purpose\n")
        assert "1. Purpose" not in [text for _l, text, _n in doc.headings]

    def test_tab_indented_field_bullet_is_not_a_field(
        self, tmp_path: Path
    ) -> None:
        broken = checklist().replace(
            "- **Requirement:**", "\t- **Requirement:**", 1
        )
        report = structure_report(tmp_path, broken)
        assert "CONTROL-MISSING-FIELD" in codes(report)


# --------------------------------------------------------------------------- #
# 7. Structural gaming
# --------------------------------------------------------------------------- #


class TestStructuralGaming:
    def test_valid_checklist_is_clean(self, tmp_path: Path) -> None:
        assert not codes(structure_report(tmp_path, checklist()))

    def test_control_outside_section_five_is_an_error(
        self, tmp_path: Path
    ) -> None:
        report = structure_report(
            tmp_path, checklist(control_section="7. References")
        )
        assert "CONTROL-OUTSIDE-CHECKLIST-SECTION" in codes(report)

    @pytest.mark.parametrize("name", ["Banana", "Status"])
    def test_unknown_extra_field_is_an_error(
        self, tmp_path: Path, name: str
    ) -> None:
        report = structure_report(
            tmp_path, checklist(extra_field=f"- **{name}:** Something.\n")
        )
        assert "CONTROL-UNKNOWN-FIELD" in codes(report)

    def test_remediation_note_is_allowed(self, tmp_path: Path) -> None:
        report = structure_report(
            tmp_path,
            checklist(extra_field="- **Remediation Note:** Extra guidance.\n"),
        )
        assert "CONTROL-UNKNOWN-FIELD" not in codes(report)

    def test_empty_field_with_empty_fence_is_empty(
        self, tmp_path: Path
    ) -> None:
        broken = checklist().replace(
            "- **Evidence:** Captured header excerpt.\n",
            "- **Evidence:**\n\n  ```\n  ```\n",
        )
        report = structure_report(tmp_path, broken)
        assert "CONTROL-EMPTY-FIELD" in codes(report)

    def test_fenced_numbered_steps_do_not_satisfy_procedure(
        self, tmp_path: Path
    ) -> None:
        broken = checklist().replace(
            "- **Verification Procedure:**\n"
            "  1. Capture the Set-Cookie header.\n"
            "  2. Confirm the attribute is present.\n",
            "- **Verification Procedure:**\n\n"
            "  ```\n  1. Capture the Set-Cookie header.\n  ```\n",
        )
        report = structure_report(tmp_path, broken)
        assert "CONTROL-WEAK-PROCEDURE" in codes(report)


# --------------------------------------------------------------------------- #
# 8. Metadata validation
# --------------------------------------------------------------------------- #


class TestMetadata:
    def test_bad_version_is_an_error(self, tmp_path: Path) -> None:
        report = structure_report(tmp_path, checklist(version="banana"))
        assert "CHECKLIST-VERSION-FORMAT" in codes(report)

    def test_monthly_frequency_is_allowed(self, tmp_path: Path) -> None:
        report = structure_report(tmp_path, checklist(frequency="Monthly"))
        assert "CHECKLIST-REVIEW-FREQUENCY-VALUE" not in codes(report)

    def test_bad_frequency_is_an_error(self, tmp_path: Path) -> None:
        report = structure_report(tmp_path, checklist(frequency="Whenever"))
        assert "CHECKLIST-REVIEW-FREQUENCY-VALUE" in codes(report)

    def test_reviewed_before_created_is_an_error(self, tmp_path: Path) -> None:
        report = structure_report(
            tmp_path,
            checklist(created="2026-11-12", reviewed="2026-01-01"),
        )
        assert "CHECKLIST-DATE-ORDER" in codes(report)

    def test_registry_future_dates_are_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n")
        report = Report()
        check_control_ids(
            {"a.md": doc},
            {
                "WEB-SESS-001": record(
                    status="Reserved",
                    first_published="2999-01-01",
                    last_reviewed="2999-01-01",
                )
            },
            report,
        )
        assert "REGISTRY-FUTURE-DATES" in codes(report)

    def test_domain_metadata_mismatch_is_an_error(self, tmp_path: Path) -> None:
        report = structure_report(
            tmp_path, checklist(domain="05 · API & Web Services Security")
        )
        assert "CHECKLIST-DOMAIN-MISMATCH" in codes(report)

    def test_missing_h1_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "## Section\n\nText.\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "MISSING-H1" in codes(report)

    def test_empty_purpose_is_an_error(self, tmp_path: Path) -> None:
        report = structure_report(tmp_path, checklist(purpose=""))
        assert "CHECKLIST-EMPTY-PURPOSE" in codes(report)


# --------------------------------------------------------------------------- #
# 9. Link gaps and severity promotion
# --------------------------------------------------------------------------- #


class TestLinks:
    def test_root_absolute_link_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\n[readme](/README.md)\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "ROOT-ABSOLUTE-LINK" in codes(report)

    def test_broken_anchor_is_an_error(self, tmp_path: Path) -> None:
        target = parse(tmp_path, "target.md", "# Target\n\n## Real\n")
        doc = parse(tmp_path, "a.md", "# T\n\n[x](target.md#missing)\n")
        report = Report()
        check_internal_links(
            tmp_path, {"a.md": doc, "target.md": target}, report
        )
        finding = next(f for f in report.findings if f.code == "BROKEN-ANCHOR")
        assert finding.severity == "error"

    def test_unregistered_source_url_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/x.md",
            "# T\n\nSee https://unregistered.example/spec\n",
        )
        report = Report()
        check_source_registry({"docs/x.md": doc}, [], report)
        finding = next(
            f for f in report.findings if f.code == "UNREGISTERED-SOURCE-URL"
        )
        assert finding.severity == "error"

    def test_orphan_document_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "docs/lonely.md", "# Lonely\n\nText.\n")
        report = Report()
        check_orphaned_documents(tmp_path, {"docs/lonely.md": doc}, report)
        finding = next(
            f for f in report.findings if f.code == "ORPHAN-DOCUMENT"
        )
        assert finding.severity == "error"


# --------------------------------------------------------------------------- #
# 10. Raw HTML injection
# --------------------------------------------------------------------------- #


class TestRawHtml:
    @pytest.mark.parametrize(
        "payload",
        [
            "<script>alert(1)</script>",
            '<iframe src="https://evil.example"></iframe>',
            '<object data="x"></object>',
            '<embed src="x">',
            '<img src="x" onerror="alert(1)">',
            "[click](javascript:alert(1))",
        ],
    )
    def test_unsafe_raw_html_is_an_error(
        self, tmp_path: Path, payload: str
    ) -> None:
        doc = parse(tmp_path, "a.md", f"# T\n\n{payload}\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "UNSAFE-RAW-HTML" in codes(report), payload

    def test_code_spanned_example_is_exempt(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path, "a.md", "# T\n\nNever emit `<script>` tags.\n"
        )
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "UNSAFE-RAW-HTML" not in codes(report)


# --------------------------------------------------------------------------- #
# 11. Root documents
# --------------------------------------------------------------------------- #


class TestRootDocuments:
    def test_new_root_documents_are_scanned(self, tmp_path: Path) -> None:
        for name in ("AGENTS.md", "GITHUB-PUBLICATION.md", "LICENSES/README.md"):
            assert name in ROOT_DOCUMENTS
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Title\n\nText.\n", encoding="utf-8")
        documents = load_documents(tmp_path)
        assert {
            "AGENTS.md",
            "GITHUB-PUBLICATION.md",
            "LICENSES/README.md",
        } <= set(documents)


# --- Org consistency (2026-12-28 org review) --------------------------- #

_ORG_README = (
    '<source srcset="assets/brand/naab-security-checklist-logo-dark.svg">\n'
    '<img src="assets/brand/naab-security-checklist-logo-light.svg" '
    'alt="NaaB Security Checklist" width="520">\n'
    "Part of [NaaB Tech](https://github.com/NaaBTech).\n"
)


def test_org_consistency_accepts_current_form(tmp_path):
    (tmp_path / "README.md").write_text(_ORG_README, encoding="utf-8")
    (tmp_path / ".gitignore").write_text(
        "dist/*\n!dist/catalog/\n!dist/catalog/**\n*manual-apply*.zip\n",
        encoding="utf-8")
    report = Report()
    check_org_consistency(tmp_path, report)
    assert report.findings == []


def test_org_consistency_rejects_old_readme_and_gitignore(tmp_path):
    (tmp_path / "README.md").write_text("# NaaB Security Checklist\n",
                                        encoding="utf-8")
    (tmp_path / ".gitignore").write_text("dist/\n*.zip\n", encoding="utf-8")
    report = Report()
    check_org_consistency(tmp_path, report)
    codes = [f.code for f in report.findings]
    assert codes.count("ORG-CONSISTENCY-README") == 3
    assert codes.count("ORG-CONSISTENCY-GITIGNORE") == 2
