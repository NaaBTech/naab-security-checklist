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
    check_internal_links,
    check_markdown_hygiene,
    check_mappings,
    check_orphaned_documents,
    check_source_registry,
)
from naabcheck.model import (  # noqa: E402
    PUBLISHED_CHECKLIST_STATUSES,
    REVIEW_STATE_CONTROL_STATUS,
    Report,
)
from naabcheck.nav import navigation_problems  # noqa: E402
from naabcheck.parser import github_anchor, parse_document  # noqa: E402
from naabcheck.registry import (  # noqa: E402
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
        assert any(url.startswith("https://example.org") for url, _ in doc.bare_urls)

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
        registry = load_control_registry(REPO_ROOT)
        assert isinstance(registry, dict)
        for control_id, record in registry.items():
            assert control_id == record.control_id

    def test_asvs_requirements_are_vendored(self) -> None:
        requirements = load_asvs_requirements(REPO_ROOT)
        assert len(requirements) == 345
        assert "V6.2.1" in requirements
        assert "V17.3.2" in requirements

    def test_asvs_export_contains_no_unknown_chapter(self) -> None:
        requirements = load_asvs_requirements(REPO_ROOT)
        chapters = {requirement.split(".")[0] for requirement in requirements}
        assert chapters == {f"V{index}" for index in range(1, 18)}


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

    def test_missing_notes_on_partial_is_an_error(self, tmp_path: Path) -> None:
        self._write_mapping(
            tmp_path,
            "WEB-SESS-001,OWASP Application Security Verification Standard,"
            "V7.2.1,5.0.0,Partial,\n",
        )
        control = type("R", (), {"status": "Published", "control_id": "WEB-SESS-001"})()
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
        control = type("R", (), {"status": "Published", "control_id": "WEB-SESS-001"})()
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
        registry = load_control_registry(REPO_ROOT)
        assert len(registry) == len(set(registry))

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
        import re
        from naabcheck.workflows import ACTION_PIN_RE, TRUSTED_ORG_WORKFLOW_PREFIX

        for path in sorted((REPO_ROOT / ".github" / "workflows").glob("*.yml")):
            for line in path.read_text(encoding="utf-8").splitlines():
                match = ACTION_PIN_RE.search(line)
                if not match:
                    continue
                action = match.group("action")
                ref = match.group("ref")
                if action.startswith(TRUSTED_ORG_WORKFLOW_PREFIX) and ref == "main":
                    continue
                assert re.fullmatch(r"[0-9a-f]{40}", ref), (
                    f"{path}: action '{action}' pinned to '{ref}' rather than a commit SHA"
                )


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
            assert (
                document.metadata["Review State"].value.strip()
                == "Authoring Complete"
            ), f"{name} does not declare the expected review state"


class TestNavigation:
    """Tests for the navigation generator."""

    def test_generated_navigation_matches_the_declared_navigation(self) -> None:
        """The generator's output must satisfy the navigation check."""
        from naabcheck.nav import build_nav_yaml, navigation_problems

        build_nav_yaml(REPO_ROOT)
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

        on_disk = {
            path.relative_to(REPO_ROOT).as_posix()
            for path in REPO_ROOT.rglob("*.md")
            if path.is_file()
            and not any(
                part in {".git", "site", "node_modules", ".pytest_cache"}
                for part in path.relative_to(REPO_ROOT).parts
            )
        }
        accounted = {path.as_posix() for path in applicable} | {
            path.as_posix() for path, _ in ignored
        }
        assert accounted == on_disk, (
            "files not accounted for by the lint policy: "
            f"{sorted(on_disk - accounted)}"
        )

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

    def test_same_org_reusable_workflow_on_main_is_allowed(self, tmp_path: Path) -> None:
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
        assert check_action_pins(path) == []


class TestNavigationChecks:
    """Tests for the documentation navigation consistency check."""

    def test_repository_navigation_is_consistent(self) -> None:
        problems = navigation_problems(REPO_ROOT)
        assert problems == [], "\n".join(problems)

    def test_every_domain_index_is_reachable(self) -> None:
        from naabcheck.model import SECURITY_DOMAINS

        for domain in SECURITY_DOMAINS:
            index = REPO_ROOT / "docs" / domain / "index.md"
            assert index.is_file(), f"missing domain index: {domain}"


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
        assert "DUPLICATE-CONTROL-ID" not in codes(report)
        assert "CONTROL-MISSING-FIELD" not in codes(report)
        assert "CONTROL-INVALID-PRIORITY" not in codes(report)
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
