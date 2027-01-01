# SPDX-License-Identifier: Apache-2.0
"""Automated tests for the NaaB Security Checklist validation tooling.

Licensed under the Apache License, Version 2.0.

Run with::

    py -3 -m pytest tests -q

The tests use the repository's own documents where a realistic fixture is
useful, and purpose-built fixtures under ``tests/fixtures`` where a document
must deliberately violate a rule.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from naabcheck.checks import (  # noqa: E402
    check_asvs_citations,
    check_checklist_structure,
    check_control_ids,
    check_control_references,
    check_domain_indexes,
    check_empty_documents,
    check_internal_links,
    check_markdown_hygiene,
    check_mappings,
    check_orphaned_documents,
    check_source_registry,
)
from naabcheck.model import (  # noqa: E402
    REVIEW_STATE_CONTROL_STATUS,
    Report,
)
from naabcheck.anchors import github_anchor  # noqa: E402
from naabcheck.nav import navigation_problems  # noqa: E402
from naabcheck.parser import parse_document  # noqa: E402
from naabcheck.registry import (  # noqa: E402
    ControlRecord,
    SourceRecord,
    load_asvs_requirements,
    load_control_registry,
    load_source_registry,
)
from naabcheck.report import load_documents  # noqa: E402
from naabcheck.workflows import (  # noqa: E402
    check_action_pins,
    check_workflow,
    check_workflows,
    load_workflow,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def parse(tmp_path: Path, name: str, content: str):
    """Write ``content`` to a temporary file and parse it."""
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return parse_document(path, name, content)


def codes(report: Report) -> set[str]:
    """Return the set of finding codes recorded in ``report``."""
    return {finding.code for finding in report.findings}


# --------------------------------------------------------------------------- #
# Parser
# --------------------------------------------------------------------------- #


class TestParser:
    """Unit tests for the Markdown parser."""

    def test_finds_headings_with_line_numbers(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# Title\n\nSome text.\n\n## Section One\n\nMore text.\n",
        )
        assert ("Title", 1) in [(text, line) for _, text, line in doc.headings]
        assert ("Section One", 5) in [(text, line) for _, text, line in doc.headings]

    def test_ignores_headings_inside_fenced_code(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# Title\n\n```bash\n# not a heading\n```\n\n## Real\n",
        )
        headings = [text for _, text, _ in doc.headings]
        assert "not a heading" not in headings
        assert "Real" in headings

    def test_collects_control_fields(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "### WEB-SESS-001 Session Cookies\n\n"
            "- **Requirement:** The cookie is Secure.\n"
            "- **Priority:** Required\n"
            "- **Verification Procedure:**\n"
            "  1. Inspect the header.\n"
            "  2. Record the result.\n",
        )
        assert len(doc.controls) == 1
        control = doc.controls[0]
        assert control.control_id == "WEB-SESS-001"
        assert control.field("Priority").value == "Required"
        procedure = control.field("Verification Procedure")
        assert any("Inspect the header" in line for line in procedure.continuation_lines)

    def test_extracts_inline_links_and_bare_urls(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "See [the docs](https://example.com/docs) and https://example.org/x\n",
        )
        targets = [target for target, _ in doc.links]
        assert "https://example.com/docs" in targets
        assert any(url == "https://example.org/x" for url, _ in doc.bare_urls)

    def test_ignores_links_inside_code_blocks(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "```\n[not a link](https://example.com)\n```\n\n"
            "[real](https://example.org)\n",
        )
        targets = [target for target, _ in doc.links]
        assert targets == ["https://example.org"]

    def test_github_anchor_matches_github_behaviour(self) -> None:
        assert github_anchor("Security Logging") == "security-logging"
        assert github_anchor("1. Purpose") == "1-purpose"
        assert github_anchor("API & Web Services") == "api--web-services"
        assert github_anchor("CORS Configuration") == "cors-configuration"

    def test_detects_checklist_document(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "## Metadata\n\n- **Checklist ID:** WEB-SESS\n",
        )
        assert doc.is_checklist is True

    def test_non_checklist_document_is_not_flagged(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# Just a page\n")
        assert doc.is_checklist is False


# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #


class TestRegistries:
    """Tests for the shipped registries."""

    def test_source_registry_loads(self) -> None:
        sources = load_source_registry(REPO_ROOT)
        assert len(sources) > 30
        assert all(source.source_id for source in sources)
        assert all(source.license for source in sources)

    def test_control_registry_loads(self) -> None:
        from naabcheck.model import (
            ALLOWED_CONTROL_STATUSES,
            CONTROL_ID_RE,
            DOMAIN_CODES,
        )

        registry = load_control_registry(REPO_ROOT)
        assert len(registry) > 1000
        for control_id, record in registry.items():
            assert control_id == record.control_id
            assert CONTROL_ID_RE.match(control_id), control_id
            assert record.title, f"{control_id} has no title"
            assert record.checklist_id, f"{control_id} has no checklist_id"
            assert record.domain_code == control_id.split("-")[0]
            assert record.domain_code in DOMAIN_CODES
            assert record.status in ALLOWED_CONTROL_STATUSES
            assert record.first_published, f"{control_id} has no first_published"
            assert record.last_reviewed, f"{control_id} has no last_reviewed"

    def test_asvs_requirements_are_vendored(self) -> None:
        requirements = load_asvs_requirements(REPO_ROOT)
        assert len(requirements) == 345
        assert "V6.2.1" in requirements
        assert "V17.3.2" in requirements

    def test_asvs_export_contains_no_unknown_chapter(self) -> None:
        requirements = load_asvs_requirements(REPO_ROOT)
        chapters = {requirement.split(".")[0] for requirement in requirements}
        assert chapters == {f"V{index}" for index in range(1, 18)}

    def test_truncated_registry_row_is_rejected(self, tmp_path: Path) -> None:
        from naabcheck.registry import read_csv_rows

        path = tmp_path / "r.csv"
        path.write_text("a,b,c\n1,2\n", encoding="utf-8")
        with pytest.raises(ValueError, match="truncated"):
            read_csv_rows(path)

    def test_blank_control_id_row_is_rejected(self, tmp_path: Path) -> None:
        registry_dir = tmp_path / "docs" / "references"
        registry_dir.mkdir(parents=True)
        (registry_dir / "control-registry.csv").write_text(
            "control_id,title,checklist_id,domain_code,status,"
            "first_published,last_reviewed,successor_id\n"
            ",,,,,,,\n",
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="empty control_id"):
            load_control_registry(tmp_path)

    def test_normalize_url_preserves_query_trailing_slash(self) -> None:
        from naabcheck.registry import normalize_url

        assert (
            normalize_url("https://example.org/?next=/a/b/")
            == "https://example.org?next=/a/b/"
        )
        assert normalize_url("HTTPS://Example.ORG:443/a/#x") == (
            "https://example.org/a"
        )
        assert normalize_url("https://example.org/?next=/a/b") != normalize_url(
            "https://example.org/?next=/a/b/"
        )

    def test_urls_in_strips_sentence_punctuation(self) -> None:
        from naabcheck.registry import _urls_in

        assert _urls_in("See https://example.org/spec.") == {
            "https://example.org/spec"
        }


# --------------------------------------------------------------------------- #
# Checks — negative fixtures
# --------------------------------------------------------------------------- #

VALID_CONTROL = """
### WEB-SESS-001 Session Cookies Are Secure

- **Requirement:** The session cookie carries the Secure attribute.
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
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/
"""


class TestControlIdChecks:
    """Tests for control identifier uniqueness and registry consistency."""

    def test_duplicate_control_id_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", VALID_CONTROL + VALID_CONTROL)
        report = Report()
        check_control_ids({"a.md": doc}, {}, report)
        assert "DUPLICATE-CONTROL-ID" in codes(report)

    def test_unregistered_control_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", VALID_CONTROL)
        report = Report()
        check_control_ids({"a.md": doc}, {}, report)
        assert "CONTROL-NOT-REGISTERED" in codes(report)

    def test_unknown_domain_code_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", VALID_CONTROL.replace("WEB-SESS", "ZZZ-SESS"))
        report = Report()
        check_control_ids({"a.md": doc}, {}, report)
        assert "CONTROL-ID-UNKNOWN-DOMAIN" in codes(report)

    def test_valid_control_produces_no_identifier_errors(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", VALID_CONTROL)
        report = Report()
        check_control_ids(
            {"a.md": doc},
            {
                "WEB-SESS-001": type(
                    "R", (), {"status": "Published", "control_id": "WEB-SESS-001"}
                )()
            },
            report,
        )
        assert "DUPLICATE-CONTROL-ID" not in codes(report)
        assert "CONTROL-NOT-REGISTERED" not in codes(report)
        assert "CONTROL-ID-UNKNOWN-DOMAIN" not in codes(report)


class TestStructureChecks:
    """Tests for checklist structure and required control fields."""

    def test_missing_section_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "## Metadata\n\n- **Checklist ID:** WEB-SESS\n\n## 1. Purpose\n\nText.\n",
        )
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CHECKLIST-MISSING-SECTION" in codes(report)

    def test_missing_metadata_key_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "## Metadata\n\n- **Checklist ID:** WEB-SESS\n",
        )
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CHECKLIST-MISSING-METADATA" in codes(report)

    def test_missing_control_field_is_an_error(self, tmp_path: Path) -> None:
        broken = VALID_CONTROL.replace("- **Remediation:** Set the attribute in the session configuration.\n", "")
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CONTROL-MISSING-FIELD" in codes(report)

    def test_invalid_priority_is_an_error(self, tmp_path: Path) -> None:
        broken = VALID_CONTROL.replace("- **Priority:** Required", "- **Priority:** Critical")
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CONTROL-INVALID-PRIORITY" in codes(report)

    def test_invalid_verification_type_is_an_error(self, tmp_path: Path) -> None:
        broken = VALID_CONTROL.replace(
            "- **Verification Type:** Manual", "- **Verification Type:** Semi-Automatic"
        )
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CONTROL-INVALID-VERIFICATION-TYPE" in codes(report)

    def test_invalid_checklist_status_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "## Metadata\n\n- **Checklist ID:** WEB-SESS\n- **Status:** Final\n",
        )
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CHECKLIST-STATUS-VALUE" in codes(report)

    def test_weak_procedure_is_reported(self, tmp_path: Path) -> None:
        broken = VALID_CONTROL.replace(
            "- **Verification Procedure:**\n  1. Capture the Set-Cookie header.\n  2. Confirm the attribute is present.\n",
            "- **Verification Procedure:** Look at the cookie.\n",
        )
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CONTROL-WEAK-PROCEDURE" in codes(report)

    def test_controls_without_checklist_metadata_are_rejected(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", VALID_CONTROL)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CHECKLIST-INVALID-FORMAT" in codes(report)

    def test_insecure_http_reference_is_reported(self, tmp_path: Path) -> None:
        broken = VALID_CONTROL.replace(
            "https://asvs.owasp.org/",
            "http://asvs.owasp.org/",
        )
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CONTROL-INSECURE-REFERENCE-URL" in codes(report)

    def test_missing_control_in_assessment_summary_is_reported(self, tmp_path: Path) -> None:
        valid_fixture = (FIXTURES / "valid-checklist.md").read_text(encoding="utf-8")
        broken = valid_fixture.replace(
            "| WEB-SESS-001 | Session Cookies Carry the Secure Attribute | Required | NOT-TESTED | | | | |\n",
            "| Control | Row | Pending | NOT-TESTED | | | | |\n",
        )
        doc = parse(tmp_path, "a.md", broken)
        report = Report()
        check_checklist_structure(REPO_ROOT, {"a.md": doc}, report)
        assert "CHECKLIST-SUMMARY-MISSING-CONTROL" in codes(report)


class TestLinkChecks:
    """Tests for internal link resolution."""

    def test_broken_internal_link_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See [missing](./does-not-exist.md).\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)

    def test_valid_internal_link_passes(self, tmp_path: Path) -> None:
        (tmp_path / "target.md").write_text("# Target\n", encoding="utf-8")
        doc = parse(tmp_path, "a.md", "See [target](./target.md).\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" not in codes(report)

    def test_external_links_are_not_checked_locally(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "[x](https://example.com/never/exists)\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" not in codes(report)

    def test_link_escaping_the_repository_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "[x](../../outside.md)\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)

    def test_broken_heading_anchor_triggers_warning(self, tmp_path: Path) -> None:
        target_doc = parse(tmp_path, "target.md", "# Title\n\n## Known Heading\n")
        src_doc = parse(
            tmp_path,
            "a.md",
            "See [valid](./target.md#known-heading) and [bad](./target.md#missing-anchor).\n",
        )
        report = Report()
        check_internal_links(
            tmp_path,
            {"target.md": target_doc, "a.md": src_doc},
            report,
        )
        assert "BROKEN-ANCHOR" in codes(report)
        assert len([f for f in report.findings if f.code == "BROKEN-ANCHOR"]) == 1

    def test_reference_style_internal_links_are_checked(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "See [missing][ref].\n\n[ref]: ./does-not-exist.md\n",
        )
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)


class TestAsvsChecks:
    """Tests for ASVS citation authenticity."""

    def test_known_requirement_passes(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "Reference: OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/\n",
        )
        report = Report()
        check_asvs_citations({"a.md": doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-REQUIREMENT" not in codes(report)

    def test_invented_requirement_fails(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "Reference: OWASP ASVS v5.0.0, V6.2.99 — https://asvs.owasp.org/\n",
        )
        report = Report()
        check_asvs_citations({"a.md": doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)

    def test_wrong_version_fails(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "Reference: OWASP ASVS v4.0.3, V6.2.1 — https://asvs.owasp.org/\n",
        )
        report = Report()
        check_asvs_citations({"a.md": doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-VERSION" in codes(report)

    def test_missing_export_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "text\n")
        report = Report()
        check_asvs_citations({"a.md": doc}, {}, report)
        assert "ASVS-EXPORT-MISSING" in codes(report)


class TestSourceRegistryChecks:
    """Tests for source registry integrity and URL coverage."""

    def test_unregistered_url_is_reported(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/04-web-application-security/index.md",
            "See https://not-registered.example.org/page for details.\n",
        )
        report = Report()
        check_source_registry(
            {"docs/04-web-application-security/index.md": doc},
            load_source_registry(REPO_ROOT),
            report,
        )
        assert "UNREGISTERED-SOURCE-URL" in codes(report)

    def test_unregistered_inline_markdown_url_is_reported(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/04-web-application-security/index.md",
            "See [spec](https://not-registered.example.org/spec) for details.\n",
        )
        report = Report()
        check_source_registry(
            {"docs/04-web-application-security/index.md": doc},
            load_source_registry(REPO_ROOT),
            report,
        )
        assert "UNREGISTERED-SOURCE-URL" in codes(report)

    def test_source_markdown_sync_detects_drift(self, tmp_path: Path) -> None:
        from naabcheck.checks import check_source_markdown_sync

        refs = tmp_path / "docs" / "references"
        refs.mkdir(parents=True)
        (refs / "source-registry.md").write_text("# Stale\n", encoding="utf-8")
        report = Report()
        check_source_markdown_sync(tmp_path, load_source_registry(REPO_ROOT), report)
        assert "SOURCE-MARKDOWN-OUT-OF-SYNC" in codes(report)

    def test_registered_url_passes(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/04-web-application-security/index.md",
            "See https://asvs.owasp.org/ for details.\n",
        )
        report = Report()
        check_source_registry(
            {"docs/04-web-application-security/index.md": doc},
            load_source_registry(REPO_ROOT),
            report,
        )
        assert "UNREGISTERED-SOURCE-URL" not in codes(report)

    def test_repository_governance_documents_are_exempt(self, tmp_path: Path) -> None:
        """Root governance documents may link to non-standard resources."""
        doc = parse(
            tmp_path,
            "CODE_OF_CONDUCT.md",
            "See https://example.org/conduct for the full text.\n",
        )
        report = Report()
        check_source_registry(
            {"CODE_OF_CONDUCT.md": doc},
            load_source_registry(REPO_ROOT),
            report,
        )
        assert "UNREGISTERED-SOURCE-URL" not in codes(report)


class TestControlReferenceChecks:
    """Tests for control identifier references in prose."""

    def test_unknown_control_reference_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "The control WEB-SESS-999 applies here.\n")
        report = Report()
        check_control_references({"a.md": doc}, {}, report)
        assert "UNKNOWN-CONTROL-REFERENCE" in codes(report)

    def test_non_control_identifier_is_ignored(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See NIST-SP800-218 and XXX-YYY-001.\n")
        report = Report()
        check_control_references({"a.md": doc}, {}, report)
        assert "UNKNOWN-CONTROL-REFERENCE" not in codes(report)

    def test_unknown_control_reference_in_checklist_is_an_error(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/04-web-application-security/sample.md",
            "## Metadata\n\n- **Checklist ID:** WEB-SESS\n\n"
            "## 1. Purpose\n\nDepends on WEB-SESS-999.\n",
        )
        report = Report()
        check_control_references({"docs/04-web-application-security/sample.md": doc}, {}, report)
        assert "UNKNOWN-CONTROL-REFERENCE" in codes(report)

    def test_known_control_reference_passes(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "The control WEB-SESS-001 applies here.\n")
        report = Report()
        check_control_references(
            {"a.md": doc},
            {
                "WEB-SESS-001": type(
                    "R", (), {"status": "Published", "control_id": "WEB-SESS-001"}
                )()
            },
            report,
        )
        assert "UNKNOWN-CONTROL-REFERENCE" not in codes(report)


class TestPlaceholderChecks:
    """Tests for unresolved template slots."""

    def test_template_slot_is_reported(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "The value is [Checklist Title] here.\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "PLACEHOLDER-SLOT" in codes(report)

    def test_link_text_is_not_a_placeholder(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "[Required](./x.md) is a priority.\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "PLACEHOLDER-SLOT" not in codes(report)

    def test_assessment_status_in_brackets_is_allowed(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "| Status | `PASS` | `N/A` |\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "PLACEHOLDER-SLOT" not in codes(report)

    def test_editorial_marker_is_reported(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "TODO: write this section.\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"a.md": doc}, report)
        assert "PLACEHOLDER-TEXT" in codes(report)

    def test_templates_are_exempt(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "templates/checklist-template.md", "[Checklist Title]\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {"templates/checklist-template.md": doc}, report)
        assert "PLACEHOLDER-SLOT" not in codes(report)


class TestDomainIndexChecks:
    """Tests for the domain index pages."""

    def test_missing_index_is_an_error(self, tmp_path: Path) -> None:
        report = Report()
        check_domain_indexes(tmp_path, {}, report)
        assert "DOMAIN-MISSING-INDEX" in codes(report)

    def test_thin_index_is_an_error(self, tmp_path: Path) -> None:
        index = tmp_path / "docs" / "02-network-security"
        index.mkdir(parents=True)
        (index / "index.md").write_text("# Short\n\nToo short.\n", encoding="utf-8")
        documents = load_documents(tmp_path)
        report = Report()
        check_domain_indexes(tmp_path, documents, report)
        assert "DOMAIN-THIN-INDEX" in codes(report)

    def test_invalid_status_is_an_error(self, tmp_path: Path) -> None:
        index = tmp_path / "docs" / "02-network-security"
        index.mkdir(parents=True)
        (index / "index.md").write_text(
            "# Network\n\n" + ("Content. " * 60) + "\n\n**Status:** Not Real\n",
            encoding="utf-8",
        )
        documents = load_documents(tmp_path)
        report = Report()
        check_domain_indexes(tmp_path, documents, report)
        assert "DOMAIN-INDEX-STATUS-VALUE" in codes(report)


class TestMappingChecks:
    """Tests for the standards mapping files."""

    def _write_mapping(self, tmp_path: Path, body: str) -> Path:
        mappings = tmp_path / "mappings"
        mappings.mkdir(parents=True, exist_ok=True)
        path = mappings / "owasp-asvs.csv"
        path.write_text(
            "internal_control_id,external_standard,external_control_id,"
            "external_version,relationship,notes\n" + body,
            encoding="utf-8",
        )
        return path

    def test_bad_header_is_an_error(self, tmp_path: Path) -> None:
        mappings = tmp_path / "mappings"
        mappings.mkdir(parents=True, exist_ok=True)
        (mappings / "x.csv").write_text("a,b,c\n1,2,3\n", encoding="utf-8")
        report = Report()
        check_mappings(tmp_path, {}, {}, {}, report)
        assert "MAPPING-BAD-HEADER" in codes(report)

    def test_unknown_internal_control_is_an_error(self, tmp_path: Path) -> None:
        self._write_mapping(
            tmp_path,
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.1,5.0.0,Direct,\n",
        )
        report = Report()
        check_mappings(tmp_path, {}, {}, load_asvs_requirements(REPO_ROOT), report)
        assert "MAPPING-UNKNOWN-CONTROL" in codes(report)

    def test_unloaded_registries_do_not_cascade(self, tmp_path: Path) -> None:
        # None means "registry failed to load; root cause already
        # reported" — dependent checks are skipped instead of emitting
        # one secondary finding per mapping row.
        self._write_mapping(
            tmp_path,
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.1,5.0.0,Direct,\n",
        )
        report = Report()
        check_mappings(tmp_path, {}, None, None, report, None)
        found = codes(report)
        assert "MAPPING-UNKNOWN-CONTROL" not in found
        assert "MAPPING-UNKNOWN-STANDARD" not in found
        assert "MAPPING-UNKNOWN-ASVS-REQUIREMENT" not in found

    def test_missing_notes_on_partial_is_an_error(self, tmp_path: Path) -> None:
        self._write_mapping(
            tmp_path,
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.1,5.0.0,Partial,\n",
        )
        control = ControlRecord(
            control_id="WEB-SESS-001",
            title="Session Cookies",
            checklist_id="WEB-SESS",
            domain_code="WEB",
            status="Published",
            first_published="2026-11-12",
            last_reviewed="2026-11-12",
            successor_id="",
        )
        report = Report()
        check_mappings(
            tmp_path,
            {},
            {"WEB-SESS-001": control},
            load_asvs_requirements(REPO_ROOT),
            report,
        )
        assert "MAPPING-MISSING-NOTES" in codes(report)

    def test_unknown_asvs_requirement_is_an_error(self, tmp_path: Path) -> None:
        self._write_mapping(
            tmp_path,
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.99,5.0.0,Direct,\n",
        )
        control = ControlRecord(
            control_id="WEB-SESS-001",
            title="Session Cookies",
            checklist_id="WEB-SESS",
            domain_code="WEB",
            status="Published",
            first_published="2026-11-12",
            last_reviewed="2026-11-12",
            successor_id="",
        )
        report = Report()
        check_mappings(
            tmp_path,
            {},
            {"WEB-SESS-001": control},
            load_asvs_requirements(REPO_ROOT),
            report,
        )
        assert "MAPPING-UNKNOWN-ASVS-REQUIREMENT" in codes(report)

    def test_docs_mappings_directory_supported(self, tmp_path: Path) -> None:
        docs_mappings = tmp_path / "docs" / "mappings"
        docs_mappings.mkdir(parents=True, exist_ok=True)
        (docs_mappings / "bad.csv").write_text("a,b,c\n", encoding="utf-8")
        report = Report()
        check_mappings(tmp_path, {}, {}, {}, report)
        assert "MAPPING-BAD-HEADER" in codes(report)


# --------------------------------------------------------------------------- #
# The repository itself
# --------------------------------------------------------------------------- #


class TestRepositoryState:
    """Assertions about the repository as shipped."""

    def test_all_twenty_domain_indexes_exist(self) -> None:
        from naabcheck.model import SECURITY_DOMAINS

        for domain in SECURITY_DOMAINS:
            index = REPO_ROOT / "docs" / domain / "index.md"
            assert index.is_file(), f"missing domain index: {domain}"

    def test_twenty_domain_directories_and_twenty_two_codes(self) -> None:
        from naabcheck.model import DOMAIN_CODES, SECURITY_DOMAINS

        assert len(SECURITY_DOMAINS) == 20
        assert len(DOMAIN_CODES) == 22
        assert len(set(DOMAIN_CODES)) == 22

    def test_control_ids_in_the_repository_are_unique(self) -> None:
        documents = load_documents(REPO_ROOT)
        seen: dict[str, str] = {}
        for relative, doc in documents.items():
            for control in doc.controls:
                assert control.control_id not in seen, (
                    f"{control.control_id} defined in both "
                    f"{seen.get(control.control_id)} and {relative}"
                )
                seen[control.control_id] = relative

    def test_registry_control_ids_are_unique(self) -> None:
        """The CSV itself must hold one row per identifier.

        Counting rows in the file (not keys of the loader's dict, where a
        duplicate would already have been overwritten) is what makes this
        assertion able to fail.
        """
        import csv

        path = REPO_ROOT / "docs" / "references" / "control-registry.csv"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        ids = [row["control_id"] for row in rows]
        assert len(ids) == len(set(ids)), "duplicate control_id rows in the registry"
        assert len(ids) > 1000

    def test_every_registered_control_has_a_known_domain_code(self) -> None:
        from naabcheck.model import DOMAIN_CODES

        for control_id in load_control_registry(REPO_ROOT):
            assert control_id.split("-")[0] in DOMAIN_CODES

    def test_licence_files_are_present_and_non_trivial(self) -> None:
        for name in ("CC-BY-SA-4.0.txt", "Apache-2.0.txt"):
            path = REPO_ROOT / "LICENSES" / name
            assert path.is_file()
            assert path.stat().st_size > 5000, f"{name} looks truncated"

    def test_third_party_notices_names_every_owasp_source(self) -> None:
        notices = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        for project in (
            "Application Security Verification Standard",
            "Top 10",
            "API Security Top 10",
            "Web Security Testing Guide",
            "Mobile Application Security Verification Standard",
            "Top 10 for LLM and GenAI",
            "Cheat Sheet Series",
        ):
            assert project in notices, f"{project} is missing from the notices"

    def test_cis_content_is_not_reproduced(self) -> None:
        """CIS material must be referenced by identifier only."""
        notices = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        lowered = notices.lower()
        assert "identifiers and names only" in lowered
        assert "member-gated" in lowered
        assert "not reproduce" in lowered

    def test_published_checklists_are_registered(self) -> None:
        """Every control of every checklist is registered in the matching state."""
        from naabcheck.registry import load_control_registry

        documents = load_documents(REPO_ROOT)
        checklists = {name: doc for name, doc in documents.items() if doc.is_checklist}
        assert checklists, "no checklist documents were found"

        registry = load_control_registry(REPO_ROOT)
        for name, document in sorted(checklists.items()):
            assert document.controls, f"{name} defines no controls"
            review_state = document.metadata.get("Review State")
            assert review_state is not None, f"{name} declares no review state"
            expected = REVIEW_STATE_CONTROL_STATUS[review_state.value.strip()]
            for control in document.controls:
                assert control.control_id in registry, (
                    f"{name}: control '{control.control_id}' is not registered"
                )
                assert registry[control.control_id].status == expected, (
                    f"{name}: control '{control.control_id}' is registered as "
                    f"'{registry[control.control_id].status}', expected "
                    f"'{expected}'"
                )

    def test_unreviewed_controls_are_not_registered_as_published(self) -> None:
        """A control that has not been reviewed must not be `Published`.

        Passing the automated validation is not a technical review. A
        checklist that is still at `Authoring Complete` therefore has its
        controls registered as `Draft`.
        """
        from naabcheck.registry import load_control_registry

        registry = load_control_registry(REPO_ROOT)
        documents = load_documents(REPO_ROOT)

        unreviewed = 0
        for name, document in sorted(documents.items()):
            review_state = document.metadata.get("Review State")
            if review_state is None:
                continue
            if review_state.value.strip() == "Published":
                continue
            unreviewed += 1
            for control in document.controls:
                record = registry.get(control.control_id)
                assert record is not None
                assert record.status != "Published", (
                    f"{name}: control '{control.control_id}' is registered as "
                    "Published although the checklist has not been reviewed"
                )
        assert unreviewed, "no unreviewed checklist was found"

    def test_reserved_identifiers_are_not_reused(self) -> None:
        """A reserved identifier is not defined in any document."""
        from naabcheck.registry import load_control_registry

        registry = load_control_registry(REPO_ROOT)
        documents = load_documents(REPO_ROOT)
        defined = {
            control.control_id
            for document in documents.values()
            for control in document.controls
        }
        for control_id, record in sorted(registry.items()):
            if record.status != "Reserved":
                continue
            assert control_id not in defined, (
                f"'{control_id}' is reserved in the registry but defined in a "
                "document; the reservation has been allocated and must be "
                "promoted"
            )

    def test_workflows_are_pinned_to_commit_shas(self) -> None:
        """Every action in every shipped workflow is pinned to a full SHA.

        Evaluated on the parsed YAML, so quoted ``uses:`` values cannot hide
        a floating ref and both ``.yml`` and ``.yaml`` files are covered.
        """
        workflow_dir = REPO_ROOT / ".github" / "workflows"
        paths = sorted(workflow_dir.glob("*.yml")) + sorted(workflow_dir.glob("*.yaml"))
        assert paths, "no workflow files found"
        for path in paths:
            problems = check_action_pins(path)
            assert problems == [], f"{path}: {problems}"


class TestControlIdentifierScheme:
    """Tests for the control identifier scheme and its parsing."""

    def test_long_topic_codes_are_recognised(self) -> None:
        """A topic code of up to eight characters parses as a control.

        The Phase 1 scheme allowed two to five characters, which silently
        rejected the published checklist identifiers ``NET-REMOTE``,
        ``NET-WIRELESS``, ``NET-IDSIPS`` and ``NET-EXPOSE`` and made the
        validator parse those documents as containing no controls at all.
        """
        from naabcheck.model import (
            CHECKLIST_ID_RE,
            CONTROL_HEADING_RE,
            CONTROL_ID_RE,
            CONTROL_ID_TOKEN_RE,
        )

        for topic in ("REMOTE", "WIRELESS", "IDSIPS", "EXPOSE"):
            control_id = f"NET-{topic}-001"
            assert CONTROL_ID_RE.match(control_id), f"{control_id} rejected"
            assert CONTROL_ID_TOKEN_RE.search(f"see {control_id} for details")
            assert CHECKLIST_ID_RE.match(f"NET-{topic}")

            match = CONTROL_HEADING_RE.match(f"{control_id} A Control Title")
            assert match is not None, f"{control_id} heading rejected"
            assert match.group("id") == control_id
            assert match.group("title") == "A Control Title"

    def test_published_checklists_yield_controls(self) -> None:
        """Every checklist document is parsed as defining at least one control.

        A document that fails to parse produces no controls and therefore
        no errors, so this check guards against the whole class of silent
        parse failures.
        """
        documents = load_documents(REPO_ROOT)
        checklists = {
            name: doc for name, doc in documents.items() if doc.is_checklist
        }
        assert checklists, "no checklist documents were found"
        for name, document in sorted(checklists.items()):
            assert document.controls, f"{name} parsed as defining no controls"

    def test_control_identifiers_are_unique(self) -> None:
        """No control identifier is defined in two documents."""
        seen: dict[str, str] = {}
        documents = load_documents(REPO_ROOT)
        for name, document in sorted(documents.items()):
            for control in document.controls:
                assert control.control_id not in seen, (
                    f"{control.control_id} is defined in both "
                    f"{seen.get(control.control_id)} and {name}"
                )
                seen[control.control_id] = name


class TestRegistryUpdate:
    """Tests for the control registry update behaviour."""

    def _update(self, root: Path) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "build_registry", REPO_ROOT / "scripts" / "build-registry.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.update(root)

    def test_a_reserved_identifier_is_promoted_when_its_control_is_published(
        self,
    ) -> None:
        """A reservation becomes `Draft` when the control is authored.

        The reservation exists so that the identifier is not reused for
        something else. Authoring the control that fulfils it must change
        the row's status in place, not delete the row and append a new one,
        so that the registry's ordering and its history are preserved.

        The state it moves to depends on the checklist's review state: a
        control in a checklist whose authoring is complete but which has not
        been independently reviewed is `Draft`, not `Published`.
        """
        import csv

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs" / "references").mkdir(parents=True)
            (root / "scripts").mkdir()

            registry = root / "docs" / "references" / "control-registry.csv"
            registry.write_text(
                "control_id,title,checklist_id,domain_code,status,"
                "first_published,last_reviewed,successor_id\n"
                "NET-TEST-001,Reserved for the first test control,NET-TEST,NET,"
                "Reserved,2026-11-12,2026-11-12,\n",
                encoding="utf-8",
            )

            document = root / "docs" / "sample.md"
            document.write_text(
                "# Sample\n\n"
                "## Metadata\n\n"
                "- **Checklist ID:** NET-TEST\n"
                "- **Domain:** 02 · Network Security\n"
                "- **Version:** 1.0.0\n"
                "- **Status:** Draft\n"
                "- **Review State:** Authoring Complete\n"
                "- **Created:** 2026-11-12\n"
                "- **Last Reviewed:** 2026-11-12\n"
                "- **Review Frequency:** Annual\n"
                "- **Applicable Environments:** Test\n"
                "- **Maintainer:** NaaB Security Checklist Maintainers\n\n"
                "## 1. Purpose\n\nPurpose.\n\n"
                "## 2. Scope\n\n**In scope**\n\n- A\n\n"
                "**Out of scope**\n\n- B\n\n"
                "## 3. Applicability\n\nText.\n\n"
                "## 4. Prerequisites\n\nText.\n\n"
                "## 5. Security Checklist\n\n"
                "### NET-TEST-001 The First Test Control\n\n"
                "- **Requirement:** A requirement.\n"
                "- **Security Objective:** An objective.\n"
                "- **Risk:** A risk.\n"
                "- **Applicability:** Applies.\n"
                "- **Priority:** Required\n"
                "- **Verification Type:** Manual\n"
                "- **Verification Procedure:**\n"
                "  1. A step.\n"
                "- **Expected Result:** A result.\n"
                "- **Evidence:** Evidence.\n"
                "- **Remediation:** Remediation.\n"
                "- **References:** A reference.\n\n"
                "## 6. Assessment Summary\n\n"
                "| Control ID | Control Title | Priority | Status |\n"
                "|---|---|---|---|\n"
                "| NET-TEST-001 | The First Test Control | Required | NOT-TESTED |\n\n"
                "## 7. References\n\n- A reference.\n",
                encoding="utf-8",
            )

            self._update(root)

            with registry.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.reader(handle))

            assert len(rows) == 2, "the reservation row must not be duplicated"
            assert rows[1][0] == "NET-TEST-001"
            assert rows[1][4] == "Draft", (
                "a control in an unreviewed checklist must not be registered "
                "as Published"
            )
            assert rows[1][1] == "The First Test Control"

            # The operation is idempotent.
            self._update(root)
            with registry.open("r", encoding="utf-8-sig", newline="") as handle:
                assert len(list(csv.reader(handle))) == 2

    def test_a_control_is_published_only_when_its_checklist_is(self) -> None:
        """A checklist at `Published` has its controls registered as published."""
        import csv

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs" / "references").mkdir(parents=True)
            (root / "scripts").mkdir()

            registry = root / "docs" / "references" / "control-registry.csv"
            registry.write_text(
                "control_id,title,checklist_id,domain_code,status,"
                "first_published,last_reviewed,successor_id\n"
                "NET-TEST-001,The First Test Control,NET-TEST,NET,"
                "Draft,2026-11-12,2026-11-12,\n",
                encoding="utf-8",
            )

            document = root / "docs" / "sample.md"
            document.write_text(
                "# Sample\n\n"
                "## Metadata\n\n"
                "- **Checklist ID:** NET-TEST\n"
                "- **Domain:** 02 · Network Security\n"
                "- **Version:** 1.0.0\n"
                "- **Status:** Published\n"
                "- **Review State:** Published\n"
                "- **Created:** 2026-11-12\n"
                "- **Last Reviewed:** 2026-11-12\n"
                "- **Review Frequency:** Annual\n"
                "- **Applicable Environments:** Test\n"
                "- **Maintainer:** NaaB Security Checklist Maintainers\n\n"
                "## 1. Purpose\n\nPurpose.\n\n"
                "## 2. Scope\n\n**In scope**\n\n- A\n\n"
                "**Out of scope**\n\n- B\n\n"
                "## 3. Applicability\n\nText.\n\n"
                "## 4. Prerequisites\n\nText.\n\n"
                "## 5. Security Checklist\n\n"
                "### NET-TEST-001 The First Test Control\n\n"
                "- **Requirement:** A requirement.\n"
                "- **Security Objective:** An objective.\n"
                "- **Risk:** A risk.\n"
                "- **Applicability:** Applies.\n"
                "- **Priority:** Required\n"
                "- **Verification Type:** Manual\n"
                "- **Verification Procedure:**\n"
                "  1. A step.\n"
                "- **Expected Result:** A result.\n"
                "- **Evidence:** Evidence.\n"
                "- **Remediation:** Remediation.\n"
                "- **References:** A reference.\n\n"
                "## 6. Assessment Summary\n\n"
                "| Control ID | Control Title | Priority | Status |\n"
                "|---|---|---|---|\n"
                "| NET-TEST-001 | The First Test Control | Required | NOT-TESTED |\n\n"
                "## 7. References\n\n- A reference.\n",
                encoding="utf-8",
            )

            self._update(root)

            with registry.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.reader(handle))
            assert rows[1][4] == "Published"


class TestChecklistLifecycle:
    """Tests for the distinction between document release and control state."""

    def test_review_state_must_agree_with_status(self) -> None:
        """A `Published` checklist must also be at the `Published` milestone."""
        from naabcheck.model import (
            ALLOWED_CHECKLIST_REVIEW_STATES,
            CHECKLIST_STATUS_REVIEW_STATES,
        )

        assert set(CHECKLIST_STATUS_REVIEW_STATES) == {
            "Draft",
            "Review",
            "Published",
            "Retired",
        }
        for review_state in ALLOWED_CHECKLIST_REVIEW_STATES:
            permitted = [
                status
                for status, states in CHECKLIST_STATUS_REVIEW_STATES.items()
                if review_state in states
            ]
            assert permitted, f"{review_state} maps to no release status"

    def test_a_draft_checklist_cannot_be_marked_published(self) -> None:
        """`Draft` and `Published` are never permitted together."""
        from naabcheck.model import CHECKLIST_STATUS_REVIEW_STATES

        assert "Published" not in CHECKLIST_STATUS_REVIEW_STATES["Draft"]
        assert "Published" in CHECKLIST_STATUS_REVIEW_STATES["Published"]

    def test_status_review_state_mismatch_is_rejected_in_a_document(
        self, tmp_path: Path
    ) -> None:
        """The status/review-state rule fires on a real document, not just the table."""
        inconsistent = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc(
                "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
            )
            .replace("- **Status:** Draft\n", "- **Status:** Published\n")
            .replace(
                "- **Review State:** Authoring In Progress\n",
                "- **Review State:** Authoring Complete\n",
            ),
        )
        report = Report()
        check_checklist_structure(tmp_path, {inconsistent.rel_path: inconsistent}, report)
        assert "CHECKLIST-STATUS-REVIEW-STATE" in codes(report)

    def test_review_state_field_is_required(self) -> None:
        """Every checklist declares its review state."""
        from naabcheck.model import CHECKLIST_METADATA_KEYS

        assert "Review State" in CHECKLIST_METADATA_KEYS

    def test_domain_02_is_not_published(self) -> None:
        """Domain 02 remains unreviewed, so it is neither released nor promoted."""
        from naabcheck.model import PUBLISHED_CHECKLIST_STATUSES

        documents = load_documents(REPO_ROOT)
        domain = {
            name: doc
            for name, doc in documents.items()
            if name.startswith("docs/02-network-security/")
            and doc.is_checklist
        }
        assert domain, "no Domain 02 checklists were found"
        for name, document in domain.items():
            assert document.metadata["Status"].value.strip() not in (
                PUBLISHED_CHECKLIST_STATUSES
            ), f"{name} is marked Published before its technical review"
            # Promotion to Technical Review is a legitimate future step; what
            # must never happen without review is publication.
            assert document.metadata["Review State"].value.strip() not in (
                "Technical Review",
                "Published",
            ), f"{name} claims a reviewed state"


class TestNavigation:
    """Tests for the navigation generator."""

    def test_generated_navigation_matches_the_declared_navigation(self) -> None:
        """The generated target sequence must equal the declared one, in order."""
        import re

        from naabcheck.nav import build_nav_yaml, navigation_problems

        generated = re.findall(
            r":\s*\"?(\S+\.md)\"?\s*$", build_nav_yaml(REPO_ROOT), re.MULTILINE
        )

        config = load_workflow(REPO_ROOT / "mkdocs.yml")
        declared: list[str] = []

        def walk(node) -> None:
            if isinstance(node, str):
                declared.append(node)
            elif isinstance(node, list):
                for item in node:
                    walk(item)
            elif isinstance(node, dict):
                for value in node.values():
                    walk(value)

        walk(config.get("nav") or [])
        declared = [target.split("#", 1)[0] for target in declared if "://" not in target]

        assert generated == declared, (
            "generated navigation sequence differs from mkdocs.yml: "
            f"only generated={[t for t in generated if t not in declared][:5]}, "
            f"only declared={[t for t in declared if t not in generated][:5]}"
        )
        assert navigation_problems(REPO_ROOT) == []

    def test_navigation_entries_use_the_document_title(self) -> None:
        """A navigation entry is titled from the document's own heading."""
        from naabcheck.nav import _document_title

        path = REPO_ROOT / "docs" / "02-network-security" / "ids-ips-security.md"
        assert _document_title(path) == "Intrusion Detection and Prevention Security"

    def test_navigation_paths_are_relative_to_the_documentation_directory(
        self,
    ) -> None:
        """MkDocs resolves a navigation entry relative to ``docs_dir``."""
        from naabcheck.nav import build_nav_yaml

        generated = build_nav_yaml(REPO_ROOT)
        assert "02-network-security/dns-security.md" in generated
        assert "docs/02-network-security/dns-security.md" not in generated


class TestMarkdownLintCoverage:
    """Tests for the Markdown lint discovery policy."""

    def _discover(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "check_markdown", REPO_ROOT / "scripts" / "check-markdown.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.discover(REPO_ROOT)

    def test_every_markdown_file_is_accounted_for(self) -> None:
        """Every Markdown file is either linted or ignored with a stated reason."""
        applicable, ignored = self._discover()
        assert applicable, "no Markdown files were discovered"
        assert all(reason for _, reason in ignored), "an ignored file has no reason"

        # discover() now accounts for every Markdown file, including those
        # inside excluded directories (counted as ignored with a reason), so
        # the comparison set is the whole tree.
        on_disk = {
            path.relative_to(REPO_ROOT).as_posix()
            for path in REPO_ROOT.rglob("*.md")
            if path.is_file()
        }
        accounted = {path.as_posix() for path in applicable} | {
            path.as_posix() for path, _ in ignored
        }
        assert accounted == on_disk, (
            "files not accounted for by the lint policy: "
            f"{sorted(on_disk - accounted)}"
        )

    def test_empty_repository_fails_even_in_list_mode(
        self, tmp_path: Path
    ) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "check_markdown_empty", REPO_ROOT / "scripts" / "check-markdown.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.main(["--root", str(tmp_path), "--list"]) == 1
        assert module.main(["--root", str(tmp_path), "--report"]) == 1

    def test_project_authored_files_are_not_ignored(self) -> None:
        """The pull request template and vendor notes are project-authored."""
        applicable, _ = self._discover()
        names = {path.as_posix() for path in applicable}
        assert ".github/PULL_REQUEST_TEMPLATE.md" in names
        assert "docs/references/vendor/README.md" in names
        assert "LICENSES/README.md" in names

    def test_fixtures_are_ignored(self) -> None:
        """The deliberately imperfect fixtures are excluded from linting."""
        applicable, ignored = self._discover()
        names = {path.as_posix() for path in applicable}
        for fixture in (
            "tests/fixtures/valid-checklist.md",
            "tests/fixtures/duplicate-control.md",
            "tests/fixtures/missing-field.md",
            "tests/fixtures/bad-priority.md",
        ):
            assert fixture not in names
            assert fixture in {path.as_posix() for path, _ in ignored}


class TestWorkflowChecks:
    """Tests for the GitHub Actions workflow validation."""

    def test_repository_workflows_are_valid(self) -> None:
        problems = check_workflows(REPO_ROOT)
        assert problems == [], "\n".join(problems)

    def test_on_key_is_read_as_a_string(self) -> None:
        """YAML 1.1 parses a bare ``on`` as a boolean; the loader must avoid that."""
        path = REPO_ROOT / ".github" / "workflows" / "validate.yml"
        document = load_workflow(path)
        assert "on" in document
        assert True not in document

    def test_broad_job_permission_is_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.yml"
        path.write_text(
            "name: Bad\n"
            "on: [push]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  build:\n"
            "    permissions:\n"
            "      contents: write\n"
            "    runs-on: ubuntu-latest\n",
            encoding="utf-8",
        )
        problems = check_workflow(path)
        assert any("write access" in problem for problem in problems)

    def test_auto_merge_contents_write_exception_is_narrowly_scoped(
        self, tmp_path: Path
    ) -> None:
        wf_dir = tmp_path / ".github" / "workflows"
        wf_dir.mkdir(parents=True)
        body = (
            "name: Auto-merge\n"
            "on: [pull_request_target]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  {job}:\n"
            "    permissions:\n"
            "      contents: write\n"
            "      pull-requests: write\n"
            "      checks: read\n"
            "    runs-on: ubuntu-latest\n"
            "    steps:\n"
            "      - run: echo ok\n"
        )
        allowed = wf_dir / "auto-merge.yml"
        allowed.write_text(body.format(job="auto-merge"), encoding="utf-8")
        assert check_workflow(allowed) == []

        wrong_job = wf_dir / "auto-merge.yml"
        wrong_job.write_text(body.format(job="other-job"), encoding="utf-8")
        assert any("write access" in p for p in check_workflow(wrong_job))

        wrong_file = wf_dir / "other.yml"
        wrong_file.write_text(body.format(job="auto-merge"), encoding="utf-8")
        assert any("write access" in p for p in check_workflow(wrong_file))

        outside_dir = tmp_path / "auto-merge.yml"
        outside_dir.write_text(body.format(job="auto-merge"), encoding="utf-8")
        assert any("write access" in p for p in check_workflow(outside_dir))

    def test_unpinned_action_is_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "unpinned.yml"
        path.write_text(
            "name: Unpinned\n"
            "on: [push]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  build:\n"
            "    runs-on: ubuntu-latest\n"
            "    steps:\n"
            "      - uses: actions/checkout@v4\n",
            encoding="utf-8",
        )
        problems = check_action_pins(path)
        assert any("commit SHA" in problem for problem in problems)

    def test_unpinned_multi_segment_reusable_workflow_is_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "reusable.yml"
        path.write_text(
            "name: Reusable\n"
            "on: [push]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  lint:\n"
            "    uses: thirdparty/repo/.github/workflows/ci.yml@v1\n",
            encoding="utf-8",
        )
        problems = check_action_pins(path)
        assert any("commit SHA" in problem for problem in problems)

    def test_same_org_reusable_workflow_on_main_is_rejected(self, tmp_path: Path) -> None:
        """Same-organisation reusable workflows get no ``@main`` exemption."""
        path = tmp_path / "org.yml"
        path.write_text(
            "name: Org\n"
            "on: [push]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  secrets:\n"
            "    uses: NaaBTech/.github/.github/workflows/reusable-gitleaks.yml@main\n",
            encoding="utf-8",
        )
        problems = check_action_pins(path)
        assert any("commit SHA" in problem for problem in problems)

    def test_same_org_reusable_workflow_pinned_to_sha_is_allowed(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "org.yml"
        path.write_text(
            "name: Org\n"
            "on: [push]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  secrets:\n"
            "    uses: NaaBTech/.github/.github/workflows/reusable-gitleaks.yml@"
            + "8e17d76864da17c8aab885d95f6cd80323c03a1e\n",
            encoding="utf-8",
        )
        assert check_action_pins(path) == []


class TestNavigationChecks:
    """Tests for the documentation navigation consistency check."""

    def test_repository_navigation_is_consistent(self) -> None:
        problems = navigation_problems(REPO_ROOT)
        assert problems == [], "\n".join(problems)

    def test_every_domain_index_is_reachable(self) -> None:
        """Each domain index must appear in the declared MkDocs navigation."""
        from naabcheck.model import SECURITY_DOMAINS

        config = load_workflow(REPO_ROOT / "mkdocs.yml")
        declared: set[str] = set()

        def walk(node) -> None:
            if isinstance(node, str):
                declared.add(node.split("#", 1)[0])
            elif isinstance(node, list):
                for item in node:
                    walk(item)
            elif isinstance(node, dict):
                for value in node.values():
                    walk(value)

        walk(config.get("nav") or [])
        for domain in SECURITY_DOMAINS:
            assert f"{domain}/index.md" in declared, (
                f"domain index not in navigation: {domain}/index.md"
            )


@pytest.mark.parametrize(
    ("name", "expected_code"),
    [
        ("valid-checklist.md", None),
        ("duplicate-control.md", "DUPLICATE-CONTROL-ID"),
        ("missing-field.md", "CONTROL-MISSING-FIELD"),
        ("bad-priority.md", "CONTROL-INVALID-PRIORITY"),
    ],
)
def test_fixtures_exercise_the_expected_check(name: str, expected_code: str | None) -> None:
    """Each purpose-built fixture triggers the check it was written for."""
    path = FIXTURES / name
    assert path.is_file()

    document = parse_document(
        path, name, path.read_text(encoding="utf-8")
    )
    assert document.is_checklist, f"{name} should be recognised as a checklist"
    assert document.controls, f"{name} should define at least one control"

    report = Report()
    check_control_ids({name: document}, {}, report)
    check_checklist_structure(REPO_ROOT, {name: document}, report)

    if expected_code is None:
        # The valid fixture, checked against an empty registry, must produce
        # exactly one finding: its control is (deliberately) not registered.
        assert codes(report) == {"CONTROL-NOT-REGISTERED"}, (
            f"unexpected findings for the valid fixture: {sorted(codes(report))}"
        )
    else:
        assert expected_code in codes(report)


def _sample_checklist_doc(summary_row: str) -> str:
    """Return a minimal valid-structure checklist containing one control."""
    return (
        "# Test Checklist\n\n"
        "## Metadata\n\n"
        "- **Checklist ID:** NET-SAMPLE\n"
        "- **Domain:** Domain 02 — Network Security\n"
        "- **Category:** Sample\n"
        "- **Version:** 0.1.0\n"
        "- **Last Updated:** 2026-12-06\n"
        "- **Status:** Draft\n"
        "- **Review State:** Authoring In Progress\n"
        "- **Owner:** Maintainer\n"
        "- **Target Audience:** Engineers\n"
        "- **Applicable Environments:** Enterprise\n\n"
        "## 1. Overview\n\nOverview.\n\n"
        "## 2. Scope\n\nScope.\n\n"
        "## 3. Applicability\n\nApplicability.\n\n"
        "## 4. Prerequisites\n\nPrerequisites.\n\n"
        "## 5. Security Checklist\n\n"
        "### NET-SAMPLE-001 Enforce TLS\n\n"
        "- **Requirement:** Enforce TLS 1.3.\n"
        "- **Security Objective:** Protect traffic.\n"
        "- **Risk:** Interception.\n"
        "- **Applicability:** Production.\n"
        "- **Priority:** Required\n"
        "- **Verification Type:** Manual\n"
        "- **Verification Procedure:**\n"
        "  1. Inspect configuration.\n"
        "- **Expected Result:** TLS 1.3 enabled.\n"
        "- **Evidence:** Config output.\n"
        "- **Remediation:** Enable TLS 1.3.\n"
        "- **References:** [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)\n\n"
        "## 6. Assessment Summary\n\n"
        "| Control ID | Control Title | Priority | Status |\n"
        "| --- | --- | --- | --- |\n"
        f"{summary_row}\n\n"
        "## 7. References\n\n- <https://www.rfc-editor.org/rfc/rfc8446>\n\n"
        "## 8. Revision History\n\n| Version | Date | Author | Summary |\n"
        "| --- | --- | --- | --- |\n"
        "| 0.1.0 | 2026-12-06 | Author | Draft |\n"
    )


def test_assessment_summary_detects_title_and_priority_mismatch(tmp_path: Path) -> None:
    """Assessment summary rows must match the control heading title and priority."""
    matching = parse(
        tmp_path,
        "docs/02-network-security/sample.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"),
    )
    ok_report = Report()
    check_checklist_structure(tmp_path, {matching.rel_path: matching}, ok_report)
    assert "CHECKLIST-SUMMARY-TITLE-MISMATCH" not in codes(ok_report)
    assert "CHECKLIST-SUMMARY-PRIORITY-MISMATCH" not in codes(ok_report)

    mismatched = parse(
        tmp_path,
        "docs/02-network-security/sample-bad.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Wrong Title | Advanced | `NOT-TESTED` |"),
    )
    bad_report = Report()
    check_checklist_structure(tmp_path, {mismatched.rel_path: mismatched}, bad_report)
    assert "CHECKLIST-SUMMARY-TITLE-MISMATCH" in codes(bad_report)
    assert "CHECKLIST-SUMMARY-PRIORITY-MISMATCH" in codes(bad_report)


def test_assessment_summary_detects_unbackticked_invalid_status(tmp_path: Path) -> None:
    """Unbackticked invalid statuses in assessment summary rows are rejected."""
    doc = parse(
        tmp_path,
        "docs/02-network-security/sample-status.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | PENDING |"),
    )
    report = Report()
    check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
    assert "INVALID-STATUS-VALUE" in codes(report)


def test_markdown_hygiene_flags_malformed_autolink_only(tmp_path: Path) -> None:
    """Trailing punctuation inside an autolink is an error; outside or in code is valid."""
    bad = parse(
        tmp_path,
        "docs/bad.md",
        "# Bad\n\nSee <https://example.org/spec;> and `<https://example.org/code;>`.\n",
    )
    bad_report = Report()
    check_markdown_hygiene(tmp_path, {bad.rel_path: bad}, bad_report)
    assert "MALFORMED-AUTOLINK" in codes(bad_report)
    assert len([f for f in bad_report.findings if f.code == "MALFORMED-AUTOLINK"]) == 1

    good = parse(
        tmp_path,
        "docs/good.md",
        "# Good\n\nSee <https://example.org/spec>;\n",
    )
    good_report = Report()
    check_markdown_hygiene(tmp_path, {good.rel_path: good}, good_report)
    assert "MALFORMED-AUTOLINK" not in codes(good_report)


def test_orphaned_documents_counts_reference_links(tmp_path: Path) -> None:
    """A document referenced only via a reference-link definition is not orphaned."""
    index_doc = parse(
        tmp_path,
        "docs/index.md",
        "# Docs\n\nSee [Guide][guide].\n\n[guide]: ./guide.md\n",
    )
    guide_doc = parse(
        tmp_path,
        "docs/guide.md",
        "# Guide\n\nBack to [Docs](index.md).\n",
    )
    docs = {index_doc.rel_path: index_doc, guide_doc.rel_path: guide_doc}
    report = Report()
    check_orphaned_documents(tmp_path, docs, report)
    assert "ORPHAN-DOCUMENT" not in codes(report)


def test_indented_fenced_code_blocks_are_exempt_from_prose_checks(tmp_path: Path) -> None:
    """Indented fenced code blocks inside list items do not trigger prose checks."""
    body = _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |").replace(
        "  1. Inspect configuration.\n",
        (
            "  1. Inspect configuration with an indented block:\n\n"
            "     ```bash\n"
            "     # Heading-like comment must not pollute document headings\n"
            "     aws securityhub get-findings --filters '{\"SeverityLabel\":[{\"Value\":\"CRITICAL\"}]}' "
            "--endpoint-url https://unregistered.example.invalid/v1/extra/long/path/exceeding/one/hundred/forty/chars\n"
            "     ```\n"
        ),
    )
    doc = parse(tmp_path, "docs/02-network-security/sample-indented.md", body)
    assert all(level != 1 or text != "Heading-like comment must not pollute document headings" for level, text, _ in doc.headings)
    assert all("unregistered.example.invalid" not in url for url, _ in doc.bare_urls)

    report = Report()
    check_markdown_hygiene(tmp_path, {doc.rel_path: doc}, report)
    assert "PLACEHOLDER-SLOT" not in codes(report)
    assert "MD-LONG-LINE" not in codes(report)


def test_control_title_similarity_checks(tmp_path: Path) -> None:
    """Duplicate and near-duplicate titles within a domain code are flagged; cross-domain is allowed."""
    doc_a = parse(
        tmp_path,
        "docs/04-web-application-security/a.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |").replace(
            "NET-SAMPLE-001 Enforce TLS",
            "WEB-AAA-001 Enforce Session Idle Timeout Controls",
        ),
    )
    doc_dup = parse(
        tmp_path,
        "docs/04-web-application-security/b.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |").replace(
            "NET-SAMPLE-001 Enforce TLS",
            "WEB-BBB-001 Enforce Session Idle Timeout Controls",
        ),
    )
    doc_sim = parse(
        tmp_path,
        "docs/04-web-application-security/c.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |").replace(
            "NET-SAMPLE-001 Enforce TLS",
            "WEB-CCC-001 Enforce Session Idle Timeout Expiration Controls",
        ),
    )
    doc_other_domain = parse(
        tmp_path,
        "docs/05-api-web-services-security/d.md",
        _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |").replace(
            "NET-SAMPLE-001 Enforce TLS",
            "API-DDD-001 Enforce Session Idle Timeout Controls",
        ),
    )
    docs = {d.rel_path: d for d in (doc_a, doc_dup, doc_sim, doc_other_domain)}
    report = Report()
    check_control_ids(docs, {}, report)
    dup_files = {f.file for f in report.findings if f.code == "CONTROL-DUPLICATE-TITLE"}
    sim_files = {f.file for f in report.findings if f.code == "CONTROL-SIMILAR-TITLE"}
    assert "docs/04-web-application-security/b.md" in dup_files
    assert "docs/04-web-application-security/c.md" in sim_files
    assert "docs/05-api-web-services-security/d.md" not in dup_files | sim_files


# --------------------------------------------------------------------------- #
# Hardening regression tests
#
# Each test below pins a defect found by audit: content that the validator
# previously dropped, misread, or let pass. They are written so that
# reverting the corresponding fix makes them fail.
# --------------------------------------------------------------------------- #


class TestParserHardening:
    """Parser edge cases: BOM, frontmatter, fences, link forms."""

    def test_bom_does_not_hide_the_first_heading(self, tmp_path: Path) -> None:
        docs = tmp_path / "docs"
        docs.mkdir()
        (docs / "bom.md").write_bytes("# Title\n\n## Metadata\n".encode("utf-8-sig"))
        documents = load_documents(tmp_path)
        headings = [text for _, text, _ in documents["docs/bom.md"].headings]
        assert "Title" in headings
        assert "Metadata" in headings

    def test_frontmatter_does_not_create_a_phantom_heading(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "---\ntitle: Hello\nauthor: Someone\n---\n# Real Title\n\nBody.\n",
        )
        headings = [text for _, text, _ in doc.headings]
        assert headings == ["Real Title"]

    def test_unterminated_fence_is_recorded(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# Title\n\n```python\nnever closed\n")
        assert doc.unterminated_fence is True

    def test_closed_fence_is_not_recorded(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# Title\n\n```python\ncode\n```\n")
        assert doc.unterminated_fence is False

    def test_angle_bracket_link_target_with_space(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See [x](<./spaced file.md>).\n")
        assert [target for target, _ in doc.links] == ["./spaced file.md"]

    def test_single_quoted_and_parenthesised_link_titles(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "[a](./x.md 'A title') and [b](./y.md (A title))\n",
        )
        assert [target for target, _ in doc.links] == ["./x.md", "./y.md"]

    def test_balanced_parentheses_in_link_target(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "[b](https://example.org/a_(b))\n")
        assert [target for target, _ in doc.links] == ["https://example.org/a_(b)"]

    def test_parenthesised_bare_url_is_collected(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See (https://example.org/page) for details.\n")
        assert any(url == "https://example.org/page" for url, _ in doc.bare_urls)

    def test_html_anchor_link_is_collected(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", 'Text <a href="./other.md">link</a> here.\n')
        assert ("./other.md", 1) in doc.links

    def test_reference_definition_with_title_and_angle_target(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            'See [the guide][g].\n\n[g]: <./a b.md> "Guide title"\n',
        )
        assert doc.reference_links.get("g") == "./a b.md"
        assert ("g", 1) in doc.reference_usages

    def test_first_reference_definition_wins(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "[g]: ./first.md\n[g]: ./second.md\n",
        )
        assert doc.reference_links["g"] == "./first.md"


def _record(control_id: str, **overrides) -> ControlRecord:
    """Build a real ControlRecord with sane defaults for registry checks."""
    values = {
        "control_id": control_id,
        "title": "Session Cookies Are Secure",
        "checklist_id": "WEB-SESS",
        "domain_code": "WEB",
        "status": "Draft",
        "first_published": "2026-11-12",
        "last_reviewed": "2026-11-12",
        "successor_id": "",
    }
    values.update(overrides)
    return ControlRecord(**values)


def _control_doc(tmp_path: Path, rel: str = "docs/a.md"):
    return parse(
        tmp_path,
        rel,
        "## Metadata\n\n"
        "- **Checklist ID:** WEB-SESS\n"
        "- **Review State:** Authoring Complete\n\n"
        "### WEB-SESS-001 Session Cookies Are Secure\n",
    )


class TestHardenedChecks:
    """Structural checks that previously passed invalid documents."""

    def test_malformed_control_heading_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc(
                "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
            ).replace("### NET-SAMPLE-001 Enforce TLS", "### NET-SAMPLE-01 Enforce TLS"),
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-ID-FORMAT" in codes(report)

    def test_level_two_control_heading_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc(
                "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
            ).replace("### NET-SAMPLE-001 Enforce TLS", "## NET-SAMPLE-001 Enforce TLS"),
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-ID-FORMAT" in codes(report)

    def test_control_from_another_checklist_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc(
                "| WEB-OTHER-001 | Enforce TLS | Required | `NOT-TESTED` |"
            ).replace("NET-SAMPLE-001 Enforce TLS", "WEB-OTHER-001 Enforce TLS"),
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-CHECKLIST-MISMATCH" in codes(report)

    def test_sections_out_of_order_are_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n## Metadata\n\n- **Checklist ID:** NET-SAMPLE\n\n"
            "## 2. Scope\n\nScope.\n\n## 1. Purpose\n\nPurpose.\n",
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-SECTION-ORDER" in codes(report)

    def test_duplicate_section_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n## Metadata\n\n- **Checklist ID:** NET-SAMPLE\n\n"
            "## 2. Scope\n\nScope.\n\n## 2. Scope\n\nAgain.\n",
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-DUPLICATE-SECTION" in codes(report)

    def test_summary_counts_must_match_the_table(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace(
            "## 7. References",
            "| Total controls | 1 |\n"
            "| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n"
            "| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n"
            "| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n\n"
            "## 7. References",
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "ASSESSMENT-COUNT-MISMATCH" in codes(report)

    def test_summary_counts_missing_metric_lines_are_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc(
                "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
            ),
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "ASSESSMENT-COUNT-MISSING" in codes(report)

    def test_correct_summary_counts_pass(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace(
            "## 7. References",
            "| Total controls | 1 |\n"
            "| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |\n"
            "| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n"
            "| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |\n\n"
            "## 7. References",
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "ASSESSMENT-COUNT-MISMATCH" not in codes(report)
        assert "ASSESSMENT-COUNT-MISSING" not in codes(report)

    def test_empty_summary_status_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "docs/02-network-security/sample.md",
            _sample_checklist_doc("| NET-SAMPLE-001 | Enforce TLS | Required | |"),
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-SUMMARY-STATUS-EMPTY" in codes(report)

    def test_retired_control_still_defined_is_flagged(self, tmp_path: Path) -> None:
        doc = _control_doc(tmp_path)
        report = Report()
        check_control_ids(
            {doc.rel_path: doc},
            {"WEB-SESS-001": _record("WEB-SESS-001", status="Retired")},
            report,
        )
        assert "RETIRED-CONTROL-DEFINED" in codes(report)
        assert "REGISTRY-STATUS-MISMATCH" not in codes(report)

    def test_registry_title_drift_is_flagged(self, tmp_path: Path) -> None:
        doc = _control_doc(tmp_path)
        report = Report()
        check_control_ids(
            {doc.rel_path: doc},
            {"WEB-SESS-001": _record("WEB-SESS-001", title="A Different Title")},
            report,
        )
        assert "REGISTRY-TITLE-MISMATCH" in codes(report)

    def test_registry_successor_must_exist(self, tmp_path: Path) -> None:
        doc = _control_doc(tmp_path)
        for successor in ("WEB-NOPE-001", "WEB-SESS-001"):
            report = Report()
            check_control_ids(
                {doc.rel_path: doc},
                {"WEB-SESS-001": _record("WEB-SESS-001", successor_id=successor)},
                report,
            )
            assert "REGISTRY-INVALID-SUCCESSOR" in codes(report), successor

    def test_leading_slash_traversal_link_is_broken(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "[x](/../outside.md)\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)

    def test_undefined_reference_usage_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See [the guide][missing] for details.\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "UNDEFINED-REFERENCE" in codes(report)

    def test_empty_document_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "  \n\n")
        report = Report()
        check_empty_documents({"a.md": doc}, report)
        assert "EMPTY-DOCUMENT" in codes(report)

    def test_bare_asvs_citations_are_verified(self, tmp_path: Path) -> None:
        requirements = load_asvs_requirements(REPO_ROOT)
        good = parse(tmp_path, "a.md", "Per ASVS V6.2.1 this applies.\n")
        good_report = Report()
        check_asvs_citations({"a.md": good}, requirements, good_report)
        assert "ASVS-UNKNOWN-REQUIREMENT" not in codes(good_report)

        bad = parse(tmp_path, "b.md", "Per ASVS V6.2.99 this applies.\n")
        bad_report = Report()
        check_asvs_citations({"b.md": bad}, requirements, bad_report)
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(bad_report)

    def test_wrapped_asvs_citation_is_verified(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "Reference: OWASP ASVS v5.0.0,\nV6.2.99 — https://asvs.owasp.org/\n",
        )
        report = Report()
        check_asvs_citations({"a.md": doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)
        finding = [f for f in report.findings if f.code == "ASVS-UNKNOWN-REQUIREMENT"][0]
        assert finding.line == 1

    def test_version_token_alone_is_not_a_citation(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "The vendored list is ASVS v5.0.0 and requirement lists follow it.\n",
        )
        report = Report()
        check_asvs_citations({"a.md": doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-REQUIREMENT" not in codes(report)

    def test_source_registry_rejects_bad_url_and_dates(self) -> None:
        bad = SourceRecord(
            source_id="SRC-BAD",
            name="Bad Source",
            current_version="",
            publication_date="not-a-date",
            verification_date="2026-13-40",
            status="stable",
            canonical_url="not a url at all",
            license="PROPRIETARY",
            notes="",
        )
        report = Report()
        check_source_registry({}, [bad], report)
        assert "SOURCE-REGISTRY-INVALID-URL" in codes(report)
        assert "SOURCE-REGISTRY-INVALID-DATE" in codes(report)

    def test_source_registry_rejects_duplicate_name_and_url(self) -> None:
        def source(source_id: str) -> SourceRecord:
            return SourceRecord(
                source_id=source_id,
                name="Same Name",
                current_version="",
                publication_date="2026-01",
                verification_date="2026-11-12",
                status="stable",
                canonical_url="https://example.org/spec",
                license="X",
                notes="",
            )

        report = Report()
        check_source_registry({}, [source("SRC-ONE"), source("SRC-TWO")], report)
        assert "SOURCE-REGISTRY-DUPLICATE-NAME" in codes(report)
        assert "SOURCE-REGISTRY-DUPLICATE-URL" in codes(report)

    def test_mapping_empty_directory_is_flagged(self, tmp_path: Path) -> None:
        (tmp_path / "docs" / "mappings").mkdir(parents=True)
        report = Report()
        check_mappings(tmp_path, {}, {}, {}, report)
        assert "MAPPING-EMPTY-DIRECTORY" in codes(report)

    def test_mapping_asvs_version_is_checked(self, tmp_path: Path) -> None:
        mappings = tmp_path / "mappings"
        mappings.mkdir()
        (mappings / "x.csv").write_text(
            "internal_control_id,external_standard,external_control_id,"
            "external_version,relationship,notes\n"
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.1,999.0,Direct,\n",
            encoding="utf-8",
        )
        report = Report()
        check_mappings(
            tmp_path,
            {},
            {"WEB-SESS-001": _record("WEB-SESS-001")},
            load_asvs_requirements(REPO_ROOT),
            report,
            load_source_registry(REPO_ROOT),
        )
        assert "MAPPING-ASVS-VERSION" in codes(report)

    def test_changelog_version_heading_is_not_a_placeholder(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "CHANGELOG.md",
            "# Changelog\n\n## [Unreleased]\n\n## [0.10.0-draft] — 2026-12-07\n\nNotes.\n",
        )
        report = Report()
        check_markdown_hygiene(tmp_path, {doc.rel_path: doc}, report)
        assert "PLACEHOLDER-SLOT" not in codes(report)

    def test_placeholder_tokens_inside_code_are_ignored(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\nUse `[Checklist Title]` syntax and the word TODOS in prose.\n",
        )
        report = Report()
        check_markdown_hygiene(tmp_path, {doc.rel_path: doc}, report)
        assert "PLACEHOLDER-SLOT" not in codes(report)
        assert "PLACEHOLDER-TEXT" not in codes(report)

    def test_tabs_inside_fenced_code_are_ignored(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\n```\n\tindented sample\n```\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {doc.rel_path: doc}, report)
        assert "MD-TAB" not in codes(report)

    def test_unterminated_fence_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "# T\n\n```python\nnever closed\n")
        report = Report()
        check_markdown_hygiene(tmp_path, {doc.rel_path: doc}, report)
        assert "UNTERMINATED-CODE-FENCE" in codes(report)


class TestWorkflowHardening:
    """Workflow pinning on parsed YAML: extensions, quoting, docker."""

    def _workflow(self, tmp_path: Path, name: str, body: str) -> Path:
        run_dir = tmp_path / ".github" / "workflows"
        run_dir.mkdir(parents=True, exist_ok=True)
        path = run_dir / name
        path.write_text(body, encoding="utf-8")
        return path

    _HEADER = (
        "name: T\non: [push]\npermissions:\n  contents: read\n"
        "jobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n"
    )

    def test_yaml_extension_is_checked(self, tmp_path: Path) -> None:
        self._workflow(
            tmp_path, "bad.yaml", self._HEADER + "      - uses: actions/checkout@v4\n"
        )
        problems = check_workflows(tmp_path)
        assert any("commit SHA" in problem for problem in problems)

    def test_quoted_uses_is_checked(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "q.yml",
            self._HEADER + '      - uses: "actions/checkout@v4"\n',
        )
        assert any("commit SHA" in problem for problem in check_action_pins(path))

    def test_docker_action_is_rejected(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "d.yml",
            self._HEADER + "      - uses: docker://alpine:3.8\n",
        )
        assert any("Docker" in problem for problem in check_action_pins(path))

    def test_commented_uses_is_ignored(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "c.yml",
            self._HEADER + "      # - uses: actions/checkout@v4\n",
        )
        assert check_action_pins(path) == []

    def test_empty_workflow_directory_is_flagged(self, tmp_path: Path) -> None:
        (tmp_path / ".github" / "workflows").mkdir(parents=True)
        problems = check_workflows(tmp_path)
        assert any("no workflow files" in problem for problem in problems)

    _REUSABLE_HEADER = (
        "name: T\non: [push]\npermissions:\n  contents: read\njobs:\n"
        "  caller:\n    uses: NaaBTech/.github/.github/workflows/reusable-x.yml@"
        + "a" * 40
        + "\n    permissions:\n      contents: read\n"
    )

    def test_reusable_caller_timeout_key_is_rejected(self, tmp_path: Path) -> None:
        # GitHub does not support timeout-minutes (or runs-on, steps, ...)
        # on reusable-workflow caller jobs and rejects the whole file.
        path = self._workflow(
            tmp_path, "r.yml", self._REUSABLE_HEADER + "    timeout-minutes: 15\n"
        )
        problems = check_workflow(path)
        assert any("timeout-minutes" in p and "caller" in p for p in problems)

    def test_reusable_caller_supported_keys_pass(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "r.yml",
            self._REUSABLE_HEADER + "    with:\n      exit-code: '1'\n",
        )
        assert check_workflow(path) == []

    def test_duplicate_yaml_key_is_rejected(self, tmp_path: Path) -> None:
        # PyYAML would silently keep the last `permissions:` value; the
        # loader must surface the duplicate instead of hiding it.
        path = self._workflow(
            tmp_path,
            "dup.yml",
            "name: T\non: [push]\npermissions:\n  contents: read\n"
            "permissions:\n  contents: write\njobs:\n  b:\n"
            "    runs-on: ubuntu-latest\n    steps: []\n",
        )
        problems = check_workflow(path)
        assert any("duplicate key" in p for p in problems)

    def test_composite_action_step_is_pinned(self, tmp_path: Path) -> None:
        from naabcheck.workflows import check_composite_action_pins

        action_dir = tmp_path / ".github" / "actions" / "setup"
        action_dir.mkdir(parents=True)
        path = action_dir / "action.yml"
        path.write_text(
            "name: Setup\nruns:\n  using: composite\n  steps:\n"
            "    - uses: actions/checkout@v4\n",
            encoding="utf-8",
        )
        problems = check_composite_action_pins(path)
        assert any("commit SHA" in p for p in problems)
        assert any("commit SHA" in p for p in check_workflows(tmp_path))

    def test_uppercase_sha_pin_is_accepted(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "u.yml",
            self._HEADER + "      - uses: actions/checkout@" + "A" * 40 + "\n",
        )
        assert check_action_pins(path) == []

    def test_steps_must_be_a_list(self, tmp_path: Path) -> None:
        path = self._workflow(
            tmp_path,
            "s.yml",
            "name: T\non: [push]\npermissions:\n  contents: read\njobs:\n"
            "  build:\n    runs-on: ubuntu-latest\n    steps: \"oops\"\n",
        )
        problems = check_workflow(path)
        assert any("steps must be a list" in p for p in problems)


class TestNavigationHardening:
    """Navigation checks: list-form not_in_nav, duplicates, titles, order."""

    def _repo(self, tmp_path: Path, mkdocs_nav: str, extra_config: str = "") -> Path:
        domain = tmp_path / "docs" / "02-network-security"
        domain.mkdir(parents=True)
        overview = tmp_path / "docs" / "00-overview"
        overview.mkdir(parents=True)
        (overview / "index.md").write_text("# Overview\n", encoding="utf-8")
        (tmp_path / "docs" / "index.md").write_text("# Home\n", encoding="utf-8")
        (domain / "index.md").write_text("# Domain\n", encoding="utf-8")
        (domain / "a.md").write_text("# Alpha\n", encoding="utf-8")
        (domain / "b.md").write_text("# Beta\n", encoding="utf-8")
        (tmp_path / "mkdocs.yml").write_text(
            "site_name: Test\nnav:\n" + mkdocs_nav + extra_config, encoding="utf-8"
        )
        return tmp_path

    def test_not_in_nav_list_form_excludes_document(self, tmp_path: Path) -> None:
        self._repo(
            tmp_path,
            "  - Home: index.md\n"
            "  - Overview: 00-overview/index.md\n"
            "  - Domain:\n"
            "      - Overview: 02-network-security/index.md\n"
            "      - Alpha: 02-network-security/a.md\n",
            "not_in_nav:\n  - 02-network-security/b.md\n",
        )
        assert navigation_problems(tmp_path) == []

    def test_duplicate_nav_entry_is_flagged(self, tmp_path: Path) -> None:
        self._repo(
            tmp_path,
            "  - Home: index.md\n"
            "  - Overview: 00-overview/index.md\n"
            "  - Domain:\n"
            "      - Overview: 02-network-security/index.md\n"
            "      - Alpha: 02-network-security/a.md\n"
            "      - Alpha Again: 02-network-security/a.md\n"
            "      - Beta: 02-network-security/b.md\n",
        )
        problems = navigation_problems(tmp_path)
        assert any("duplicate" in problem for problem in problems)

    def test_stale_nav_title_is_flagged(self, tmp_path: Path) -> None:
        self._repo(
            tmp_path,
            "  - Home: index.md\n"
            "  - Overview: 00-overview/index.md\n"
            "  - Domain:\n"
            "      - Overview: 02-network-security/index.md\n"
            "      - Wrong Title: 02-network-security/a.md\n"
            "      - Beta: 02-network-security/b.md\n",
        )
        problems = navigation_problems(tmp_path)
        assert any("navigation title" in problem for problem in problems)

    def test_nav_order_is_checked(self, tmp_path: Path) -> None:
        # The generator always emits every domain section, so the declared
        # nav must contain all twenty domain indexes for the order
        # comparison to engage.
        from naabcheck.model import SECURITY_DOMAINS

        lines = ["  - Home: index.md\n", "  - Overview: 00-overview/index.md\n"]
        for domain in SECURITY_DOMAINS:
            lines.append(f"  - {domain}:\n")
            lines.append(f"      - Overview: {domain}/index.md\n")
            if domain == "02-network-security":
                lines.append("      - Beta: 02-network-security/b.md\n")
                lines.append("      - Alpha: 02-network-security/a.md\n")
        self._repo(tmp_path, "".join(lines))
        # The generator emits a domain Overview entry only when the index
        # file exists, so create every domain index the declared nav lists.
        for domain in SECURITY_DOMAINS:
            domain_dir = tmp_path / "docs" / domain
            domain_dir.mkdir(parents=True, exist_ok=True)
            (domain_dir / "index.md").write_text("# Domain\n", encoding="utf-8")
        problems = navigation_problems(tmp_path)
        assert any("navigation order" in problem for problem in problems)


class TestNavigationRobustness:
    """Nav generation/checking must fail cleanly, never crash or invent files."""

    def test_invalid_mkdocs_yaml_is_a_problem_not_a_crash(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "docs").mkdir(parents=True)
        (tmp_path / "mkdocs.yml").write_text("nav: [unclosed\n", encoding="utf-8")
        problems = navigation_problems(tmp_path)
        assert any("cannot be parsed" in problem for problem in problems)

    def test_dead_exclusion_pattern_is_flagged(self, tmp_path: Path) -> None:
        # An exclude/not_in_nav pattern matching no file (deleted or never
        # committed document) must fail loudly instead of silently lapsing.
        (tmp_path / "docs").mkdir(parents=True)
        (tmp_path / "docs" / "index.md").write_text("# Home\n", encoding="utf-8")
        (tmp_path / "mkdocs.yml").write_text(
            "site_name: T\nnav:\n  - Home: index.md\n"
            "not_in_nav: |\n  00-overview/decisions/adr-999-missing.md\n",
            encoding="utf-8",
        )
        problems = navigation_problems(tmp_path)
        assert any("matches no document" in p for p in problems)

    def test_generated_nav_omits_missing_index_files(
        self, tmp_path: Path
    ) -> None:
        from naabcheck.nav import build_nav_yaml

        (tmp_path / "docs").mkdir(parents=True)
        generated = build_nav_yaml(tmp_path)
        assert "00-overview/index.md" not in generated
        assert "- Home: index.md" not in generated


class TestRegistryBuilderHardening:
    """build-registry.py must fail (not pass or crash) on corrupt input."""

    def _module(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "build_registry_hardening", REPO_ROOT / "scripts" / "build-registry.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _skeleton(self, tmp_path: Path, registry_body: str | None) -> Path:
        (tmp_path / "docs" / "references").mkdir(parents=True)
        if registry_body is not None:
            (tmp_path / "docs" / "references" / "control-registry.csv").write_text(
                registry_body, encoding="utf-8"
            )
        return tmp_path

    _HEADER = (
        "control_id,title,checklist_id,domain_code,status,"
        "first_published,last_reviewed,successor_id\n"
    )

    _CONTROL = (
        "### NET-TEST-001 The First Test Control\n\n"
        "- **Requirement:** A requirement.\n"
    )

    def _document(self, tmp_path: Path, body: str) -> None:
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Status:** Draft\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + body,
            encoding="utf-8",
        )

    def test_duplicate_definition_fails_check(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        self._document(tmp_path, self._CONTROL + "\n" + self._CONTROL)
        assert module.check(tmp_path) == 1

    def test_missing_registry_fails_cleanly(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(tmp_path, None)
        self._document(tmp_path, self._CONTROL)
        assert module.check(tmp_path) == 1
        assert module.update(tmp_path) == 1

    def _registry_rows(self, tmp_path: Path) -> list[list[str]]:
        import csv

        with (tmp_path / "docs" / "references" / "control-registry.csv").open(
            "r", encoding="utf-8-sig", newline=""
        ) as handle:
            return list(csv.reader(handle))

    def test_update_preserves_first_published_and_advances_last_reviewed(
        self, tmp_path: Path
    ) -> None:
        # Dates are history: --update must never rewrite an existing
        # row's first_published from the document's Created date, and
        # last_reviewed may only move forward to the document's
        # Last Reviewed date.
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-01-01,2026-01-01,\n",
        )
        self._document(tmp_path, self._CONTROL)
        assert module.update(tmp_path) == 0
        rows = self._registry_rows(tmp_path)
        assert rows[1][5] == "2026-01-01"
        assert rows[1][6] == "2026-11-12"
        # Idempotent: a second update changes nothing and still succeeds.
        assert module.update(tmp_path) == 0
        assert self._registry_rows(tmp_path) == rows

    def test_update_never_moves_last_reviewed_backwards(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-01-01,2026-12-01,\n",
        )
        self._document(tmp_path, self._CONTROL)  # Last Reviewed 2026-11-12
        assert module.update(tmp_path) == 0
        assert self._registry_rows(tmp_path)[1][6] == "2026-12-01"

    def test_update_promotion_uses_document_created_date(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Reserved,"
            "2026-01-01,2026-01-01,\n",
        )
        self._document(tmp_path, self._CONTROL)
        assert module.update(tmp_path) == 0
        rows = self._registry_rows(tmp_path)
        assert rows[1][4] == "Draft"
        assert rows[1][5] == "2026-11-12"

    def test_update_aborts_on_retired_defined_without_writing(
        self, tmp_path: Path
    ) -> None:
        # A retired-but-defined control must abort the whole update
        # before any write, even when another new control would append.
        module = self._module()
        body = (
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Retired,"
            "2026-01-01,2026-01-01,\n"
        )
        self._skeleton(tmp_path, body)
        self._document(
            tmp_path, self._CONTROL + "\n### NET-TEST-002 The Second Control\n"
        )
        assert module.update(tmp_path) == 1
        assert self._registry_rows(tmp_path)[1:] == [
            [
                "NET-TEST-001",
                "The First Test Control",
                "NET-TEST",
                "NET",
                "Retired",
                "2026-01-01",
                "2026-01-01",
                "",
            ]
        ]

    def test_update_aborts_without_checklist_id(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + self._CONTROL,
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1
        assert module.check(tmp_path) == 1
        assert self._registry_rows(tmp_path) == [self._HEADER.strip().split(",")]

    def test_update_aborts_on_unrecognised_review_state(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Review State:** published\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + self._CONTROL,
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1
        assert self._registry_rows(tmp_path) == [self._HEADER.strip().split(",")]

    def test_update_aborts_on_malformed_document_date(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** soon\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + self._CONTROL,
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1

    def test_check_detects_domain_code_drift(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,XXX,Draft,"
            "2026-11-12,2026-11-12,\n",
        )
        self._document(tmp_path, self._CONTROL)
        assert module.check(tmp_path) == 1

    def test_check_detects_backwards_dates(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-12-01,2026-01-01,\n",
        )
        self._document(tmp_path, self._CONTROL)
        assert module.check(tmp_path) == 1

    def test_update_aborts_on_malformed_checklist_id(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** not an id\n"
            "- **Status:** Draft\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + self._CONTROL,
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1
        assert self._registry_rows(tmp_path) == [self._HEADER.strip().split(",")]

    def test_update_aborts_on_status_review_state_mismatch(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        self._skeleton(tmp_path, self._HEADER)
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Status:** Published\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n" + self._CONTROL,
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1
        assert self._registry_rows(tmp_path) == [self._HEADER.strip().split(",")]

    def test_update_aborts_on_invalid_registry_status(
        self, tmp_path: Path
    ) -> None:
        module = self._module()
        body = (
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Banana,"
            "2026-01-01,2026-01-01,\n"
        )
        self._skeleton(tmp_path, body)
        self._document(tmp_path, self._CONTROL)
        assert module.update(tmp_path) == 1
        rows = self._registry_rows(tmp_path)
        assert rows[1][4] == "Banana"  # unchanged: nothing was written

    def test_check_detects_missing_successor(self, tmp_path: Path) -> None:
        module = self._module()
        self._skeleton(
            tmp_path,
            self._HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Retired,"
            "2026-01-01,2026-01-01,NET-TEST-999\n",
        )
        # Retired rows are not defined in any document here; the successor
        # check must still fire.
        (tmp_path / "docs" / "sample.md").write_text("# Sample\n", encoding="utf-8")
        assert module.check(tmp_path) == 1


class TestSourceMarkdownGeneration:
    """Generation must render every source, even duplicate-named ones."""

    def _source(self, source_id: str, url: str) -> SourceRecord:
        return SourceRecord(
            source_id=source_id,
            name="OWASP Top 10",
            current_version="2025",
            publication_date="2025-01-01",
            verification_date="2026-01-01",
            status="stable",
            canonical_url=url,
            license="CC-BY-4.0",
            notes="",
        )

    def test_duplicate_named_sources_are_all_rendered(self) -> None:
        from naabcheck.sources import build_source_markdown

        markdown = build_source_markdown(
            [
                self._source("SRC-ONE", "https://owasp.org/one"),
                self._source("SRC-TWO", "https://owasp.org/two"),
            ]
        )
        assert "https://owasp.org/one" in markdown
        assert "https://owasp.org/two" in markdown
        assert "2 sources registered" in markdown


class TestInlineCodeAndLinkHardening:
    """Inline code is demonstration text, not links/citations/references."""

    def test_link_inside_inline_code_is_ignored(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "Syntax: `[x](missing.md)` in prose.\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" not in codes(report)

    def test_bare_url_inside_inline_code_is_ignored(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "Syntax: `https://example.invalid/x`.\n")
        assert doc.bare_urls == []

    def test_empty_link_destination_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See [text]() here.\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "EMPTY-LINK" in codes(report)

    def test_fake_asvs_citation_in_inline_code_is_flagged(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "Example: `ASVS v5.0.0-V9.9.9` only.\n")
        report = Report()
        check_asvs_citations(
            {doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)  # backticked citations are verified too

    def test_space_separated_wrong_asvs_version_is_caught(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "Bad: ASVS v4.0.0 V6.2.1 cited.\n")
        report = Report()
        check_asvs_citations({doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report)
        assert "ASVS-UNKNOWN-VERSION" in codes(report)

    def test_fake_control_reference_in_inline_code_is_flagged(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "Example: `WEB-FAKE-001` only.\n")
        report = Report()
        check_control_references({doc.rel_path: doc}, {}, report)
        # Backticked citations are the house style; they are verified too.
        assert "UNKNOWN-CONTROL-REFERENCE" in codes(report)

    def test_wrong_case_link_target_is_broken_on_any_platform(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "guide.md").write_text("# Guide\n", encoding="utf-8")
        doc = parse(tmp_path, "a.md", "See [g](./Guide.md).\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)

    def test_percent_encoded_anchor_resolves(self, tmp_path: Path) -> None:
        target = parse(tmp_path, "t.md", "# T\n\n## Hello World\n")
        doc = parse(tmp_path, "a.md", "See [x](./t.md#hello%2Dworld).\n")
        report = Report()
        check_internal_links(tmp_path, {"t.md": target, "a.md": doc}, report)
        assert "BROKEN-ANCHOR" not in codes(report)

    def test_four_digit_heading_outside_checklist_section_is_flagged(
        self, tmp_path: Path
    ) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n## Metadata\n\n- **Checklist ID:** WEB-AUTH\n\n"
            "### WEB-AUTH-0011 Title\n",
        )
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-ID-FORMAT" in codes(report)


class TestRound5Hardening:
    """Adversarial round: bypasses and crashes found by red-teaming."""

    def test_malformed_ipv6_canonical_url_is_a_finding(self) -> None:
        from naabcheck.registry import SourceRecord as SR
        from naabcheck.checks import check_source_registry

        sources = [
            SR(
                source_id="SRC-BAD",
                name="Bad IPv6",
                current_version="1",
                publication_date="2026-01-01",
                verification_date="2026-01-01",
                status="stable",
                canonical_url="https://[::1/path",
                license="MIT",
                notes="",
            )
        ]
        report = Report()
        check_source_registry({}, sources, report)
        assert "SOURCE-REGISTRY-INVALID-URL" in codes(report)

    def test_oversized_csv_field_is_value_error(self, tmp_path: Path) -> None:
        from naabcheck.registry import read_csv_rows

        path = tmp_path / "big.csv"
        path.write_text("a,b\n" + "x" * 200_000 + ",y\n", encoding="utf-8")
        with pytest.raises(ValueError):
            read_csv_rows(path)

    def test_blockquote_pseudo_control_is_flagged(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace(
            "## 6. Assessment Summary",
            "> ### NET-SAMPLE-002 Phantom Control\n\n## 6. Assessment Summary",
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-ID-FORMAT" in codes(report)

    def test_commented_out_checklist_is_not_parsed(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        )
        doc = parse(tmp_path, "a.md", "<!--\n" + body + "-->\n")
        assert not doc.is_checklist
        assert doc.controls == []

    def test_lowercase_fake_asvs_requirement_is_flagged(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "See OWASP ASVS v5.0.0, v99.99.99 here.\n")
        report = Report()
        check_asvs_citations(
            {doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)

    def test_bare_asvs_version_mention_is_not_a_citation(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "a.md", "Tested against ASVS v5.0.0 this year.\n")
        report = Report()
        check_asvs_citations(
            {doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert "ASVS-UNKNOWN-REQUIREMENT" not in codes(report)

    def test_code_spanned_fake_asvs_in_references_is_flagged(
        self, tmp_path: Path
    ) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace(
            "- **References:** [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)",
            "- **References:** `ASVS v5.0.0, V99.99.99` — "
            "[RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)",
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_asvs_citations(
            {doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert "ASVS-UNKNOWN-REQUIREMENT" in codes(report)

    def test_duplicate_summary_row_is_flagged(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |\n"
            "| NET-SAMPLE-001 | Enforce TLS | Required | `PASS` |"
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-SUMMARY-DUPLICATE-ROW" in codes(report)

    def test_html_summary_table_does_not_satisfy_summary(
        self, tmp_path: Path
    ) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |",
            "<table><tr><td>NET-SAMPLE-001</td><td>Enforce TLS</td>"
            "<td>Required</td><td>PASS</td></tr></table>",
        )
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-SUMMARY-MISSING-CONTROL" in codes(report)

    def test_duplicate_checklist_id_is_flagged(self, tmp_path: Path) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        )
        doc_a = parse(tmp_path, "docs/02-network-security/a.md", body)
        doc_b = parse(tmp_path, "docs/02-network-security/b.md", body)
        report = Report()
        check_checklist_structure(
            tmp_path, {doc_a.rel_path: doc_a, doc_b.rel_path: doc_b}, report
        )
        assert "DUPLICATE-CHECKLIST-ID" in codes(report)

    def test_unicode_digit_control_id_is_not_a_control(
        self, tmp_path: Path
    ) -> None:
        body = _sample_checklist_doc(
            "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        ).replace("NET-SAMPLE-001", "NET-SAMPLE-\u0661\u0662\u0663")
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        assert doc.controls == []
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CONTROL-ID-FORMAT" in codes(report)

    def test_successor_cycle_is_flagged(self) -> None:
        def record(cid: str, successor: str) -> ControlRecord:
            return ControlRecord(
                control_id=cid,
                title="T",
                checklist_id="WEB-AUTH",
                domain_code="WEB",
                status="Retired",
                first_published="2026-01-01",
                last_reviewed="2026-01-01",
                successor_id=successor,
            )

        registry = {
            "WEB-AUTH-001": record("WEB-AUTH-001", "WEB-AUTH-002"),
            "WEB-AUTH-002": record("WEB-AUTH-002", "WEB-AUTH-001"),
        }
        report = Report()
        check_control_ids({}, registry, report)
        assert "REGISTRY-SUCCESSOR-CYCLE" in codes(report)

    def test_uppercase_bare_url_is_registration_checked(
        self, tmp_path: Path
    ) -> None:
        doc = parse(tmp_path, "docs/a.md", "See HTTPS://UNREGISTERED.EXAMPLE/x.\n")
        report = Report()
        check_source_registry(
            {doc.rel_path: doc}, load_source_registry(REPO_ROOT), report
        )
        assert "UNREGISTERED-SOURCE-URL" in codes(report)

    def test_multiline_and_unquoted_links_are_checked(
        self, tmp_path: Path
    ) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "See [x](\nmissing.md) and <a href=also-missing.md>y</a>.\n",
        )
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert len([f for f in report.findings if f.code == "BROKEN-LINK"]) == 2

    def test_scheme_like_target_is_not_external(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "See [x](foo:bar.md).\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "BROKEN-LINK" in codes(report)

    def test_normalize_url_equivalences(self) -> None:
        from naabcheck.registry import normalize_url

        assert normalize_url("https://example.org/%61") == normalize_url(
            "https://example.org/a"
        )
        assert normalize_url("https://example.org/a/../a") == normalize_url(
            "https://example.org/a"
        )
        assert normalize_url("https://example.org./a") == normalize_url(
            "https://example.org/a"
        )
        # Reserved encodings stay distinct.
        assert normalize_url("https://example.org/a%2Fb") != normalize_url(
            "https://example.org/a/b"
        )

    def test_builder_aborts_on_whitespace_padded_id(self, tmp_path: Path) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "build_registry_r5", REPO_ROOT / "scripts" / "build-registry.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        (tmp_path / "docs" / "references").mkdir(parents=True)
        body = (
            "control_id,title,checklist_id,domain_code,status,"
            "first_published,last_reviewed,successor_id\n"
            "NET-TEST-001 ,The First Test Control,NET-TEST,NET,Draft,"
            "2026-01-01,2026-01-01,\n"
        )
        (tmp_path / "docs" / "references" / "control-registry.csv").write_text(
            body, encoding="utf-8"
        )
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Status:** Draft\n"
            "- **Review State:** Authoring Complete\n"
            "- **Created:** 2026-11-12\n"
            "- **Last Reviewed:** 2026-11-12\n\n"
            "## 5. Security Checklist\n\n"
            "### NET-TEST-001 The First Test Control\n\n"
            "- **Requirement:** A requirement.\n",
            encoding="utf-8",
        )
        assert module.update(tmp_path) == 1
        after = (
            tmp_path / "docs" / "references" / "control-registry.csv"
        ).read_text(encoding="utf-8")
        assert after == body


class TestCheckLinksHardening:
    """check-links.py argument validation and per-URL failure isolation."""

    def _module(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "check_links_hardening", REPO_ROOT / "scripts" / "check-links.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_malformed_url_is_reported_not_raised(self) -> None:
        module = self._module()
        url, error = module._probe("https://[::1", timeout=1, attempts=1)
        assert url == "https://[::1"
        assert error is not None and "ValueError" in error

    def test_zero_workers_is_rejected(self) -> None:
        module = self._module()
        with pytest.raises(SystemExit) as excinfo:
            module.main(["--workers", "0"])
        assert excinfo.value.code == 2

    def test_zero_timeout_is_rejected(self) -> None:
        module = self._module()
        with pytest.raises(SystemExit) as excinfo:
            module.main(["--timeout", "0"])
        assert excinfo.value.code == 2

    def test_github_token_is_sent_only_to_github_urls(self, monkeypatch) -> None:
        """A supplied token authenticates github.com probes (private repo)."""
        from unittest.mock import patch

        module = self._module()
        # Destination validation resolves DNS; stub it (no real network).
        monkeypatch.setattr(
            module, "_resolve_host", lambda host, port: ["93.184.216.34"]
        )
        captured = {}

        class FakeResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(request, timeout=None):
            captured["headers"] = dict(request.header_items())
            return FakeResponse()

        monkeypatch.setenv("NAAB_GITHUB_TOKEN", "test-token-123")
        with patch.object(module, "urlopen", fake_urlopen):
            _url, error = module._probe(
                "https://github.com/NaaBTech/naab-security-checklist", timeout=1, attempts=1
            )
        assert error is None
        assert captured["headers"].get("Authorization") == "Bearer test-token-123"

        with patch.object(module, "urlopen", fake_urlopen):
            _url, error = module._probe("https://example.org/page", timeout=1, attempts=1)
        assert error is None
        assert "Authorization" not in captured["headers"]

    def test_github_token_matches_uppercase_scheme_and_host(
        self, monkeypatch
    ) -> None:
        from unittest.mock import patch

        module = self._module()
        assert module._is_github_url("HTTPS://GITHUB.COM/NaaBTech/x")
        assert not module._is_github_url("https://github.com.evil.example/x")
        assert not module._is_github_url("http://github.com/NaaBTech/x")

        monkeypatch.setattr(
            module, "_resolve_host", lambda host, port: ["93.184.216.34"]
        )
        captured = {}

        class FakeResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(request, timeout=None):
            captured["headers"] = dict(request.header_items())
            return FakeResponse()

        monkeypatch.setenv("NAAB_GITHUB_TOKEN", "test-token-123")
        with patch.object(module, "urlopen", fake_urlopen):
            _url, error = module._probe("HTTPS://GITHUB.COM/x/y", timeout=1, attempts=1)
        assert error is None
        assert captured["headers"].get("Authorization") == "Bearer test-token-123"

    def test_redirect_strips_authorization_header(self) -> None:
        import io

        from urllib.request import Request

        module = self._module()
        module._resolve_host = lambda host, port: ["93.184.216.34"]
        handler = module._StripAuthorizationOnRedirect()
        request = Request(
            "https://github.com/NaaBTech/naab-security-checklist/releases/download/x",
            headers={"Authorization": "Bearer secret-token", "User-Agent": "t"},
        )
        redirected = handler.redirect_request(
            request,
            io.BytesIO(b""),
            302,
            "Found",
            {},
            "https://objects.example.net/asset.zip",
        )
        assert redirected is not None
        headers = dict(redirected.header_items())
        assert "Authorization" not in headers
        assert redirected.full_url == "https://objects.example.net/asset.zip"


class TestRound3Hardening:
    """Round-3 regressions: cache invalidation, site slugs, gate parity."""

    def test_link_caches_clear_at_run_boundary(self, tmp_path: Path) -> None:
        from naabcheck.checks import _resolve_link, clear_link_caches

        try:
            source = tmp_path / "a.md"
            source.write_text("# A\n", encoding="utf-8")
            assert _resolve_link(tmp_path, source, "./b.md") is None
            (tmp_path / "b.md").write_text("# B\n", encoding="utf-8")
            # Without clearing, the cached directory listing hides b.md.
            assert _resolve_link(tmp_path, source, "./b.md") is None
            clear_link_caches()
            assert _resolve_link(tmp_path, source, "./b.md") is not None
        finally:
            clear_link_caches()

    def test_anchor_site_slug_warning(self, tmp_path: Path) -> None:
        target = parse(
            tmp_path, "docs/t.md", "# T\n\n## Summary & Quick Navigation\n"
        )
        # GitHub slug for the heading (double hyphen); MkDocs collapses it.
        doc = parse(
            tmp_path, "docs/a.md", "See [x](./t.md#summary--quick-navigation).\n"
        )
        report = Report()
        check_internal_links(
            tmp_path, {target.rel_path: target, doc.rel_path: doc}, report
        )
        assert "ANCHOR-SITE-SLUG" in codes(report)
        assert "BROKEN-ANCHOR" not in codes(report)

    def test_anchor_unverified_for_unparsed_target(self, tmp_path: Path) -> None:
        (tmp_path / "vendor.md").write_text("# V\n\n## Section One\n", encoding="utf-8")
        doc = parse(tmp_path, "a.md", "See [x](./vendor.md#section-one).\n")
        report = Report()
        check_internal_links(tmp_path, {"a.md": doc}, report)
        assert "ANCHOR-UNVERIFIED" in codes(report)

    def test_builder_check_rejects_bogus_reserved_row(self, tmp_path: Path) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "build_registry_r3", REPO_ROOT / "scripts" / "build-registry.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        (tmp_path / "docs" / "references").mkdir(parents=True)
        (tmp_path / "docs" / "references" / "control-registry.csv").write_text(
            "control_id,title,checklist_id,domain_code,status,"
            "first_published,last_reviewed,successor_id\n"
            "ZZZ-TEST-001,Bogus,ZZZ-TEST,XX,Reserved,not-a-date,also-bad,\n",
            encoding="utf-8",
        )
        (tmp_path / "docs" / "sample.md").write_text("# Sample\n", encoding="utf-8")
        assert module.check(tmp_path) == 1

    def test_validator_rejects_malformed_registry_id(self) -> None:
        registry = {
            "XX": ControlRecord(
                control_id="XX",
                title="Bogus",
                checklist_id="XX",
                domain_code="XX",
                status="Reserved",
                first_published="2026-01-01",
                last_reviewed="2026-01-01",
                successor_id="",
            )
        }
        report = Report()
        check_control_ids({}, registry, report)
        assert "REGISTRY-INVALID-ID" in codes(report)

    def test_yaml_title_quotes_tabs_and_typed_scalars(self) -> None:
        from naabcheck.nav import _yaml_title

        assert _yaml_title("Tab\tTitle").startswith('"')
        assert _yaml_title("true").startswith('"')
        assert _yaml_title("2026-01-01").startswith('"')
        assert _yaml_title("Plain Title") == "Plain Title"


class TestCliSmoke:
    """Subprocess smoke tests: sys.path bootstrap, main() wiring, exit codes."""

    def _run(self, script: str, *args: str, cwd: Path = REPO_ROOT):
        import subprocess
        import sys

        return subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / script), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )

    def test_real_root_readonly_gates_pass(self) -> None:
        expectations = (
            ("validate-checklists.py", ("--strict", "--quiet"), "RESULT: PASSED"),
            ("build-registry.py", ("--check",), "consistent"),
            ("build-nav.py", ("--check",), "consistent"),
            ("check-workflows.py", (), "valid"),
            ("check-links.py", (), "All links resolve"),
        )
        for script, args, marker in expectations:
            result = self._run(script, *args)
            assert result.returncode == 0, (script, result.stdout, result.stderr)
            assert marker in result.stdout, (script, result.stdout)
            assert "Traceback" not in result.stderr

    def test_build_nav_print_parses_as_yaml(self, tmp_path: Path) -> None:
        from naabcheck.workflows import load_workflow

        result = self._run("build-nav.py", "--print")
        assert result.returncode == 0
        generated = tmp_path / "nav.yaml"
        generated.write_text(result.stdout, encoding="utf-8")
        doc = load_workflow(generated)
        assert isinstance(doc, list) and doc
        targets = []
        def collect(node):
            if isinstance(node, str):
                targets.append(node)
            elif isinstance(node, list):
                for item in node:
                    collect(item)
            elif isinstance(node, dict):
                for value in node.values():
                    collect(value)
        collect(doc)
        assert "02-network-security/index.md" in targets
        assert "index.md" in targets

    def test_empty_root_fails_cleanly_without_tracebacks(
        self, tmp_path: Path
    ) -> None:
        # Exact expected codes: a script silently ignoring --root and
        # validating the real checkout must fail these assertions.
        cases = (
            ("validate-checklists.py", ("--root", str(tmp_path)), 1),
            ("build-nav.py", ("--check", "--root", str(tmp_path)), 1),
            ("build-registry.py", ("--check", "--root", str(tmp_path)), 1),
            ("check-workflows.py", ("--root", str(tmp_path)), 1),
            ("check-links.py", ("--root", str(tmp_path)), 0),
            ("check-markdown.py", ("--report", "--root", str(tmp_path)), 1),
        )
        for script, args, expected_rc in cases:
            result = self._run(script, *args)
            assert result.returncode == expected_rc, (
                script,
                result.returncode,
                result.stdout,
                result.stderr,
            )
            assert "Traceback" not in result.stderr, (script, result.stderr)

    def test_build_registry_subprocess_modes_on_skeleton(
        self, tmp_path: Path
    ) -> None:
        docs = tmp_path / "docs"
        (docs / "references").mkdir(parents=True)
        (docs / "references" / "control-registry.csv").write_text(
            "control_id,title,checklist_id,domain_code,status,"
            "first_published,last_reviewed,successor_id\n",
            encoding="utf-8",
        )
        # Dates relative to today: fixed far-future-flavoured constants would
        # trip the builder's future-date rejection on a skewed clock.
        import datetime

        skeleton_date = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
        (docs / "sample.md").write_text(
            "# Sample\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-TEST\n"
            "- **Status:** Draft\n"
            "- **Review State:** Authoring Complete\n"
            f"- **Created:** {skeleton_date}\n"
            f"- **Last Reviewed:** {skeleton_date}\n\n"
            "## 5. Security Checklist\n\n"
            "### NET-TEST-001 The First Test Control\n\n"
            "- **Requirement:** A requirement.\n",
            encoding="utf-8",
        )
        (docs / "references" / "source-registry.csv").write_text(
            "source_id,name,current_version,publication_date,verification_date,"
            "status,canonical_url,license,notes\n"
            f"SRC-TEST,Test Standard,1,2026-01-01,{skeleton_date},stable,"
            "https://example.org/std,Mozilla Public License 2.0,Test.\n",
            encoding="utf-8",
        )
        root = str(tmp_path)
        assert self._run("build-registry.py", "--root", root).returncode == 1
        updated = self._run("build-registry.py", "--update", "--root", root)
        assert updated.returncode == 0, updated.stderr
        registry_after = (
            docs / "references" / "control-registry.csv"
        ).read_text(encoding="utf-8")
        assert "NET-TEST-001" in registry_after
        assert self._run("build-registry.py", "--root", root).returncode == 0
        sources = self._run("build-registry.py", "--sources", "--root", root)
        assert sources.returncode == 0, sources.stderr
        generated_sources = (docs / "references" / "source-registry.md").read_text(
            encoding="utf-8"
        )
        assert "Test Standard" in generated_sources
        nav = self._run("build-registry.py", "--nav", "--root", root)
        assert nav.returncode == 0, nav.stderr
        # --nav prints the generated navigation (dispatch must not swap
        # --sources/--nav): the skeleton's generated source registry is a
        # navigable document, so its path appears in the nav output.
        assert "references/source-registry.md" in nav.stdout

    def test_check_links_subprocess_broken_and_valid(self, tmp_path: Path) -> None:
        docs = tmp_path / "docs"
        docs.mkdir()
        (docs / "target.md").write_text("# Target\n", encoding="utf-8")
        (docs / "a.md").write_text("See [t](./missing.md).\n", encoding="utf-8")
        broken = self._run("check-links.py", "--root", str(tmp_path))
        assert broken.returncode == 1
        assert "Traceback" not in broken.stderr
        (docs / "a.md").write_text("See [t](./target.md).\n", encoding="utf-8")
        valid = self._run("check-links.py", "--root", str(tmp_path))
        assert valid.returncode == 0, valid.stderr

    def test_check_markdown_report_and_list_on_tiny_tree(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "one.md").write_text("# One\n", encoding="utf-8")
        listed = self._run("check-markdown.py", "--list", "--root", str(tmp_path))
        assert listed.returncode == 0, (listed.stdout, listed.stderr)
        assert "one.md" in listed.stdout
        reported = self._run(
            "check-markdown.py", "--report", "--root", str(tmp_path)
        )
        assert reported.returncode == 0, (reported.stdout, reported.stderr)
        assert "applicable for linting : 1" in reported.stdout

    def test_check_markdown_with_fake_npx(self, tmp_path: Path, monkeypatch) -> None:
        """The default lint path drives npx per batch and maps its exit code."""
        import os
        import sys

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        (tmp_path / "one.md").write_text("# One\n", encoding="utf-8")

        def write_fake_npx(exit_code: int) -> None:
            if sys.platform == "win32":
                (bin_dir / "npx.cmd").write_text(
                    "@echo off\r\n"
                    "echo Linting: 1 files\r\n"
                    f"exit /b {exit_code}\r\n",
                    encoding="utf-8",
                )
            else:
                fake = bin_dir / "npx"
                fake.write_text(
                    f"#!/bin/sh\necho 'Linting: 1 files'\nexit {exit_code}\n",
                    encoding="utf-8",
                )
                fake.chmod(0o755)

        monkeypatch.setenv(
            "PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
        )
        write_fake_npx(0)
        ok = self._run("check-markdown.py", "--root", str(tmp_path))
        assert ok.returncode == 0, (ok.stdout[-500:], ok.stderr[-500:])
        assert "Markdown lint passed" in ok.stdout
        write_fake_npx(3)
        failed = self._run("check-markdown.py", "--root", str(tmp_path))
        assert failed.returncode == 1
        assert "Markdown lint failed" in failed.stderr

    def test_check_external_with_stubbed_probe(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "check_links_ext", REPO_ROOT / "scripts" / "check-links.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        doc = parse(
            tmp_path,
            "a.md",
            "Bare https://example.org/bare and [x](https://example.org/inline) "
            "and [y][r].\n\n[r]: https://example.org/ref\n",
        )
        probed: list[str] = []

        def fake_probe(url, timeout, attempts=3):
            probed.append(url)
            if "inline" in url:
                return url, "HTTP 404"
            return url, None

        monkeypatch.setattr(module, "_probe", fake_probe)
        problems = module.check_external({doc.rel_path: doc}, timeout=5, workers=2)
        assert sorted(probed) == [
            "https://example.org/bare",
            "https://example.org/inline",
            "https://example.org/ref",
        ]
        assert problems == [
            "external link failed: https://example.org/inline (HTTP 404)"
        ]
        with pytest.raises(ValueError):
            module.check_external({doc.rel_path: doc}, timeout=5, workers=0)

    def test_validate_suppresses_cascade_on_corrupt_registry(
        self, tmp_path: Path
    ) -> None:
        import importlib.util

        (tmp_path / "docs" / "references").mkdir(parents=True)
        (tmp_path / "docs" / "references" / "control-registry.csv").write_text(
            "bogus,header\n1,2\n", encoding="utf-8"
        )
        (tmp_path / "docs" / "sample.md").write_text(
            "# Sample\n\n### NET-TEST-001 A Control\n", encoding="utf-8"
        )
        spec = importlib.util.spec_from_file_location(
            "validate_cli", REPO_ROOT / "scripts" / "validate-checklists.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report = module.validate(tmp_path)
        found = codes(report)
        assert "CONTROL-REGISTRY-UNREADABLE" in found
        # The cascade the suppression exists to prevent:
        assert "CONTROL-NOT-REGISTERED" not in found
        # ...and main() maps it to a clean exit 1 rather than a traceback.
        assert module.main(["--root", str(tmp_path)]) == 1


class TestRound2Hardening:
    """Round-2 regressions: crashes, silent passes, and alignment gaps."""

    def test_normalize_url_tolerates_invalid_ipv6(self) -> None:
        from naabcheck.registry import normalize_url

        # urlparse raises ValueError on a malformed bracketed host; the
        # normaliser must degrade gracefully instead of crashing.
        result = normalize_url("https://[::1/path")
        assert "[::1" in result

    def test_workflow_invalid_utf8_is_a_finding_not_a_crash(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "bad.yml"
        path.write_bytes(b"name: T\n\xff\xfe binary\n")
        problems = check_workflow(path)
        assert any("UTF-8" in problem for problem in problems)

    def test_workflow_job_without_steps_or_uses_is_flagged(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "w.yml"
        path.write_text(
            "name: T\non: [push]\npermissions:\n  contents: read\njobs:\n"
            "  empty:\n    runs-on: ubuntu-latest\n",
            encoding="utf-8",
        )
        assert any("neither" in p for p in check_workflow(path))

    def test_workflow_empty_step_and_non_string_uses_are_flagged(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "w.yml"
        path.write_text(
            "name: T\non: [push]\npermissions:\n  contents: read\njobs:\n"
            "  b:\n    runs-on: ubuntu-latest\n    steps:\n      - {}\n      - uses: 123\n",
            encoding="utf-8",
        )
        problems = check_workflow(path)
        assert any("empty" in p for p in problems)
        assert any("uses must be a string" in p for p in problems)

    def test_composite_action_structure_is_validated(self, tmp_path: Path) -> None:
        from naabcheck.workflows import check_composite_action_pins

        missing_runs = tmp_path / "a1" / "action.yml"
        missing_runs.parent.mkdir(parents=True)
        missing_runs.write_text("name: X\n", encoding="utf-8")
        assert any("runs" in p for p in check_composite_action_pins(missing_runs))

        bad_steps = tmp_path / "a2" / "action.yml"
        bad_steps.parent.mkdir(parents=True)
        bad_steps.write_text(
            "name: X\nruns:\n  using: composite\n  steps: notalist\n",
            encoding="utf-8",
        )
        assert any("steps" in p for p in check_composite_action_pins(bad_steps))

    def test_fenced_summary_table_does_not_satisfy_summary_checks(
        self, tmp_path: Path
    ) -> None:
        row = "| NET-SAMPLE-001 | Enforce TLS | Required | `NOT-TESTED` |"
        body = _sample_checklist_doc(row)
        body = body.replace(
            "## 6. Assessment Summary\n\n| Control ID",
            "## 6. Assessment Summary\n\n```\n| Control ID",
        ).replace(f"{row}\n\n## 7.", f"{row}\n```\n\n## 7.")
        doc = parse(tmp_path, "docs/02-network-security/sample.md", body)
        report = Report()
        check_checklist_structure(tmp_path, {doc.rel_path: doc}, report)
        assert "CHECKLIST-SUMMARY-MISSING-CONTROL" in codes(report)

    def test_bogus_reserved_registry_row_fails_integrity(self) -> None:
        registry = {
            "ZZZ-TEST-001": ControlRecord(
                control_id="ZZZ-TEST-001",
                title="Bogus",
                checklist_id="ZZZ-TEST",
                domain_code="XX",
                status="Reserved",
                first_published="not-a-date",
                last_reviewed="also-bad",
                successor_id="",
            )
        }
        report = Report()
        check_control_ids({}, registry, report)
        found = codes(report)
        assert "REGISTRY-INVALID-DATES" in found
        assert "REGISTRY-DOMAIN-MISMATCH" in found

    def test_nav_order_check_survives_colon_in_title(self, tmp_path: Path) -> None:
        docs = tmp_path / "docs"
        (docs / "00-overview").mkdir(parents=True)
        (docs / "00-overview" / "index.md").write_text("# Overview\n", encoding="utf-8")
        (docs / "index.md").write_text("# Home\n", encoding="utf-8")
        domain = docs / "02-network-security"
        domain.mkdir()
        (domain / "index.md").write_text("# Domain\n", encoding="utf-8")
        (domain / "a.md").write_text("# Foo: Bar\n", encoding="utf-8")
        (domain / "b.md").write_text("# Beta\n", encoding="utf-8")
        # Declared order is Beta before Foo — wrong vs generated (a, b).
        (tmp_path / "mkdocs.yml").write_text(
            "site_name: T\nnav:\n"
            "  - Home: index.md\n"
            "  - Overview: 00-overview/index.md\n"
            "  - Domain:\n"
            "      - Overview: 02-network-security/index.md\n"
            "      - Beta: 02-network-security/b.md\n"
            '      - "Foo: Bar": 02-network-security/a.md\n',
            encoding="utf-8",
        )
        problems = navigation_problems(tmp_path)
        assert any("navigation order" in p for p in problems)

    def test_double_backtick_span_hides_link_syntax(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "Example ``a ` [x](missing.md) b`` end.\n")
        assert doc.links == []

    def test_nested_sub_bullet_stays_in_field(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n## Metadata\n\n- **Checklist ID:** NET-SAMPLE\n\n"
            "## 5. Security Checklist\n\n"
            "### NET-SAMPLE-001 Enforce TLS\n\n"
            "- **Requirement:** Enforce TLS.\n"
            "- **References:**\n"
            "  - https://example.org/spec\n",
        )
        control = doc.controls[0]
        references = control.field("References")
        assert references is not None
        assert any(
            line.strip() == "- https://example.org/spec"
            for line in references.continuation_lines
        )

    def test_duplicate_metadata_is_flagged(self, tmp_path: Path) -> None:
        doc = parse(
            tmp_path,
            "a.md",
            "# T\n\n## Metadata\n\n"
            "- **Checklist ID:** NET-SAMPLE\n"
            "- **Status:** Draft\n"
            "- **Status:** Published\n",
        )
        assert doc.metadata_duplicates == ["Status"]
        assert doc.metadata["Status"].value.strip() == "Draft"

    def test_asvs_version_without_v_is_caught(self, tmp_path: Path) -> None:
        doc = parse(tmp_path, "a.md", "Bad: ASVS 4.0.0 V6.2.1 cited.\n")
        report = Report()
        check_asvs_citations(
            {doc.rel_path: doc}, load_asvs_requirements(REPO_ROOT), report
        )
        assert "ASVS-UNKNOWN-VERSION" in codes(report)

    def test_long_frontmatter_creates_no_phantom_heading(
        self, tmp_path: Path
    ) -> None:
        frontmatter = "---\n" + "".join(f"k{i}: v{i}\n" for i in range(70)) + "---\n"
        doc = parse(tmp_path, "a.md", frontmatter + "# Title\n\nBody.\n")
        texts = [text for _level, text, _line in doc.headings]
        assert "Title" in texts
        assert not any(text.startswith("k69") for text in texts)

    def test_unused_reference_definition_does_not_rescue_orphan(
        self, tmp_path: Path
    ) -> None:
        index_doc = parse(
            tmp_path,
            "docs/index.md",
            "# Docs\n\nNo usage here.\n\n[guide]: ./guide.md\n",
        )
        guide_doc = parse(tmp_path, "docs/guide.md", "# Guide\n")
        report = Report()
        check_orphaned_documents(
            tmp_path,
            {index_doc.rel_path: index_doc, guide_doc.rel_path: guide_doc},
            report,
        )
        assert "ORPHAN-DOCUMENT" in codes(report)

    def test_check_links_flags_empty_reference_target(
        self, tmp_path: Path
    ) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "check_links_empty_ref", REPO_ROOT / "scripts" / "check-links.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        doc = parse(tmp_path, "a.md", "Use [x][r].\n\n[r]: <>\n")
        problems = module.check_internal(tmp_path, {doc.rel_path: doc})
        assert any("empty reference" in problem for problem in problems)
