# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the 2026-12-28 script-slice review fixes.

Covers check-links SSRF policy, nav switch-off guards, markdown-lint
coverage accounting, registry integrity, catalog export hardening,
workflow security checks, source-registry rendering/URL handling and
heading anchors. No test touches the network: DNS and urlopen are
stubbed, and the markdown linter is a fake ``npx``.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import os
import re
import stat
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = REPO_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def load_script(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------------- #
# 1. check-links --external SSRF policy
# --------------------------------------------------------------------- #


class TestCheckLinksSsrf:
    def _module(self, monkeypatch, resolver=None):
        module = load_script("check_links_review", "check-links.py")
        calls = []

        def fake_urlopen(request, timeout=None):
            calls.append(request)

            class Response:
                status = 200

                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    return False

            return Response()

        monkeypatch.setattr(module, "urlopen", fake_urlopen)
        monkeypatch.setattr(
            module,
            "_resolve_host",
            resolver or (lambda host, port: ["93.184.216.34"]),
        )
        monkeypatch.setattr(module.time, "sleep", lambda seconds: None)
        return module, calls

    @pytest.mark.parametrize(
        "url",
        [
            "http://127.0.0.1/admin",
            "http://2130706433/admin",  # decimal loopback
            "http://0x7f000001/admin",  # hex loopback
            "http://0177.0.0.1/admin",  # octal loopback
            "http://127.1/admin",  # inet_aton short form
            "http://[::1]/admin",
            "http://[::ffff:127.0.0.1]/admin",
            "http://10.0.0.5/",
            "http://192.168.1.1/",
            "http://169.254.169.254/latest/meta-data/",
            "http://100.64.0.1/",
            "http://224.0.0.1/",
            "http://0.0.0.0/",
            "http://localhost/admin",
            "http://service.localhost/admin",
            "file:///etc/passwd",
            "ftp://example.org/file",
            "gopher://example.org/",
        ],
    )
    def test_non_global_destinations_are_blocked(self, monkeypatch, url):
        module, calls = self._module(monkeypatch)
        _url, error = module._probe(url, timeout=5, attempts=1)
        assert error is not None and "blocked" in error
        assert calls == []

    def test_dns_private_and_mixed_answers_are_blocked(self, monkeypatch):
        module, calls = self._module(
            monkeypatch, resolver=lambda host, port: ["93.184.216.34", "10.0.0.1"]
        )
        _url, error = module._probe("https://example.org/", 5, attempts=1)
        assert error is not None and "blocked" in error
        assert calls == []

    def test_dns_failure_is_a_probe_failure(self, monkeypatch):
        import socket

        def resolver(host, port):
            raise socket.gaierror("no such host")

        module, calls = self._module(monkeypatch, resolver=resolver)
        _url, error = module._probe("https://missing.example/", 5, attempts=1)
        assert error is not None and "DNS" in error
        assert calls == []

    def test_public_destination_is_probed_and_token_scoped(
        self, monkeypatch
    ):
        module, calls = self._module(monkeypatch)
        monkeypatch.setenv("GITHUB_TOKEN", "sekret")
        assert module._probe("https://example.org/", 5, attempts=1)[1] is None
        assert "Authorization" not in calls[-1].headers
        assert module._probe("https://github.com/org/repo", 5, attempts=1)[1] is None
        assert calls[-1].headers.get("Authorization") == "Bearer sekret"
        # Plain-http github.com never receives the token.
        assert module._probe("http://github.com/org/repo", 5, attempts=1)[1] is None
        assert "Authorization" not in calls[-1].headers

    def test_redirect_targets_are_revalidated(self, monkeypatch):
        module, _calls = self._module(monkeypatch)
        from urllib.request import Request

        handler = module._StripAuthorizationOnRedirect()
        request = Request(
            "https://example.org/",
            headers={"Authorization": "Bearer sekret"},
        )
        for target in (
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd",
            "http://127.0.0.1/",
        ):
            with pytest.raises(module._BlockedDestination):
                handler.redirect_request(request, None, 302, "Found", {}, target)
        redirected = handler.redirect_request(
            request, None, 302, "Found", {}, "https://example.net/other"
        )
        assert redirected is not None
        assert "Authorization" not in redirected.headers

    def test_failure_output_redacts_userinfo_and_query(self, monkeypatch):
        module, _calls = self._module(monkeypatch)
        url = "https://user:hunter2@127.0.0.1/x?token=abc123&ok=1"
        doc = SimpleNamespace(
            bare_urls=[(url, 1)], links=[], reference_links={}
        )
        problems = module.check_external({"a.md": doc}, timeout=5, workers=1)
        assert len(problems) == 1
        assert "hunter2" not in problems[0]
        assert "abc123" not in problems[0]
        assert "***@" in problems[0]
        assert "REDACTED" in problems[0]
        assert "ok=1" in problems[0]

    def test_worker_and_timeout_caps(self, monkeypatch):
        module, _calls = self._module(monkeypatch)
        with pytest.raises(ValueError):
            module.check_external({}, timeout=5, workers=65)
        with pytest.raises(ValueError):
            module.check_external({}, timeout=61, workers=1)
        with pytest.raises(SystemExit):
            module.main(["--external", "--workers", "65"])
        with pytest.raises(SystemExit):
            module.main(["--external", "--timeout", "61"])


# --------------------------------------------------------------------- #
# 2. Navigation checker switch-off guards
# --------------------------------------------------------------------- #


def _nav_repo(tmp_path: Path, nav_body: str, extra_config: str = "") -> Path:
    docs = tmp_path / "docs"
    (docs / "00-overview").mkdir(parents=True)
    (docs / "02-network-security").mkdir(parents=True)
    (docs / "index.md").write_text("# Home\n", encoding="utf-8")
    (docs / "00-overview" / "index.md").write_text("# Overview\n", encoding="utf-8")
    (docs / "02-network-security" / "index.md").write_text(
        "# Domain\n", encoding="utf-8"
    )
    (docs / "02-network-security" / "a.md").write_text("# Alpha\n", encoding="utf-8")
    (docs / "02-network-security" / "b.md").write_text("# Beta\n", encoding="utf-8")
    (tmp_path / "mkdocs.yml").write_text(
        "site_name: T\nnav:\n" + nav_body + extra_config, encoding="utf-8"
    )
    return tmp_path


_NAV_OK = (
    "  - Home: index.md\n"
    "  - Overview: 00-overview/index.md\n"
    "  - Domain:\n"
    "      - Overview: 02-network-security/index.md\n"
    "      - Alpha: 02-network-security/a.md\n"
    "      - Beta: 02-network-security/b.md\n"
)


class TestNavGuards:
    def test_wildcard_exclusion_of_domain_docs_is_rejected(self, tmp_path):
        from naabcheck.nav import navigation_problems

        root = _nav_repo(
            tmp_path,
            "  - Home: index.md\n  - Overview: 00-overview/index.md\n",
            "not_in_nav: |\n  *.md\n",
        )
        problems = navigation_problems(root)
        assert any("wildcard" in p and "domain/profile" in p for p in problems)

    def test_pattern_matching_more_than_25_documents_is_rejected(
        self, tmp_path
    ):
        from naabcheck.nav import navigation_problems

        root = _nav_repo(tmp_path, _NAV_OK, "not_in_nav: |\n  misc/*.md\n")
        misc = root / "docs" / "misc"
        misc.mkdir()
        for index in range(26):
            (misc / f"page-{index:02d}.md").write_text("# P\n", encoding="utf-8")
        problems = navigation_problems(root)
        assert any("more than 25" in p for p in problems)

    def test_exact_domain_exclusion_is_allowed(self, tmp_path):
        # Excluding one checklist by its exact, reviewable path stays
        # legitimate; only wildcard switch-off patterns are rejected.
        from naabcheck.nav import navigation_problems

        root = _nav_repo(
            tmp_path,
            _NAV_OK.replace("      - Beta: 02-network-security/b.md\n", ""),
            "not_in_nav:\n  - 02-network-security/b.md\n",
        )
        assert navigation_problems(root) == []

    def test_order_checked_on_intersection_when_sets_differ(self, tmp_path):
        from naabcheck.nav import navigation_problems

        # 00-overview/index.md omitted (set difference) AND a/b swapped:
        # the order problem must still be reported.
        root = _nav_repo(
            tmp_path,
            "  - Home: index.md\n"
            "  - Domain:\n"
            "      - Overview: 02-network-security/index.md\n"
            "      - Beta: 02-network-security/b.md\n"
            "      - Alpha: 02-network-security/a.md\n",
        )
        problems = navigation_problems(root)
        assert any("navigation order" in p for p in problems)

    def test_non_markdown_target_must_exist(self, tmp_path):
        from naabcheck.nav import navigation_problems

        root = _nav_repo(tmp_path, _NAV_OK + "  - Asset: assets/missing.png\n")
        assert any(
            "does not exist" in p and "missing.png" in p
            for p in navigation_problems(root)
        )
        asset = root / "docs" / "assets"
        asset.mkdir()
        (asset / "missing.png").write_bytes(b"png")
        assert navigation_problems(root) == []

    @pytest.mark.parametrize(
        "nav_body,marker",
        [
            ("  - Home: index.md\n  - 42\n", "not a string"),
            ("  - Home: index.md\n  - Empty Section:\n", "empty"),
            ("  - Home: index.md\n  - Empty Section: []\n", "empty"),
            ("  - 7: index.md\n", "title"),
            ("  - Home: 42\n", "invalid target"),
        ],
    )
    def test_invalid_nav_nodes_are_flagged(self, tmp_path, nav_body, marker):
        from naabcheck.nav import navigation_problems

        root = _nav_repo(tmp_path, nav_body)
        assert any(marker in p for p in navigation_problems(root))

    def test_generated_nav_quotes_paths_and_titles(self, tmp_path):
        import yaml

        from naabcheck.nav import _yaml_title, build_nav_yaml

        root = _nav_repo(tmp_path, _NAV_OK)
        generated = build_nav_yaml(root)
        assert '- Home: "index.md"' in generated
        assert '"02-network-security/a.md"' in generated
        parsed = yaml.safe_load(generated)
        assert isinstance(parsed, list)
        # Leading comma and Unicode line separators force quoting and
        # round-trip through YAML unchanged.
        for title in (",Leading Comma", "Line\u2028Break", "NEL\u0085Here"):
            rendered = _yaml_title(title)
            assert rendered.startswith('"')
            assert yaml.safe_load(f"key: {rendered}")["key"] == title

    def test_build_nav_check_and_print_are_mutually_exclusive(self):
        module = load_script("build_nav_review", "build-nav.py")
        with pytest.raises(SystemExit):
            module.main(["--check", "--print"])


# --------------------------------------------------------------------- #
# 3. check-markdown coverage
# --------------------------------------------------------------------- #


class TestCheckMarkdown:
    def _module(self):
        return load_script("check_markdown_review", "check-markdown.py")

    def test_discover_is_case_insensitive_and_keeps_hash_names(self, tmp_path):
        module = self._module()
        (tmp_path / "UPPER.MD").write_text("# U\n", encoding="utf-8")
        (tmp_path / "#hash.md").write_text("# H\n", encoding="utf-8")
        (tmp_path / "normal.md").write_text("# N\n", encoding="utf-8")
        applicable, _ignored = module.discover(tmp_path)
        names = {path.as_posix() for path in applicable}
        assert names == {"UPPER.MD", "#hash.md", "normal.md"}
        assert module._glob_escape("#hash.md") == "\\#hash.md"
        assert module._glob_escape("[draft].md") == "\\[draft\\].md"

    def test_broken_symlink_fails(self, tmp_path):
        module = self._module()
        (tmp_path / "real.md").write_text("# R\n", encoding="utf-8")
        try:
            (tmp_path / "broken.md").symlink_to(tmp_path / "missing.md")
        except OSError:
            pytest.skip("symlinks unavailable")
        _applicable, ignored = module.discover(tmp_path)
        assert any("broken symlink" in reason for _p, reason in ignored)
        assert module.main(["--root", str(tmp_path), "--report"]) == 1
        assert module.main(["--root", str(tmp_path), "--list"]) == 1

    def _fake_npx(self, tmp_path: Path, linting_line: str | None = None):
        record = tmp_path / "argv.txt"
        fake = tmp_path / "npx"
        count_expr = linting_line or 'Linting: $(( $# - 2 )) file(s)'
        fake.write_text(
            "#!/bin/sh\n"
            f'printf "%s\\n" "$@" > "{record}"\n'
            f'echo "{count_expr}"\n'
            'echo "Summary: 0 error(s)"\n',
            encoding="utf-8",
        )
        fake.chmod(0o755)
        return fake, record

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX fake npx")
    def test_fake_npx_argv_pin_and_escaping(self, tmp_path, monkeypatch):
        module = self._module()
        (tmp_path / "#hash.md").write_text("# H\n", encoding="utf-8")
        (tmp_path / "normal.md").write_text("# N\n", encoding="utf-8")
        fake, record = self._fake_npx(tmp_path)
        monkeypatch.setattr(module, "_find_npx", lambda: str(fake))
        assert module.main(["--root", str(tmp_path)]) == 0
        argv = record.read_text(encoding="utf-8").splitlines()
        assert argv[0] == "--yes"
        assert argv[1] == "markdownlint-cli2@0.24.2"
        assert "\\#hash.md" in argv
        assert "normal.md" in argv

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX fake npx")
    def test_linting_count_mismatch_fails(self, tmp_path, monkeypatch):
        module = self._module()
        (tmp_path / "normal.md").write_text("# N\n", encoding="utf-8")
        fake, _record = self._fake_npx(tmp_path, "Linting: 0 file(s)")
        monkeypatch.setattr(module, "_find_npx", lambda: str(fake))
        assert module.main(["--root", str(tmp_path)]) == 1

    def test_missing_npx_fails(self, tmp_path, monkeypatch):
        module = self._module()
        (tmp_path / "normal.md").write_text("# N\n", encoding="utf-8")
        monkeypatch.setattr(module, "_find_npx", lambda: None)
        assert module.main(["--root", str(tmp_path)]) == 1


# --------------------------------------------------------------------- #
# 4. build-registry integrity
# --------------------------------------------------------------------- #

_REGISTRY_HEADER = (
    "control_id,title,checklist_id,domain_code,status,"
    "first_published,last_reviewed,successor_id\n"
)


def _registry_repo(tmp_path: Path, registry_body: str, with_control=True):
    (tmp_path / "docs" / "references").mkdir(parents=True)
    (tmp_path / "docs" / "references" / "control-registry.csv").write_text(
        registry_body, encoding="utf-8"
    )
    body = (
        "### NET-TEST-001 The First Test Control\n\n"
        "- **Requirement:** A requirement.\n"
        if with_control
        else ""
    )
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
    return tmp_path


class TestBuildRegistry:
    def _module(self):
        return load_script("build_registry_review", "build-registry.py")

    def test_future_registry_date_rejected_in_check_and_update(self, tmp_path):
        module = self._module()
        body = (
            _REGISTRY_HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-11-12,2999-01-01,\n"
        )
        root = _registry_repo(tmp_path, body)
        assert module.check(root) == 1
        assert module.update(root) == 1
        registry = root / "docs" / "references" / "control-registry.csv"
        assert registry.read_text(encoding="utf-8") == body

    @pytest.mark.parametrize(
        "row",
        [
            # empty title
            "NET-OLD-001,,NET-OLD,NET,Reserved,2026-01-01,2026-01-01,\n",
            # malformed checklist_id
            "NET-OLD-001,Old,not-an-id,NET,Reserved,2026-01-01,2026-01-01,\n",
            # unknown domain code
            "NET-OLD-001,Old,NET-OLD,XXX,Retired,2026-01-01,2026-01-01,\n",
            # malformed dates
            "NET-OLD-001,Old,NET-OLD,NET,Reserved,soon,2026-01-01,\n",
            # future orphan date
            "NET-OLD-001,Old,NET-OLD,NET,Retired,2026-01-01,2999-01-01,\n",
        ],
    )
    def test_orphan_row_integrity_in_check_and_update(self, tmp_path, row):
        module = self._module()
        body = (
            _REGISTRY_HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-11-12,2026-11-12,\n"
            + row
        )
        root = _registry_repo(tmp_path, body)
        assert module.check(root) == 1
        assert module.update(root) == 1
        registry = root / "docs" / "references" / "control-registry.csv"
        assert registry.read_text(encoding="utf-8") == body

    def test_successor_must_not_be_reserved(self, tmp_path):
        module = self._module()
        body = (
            _REGISTRY_HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-11-12,2026-11-12,\n"
            + "NET-OLD-001,Old,NET-OLD,NET,Retired,2026-01-01,2026-01-01,"
            "NET-NEXT-001\n"
            + "NET-NEXT-001,Next,NET-NEXT,NET,Reserved,2026-01-01,2026-01-01,\n"
        )
        root = _registry_repo(tmp_path, body)
        assert module.check(root) == 1
        assert module.update(root) == 1

    def test_successor_to_defined_control_passes(self, tmp_path):
        module = self._module()
        body = (
            _REGISTRY_HEADER
            + "NET-TEST-001,The First Test Control,NET-TEST,NET,Draft,"
            "2026-11-12,2026-11-12,\n"
            + "NET-OLD-001,Old,NET-OLD,NET,Retired,2026-01-01,2026-01-01,"
            "NET-TEST-001\n"
        )
        root = _registry_repo(tmp_path, body)
        assert module.check(root) == 0
        assert module.update(root) == 0

    def test_check_is_mutually_exclusive_with_writing_modes(self):
        module = self._module()
        with pytest.raises(SystemExit):
            module.main(["--check", "--update"])
        with pytest.raises(SystemExit):
            module.main(["--check", "--sources"])

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX file modes")
    def test_atomic_write_preserves_mode_0644(self, tmp_path):
        module = self._module()
        root = _registry_repo(tmp_path, _REGISTRY_HEADER)
        registry = root / "docs" / "references" / "control-registry.csv"
        registry.chmod(0o600)
        assert module.update(root) == 0
        assert stat.S_IMODE(registry.stat().st_mode) == 0o644


# --------------------------------------------------------------------- #
# 5. export-catalog hardening
# --------------------------------------------------------------------- #

_SOURCE_HEADER = (
    "source_id,name,current_version,publication_date,verification_date,"
    "status,canonical_url,license,notes\n"
)
_SOURCE_ROW = (
    "SRC-ONE,Example Standard,1.0,2026-01-01,2026-11-12,stable,"
    "https://example.org/spec,CC-BY-4.0,\n"
)
_MAPPING_HEADER = (
    "internal_control_id,external_standard,external_control_id,"
    "external_version,relationship,notes\n"
)


def _control_doc(checklist_id: str, control_id: str, requirement: str) -> str:
    return (
        "# Doc\n\n## Metadata\n\n"
        f"- **Checklist ID:** {checklist_id}\n"
        "- **Status:** Draft\n"
        "- **Review State:** Authoring Complete\n"
        "- **Version:** 1.0.0\n\n"
        "## 5. Security Checklist\n\n"
        f"### {control_id} A Control, With Comma\n\n"
        f"- **Requirement:** {requirement}\n"
        "  continuation line with \"quotes\" and ünïcode.\n"
        "- **Priority:** Required\n"
        "- **Verification Type:** Manual\n"
    )


def _catalog_repo(tmp_path: Path) -> Path:
    docs = tmp_path / "docs"
    (docs / "01-governance-risk").mkdir(parents=True)
    (docs / "profiles").mkdir(parents=True)
    (docs / "references").mkdir(parents=True)
    (docs / "mappings").mkdir(parents=True)
    (docs / "01-governance-risk" / "check.md").write_text(
        _control_doc("GRC-TEST", "GRC-TEST-001", "=2+2 formula-looking"),
        encoding="utf-8",
    )
    (docs / "01-governance-risk" / "index.md").write_text(
        "# Index\n", encoding="utf-8"
    )
    (docs / "profiles" / "env.md").write_text(
        _control_doc("GRC-ENV", "GRC-ENV-001", "Profile requirement."),
        encoding="utf-8",
    )
    (docs / "01-governance-risk" / "tech-profile.md").write_text(
        _control_doc("GRC-TECH", "GRC-TECH-001", "Tech profile requirement."),
        encoding="utf-8",
    )
    (docs / "references" / "source-registry.csv").write_text(
        _SOURCE_HEADER + _SOURCE_ROW, encoding="utf-8"
    )
    (docs / "mappings" / "map.csv").write_text(
        _MAPPING_HEADER
        + "GRC-TEST-001,Example Standard,EX-1,1.0,Direct,note\n",
        encoding="utf-8-sig",
    )
    return tmp_path


class TestExportCatalog:
    def _module(self):
        return load_script("export_catalog_review", "export-catalog.py")

    def test_synthetic_classification_continuation_and_formula(
        self, tmp_path
    ):
        module = self._module()
        root = _catalog_repo(tmp_path)
        out = tmp_path / "out"
        summary = module.write_catalog(root, out)
        assert summary["checklists"] == 1
        assert summary["profiles"] == 2
        assert summary["controls"] == 3
        assert summary["mappings"] == 1

        payload = json.loads((out / "catalog.json").read_text(encoding="utf-8"))
        control = next(
            c for c in payload["controls"] if c["control_id"] == "GRC-TEST-001"
        )
        assert control["document_type"] == "checklist"
        assert "continuation line" in control["requirement"]
        assert "ünïcode" in control["requirement"]
        assert control["requirement"].startswith("=2+2")
        assert control["title"] == "A Control, With Comma"

        with (out / "controls.csv").open(encoding="utf-8", newline="") as handle:
            rows = {r["control_id"]: r for r in csv.DictReader(handle)}
        # Formula cell neutralised in CSV only; quoting/unicode survive.
        assert rows["GRC-TEST-001"]["requirement"].startswith("'=2+2")
        assert "ünïcode" in rows["GRC-TEST-001"]["requirement"]
        assert rows["GRC-TEST-001"]["title"] == "A Control, With Comma"

    def test_mapping_header_and_truncated_row_fail(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path)
        mapping = root / "docs" / "mappings" / "map.csv"
        mapping.write_text("wrong,header\n1,2\n", encoding="utf-8")
        with pytest.raises(ValueError):
            module.build_catalog(root)
        mapping.write_text(
            _MAPPING_HEADER + "GRC-TEST-001,Only Two\n", encoding="utf-8"
        )
        with pytest.raises(ValueError):
            module.build_catalog(root)

    def test_duplicate_source_id_fails(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path)
        sources = root / "docs" / "references" / "source-registry.csv"
        sources.write_text(
            _SOURCE_HEADER + _SOURCE_ROW + _SOURCE_ROW, encoding="utf-8"
        )
        with pytest.raises(ValueError, match="duplicate source_id"):
            module.build_catalog(root)

    def test_invalid_utf8_document_fails(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path)
        (root / "docs" / "01-governance-risk" / "bad.md").write_bytes(
            b"# Bad \xff\xfe\n"
        )
        with pytest.raises(ValueError, match="unreadable"):
            module.build_catalog(root)

    def test_registry_count_mismatch_fails(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path)
        (root / "docs" / "references" / "control-registry.csv").write_text(
            _REGISTRY_HEADER
            + "GRC-TEST-001,A Control,GRC-TEST,GRC,Draft,2026-01-01,2026-01-01,\n",
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="registry"):
            module.build_catalog(root)

    def test_symlinked_target_is_refused(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path)
        out = tmp_path / "out"
        out.mkdir()
        elsewhere = tmp_path / "elsewhere.json"
        elsewhere.write_text("keep", encoding="utf-8")
        try:
            (out / "catalog.json").symlink_to(elsewhere)
        except OSError:
            pytest.skip("symlinks unavailable")
        with pytest.raises(ValueError, match="symlink"):
            module.write_catalog(root, out)
        assert elsewhere.read_text(encoding="utf-8") == "keep"

    def test_main_default_out_dir_follows_root(self, tmp_path):
        module = self._module()
        root = _catalog_repo(tmp_path / "repo")
        root.mkdir(parents=True, exist_ok=True)
        assert module.main(["--root", str(root)]) == 0
        assert (root / "dist" / "catalog" / "catalog.json").is_file()


# --------------------------------------------------------------------- #
# 6. Workflow security checks
# --------------------------------------------------------------------- #

_WF_HEADER = "name: T\npermissions:\n  contents: read\n"


def _workflow(tmp_path: Path, body: str) -> Path:
    directory = tmp_path / ".github" / "workflows"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "w.yml"
    path.write_text(body, encoding="utf-8")
    return path


def _job(steps: str, extra: str = "", trigger: str = "[push]") -> str:
    return (
        _WF_HEADER
        + f"on: {trigger}\njobs:\n  build:\n    runs-on: ubuntu-latest\n"
        + extra
        + "    steps:\n"
        + steps
    )


_SHA = "a" * 40


class TestWorkflowSecurity:
    def test_pull_request_target_checkout_of_head_is_flagged(self, tmp_path):
        from naabcheck.workflows import check_workflow

        body = _job(
            f"      - uses: actions/checkout@{_SHA}\n"
            "        with:\n"
            "          ref: ${{ github.event.pull_request.head.sha }}\n",
            trigger="[pull_request_target]",
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("pull-request head" in p for p in problems)

    def test_pull_request_target_default_checkout_passes(self, tmp_path):
        from naabcheck.workflows import check_workflow

        body = _job(
            f"      - uses: actions/checkout@{_SHA}\n",
            trigger="[pull_request_target]",
        )
        assert check_workflow(_workflow(tmp_path, body)) == []

    def test_event_interpolation_in_run_is_flagged(self, tmp_path):
        from naabcheck.workflows import check_workflow

        body = _job(
            '      - run: echo "${{ github.event.issue.title }}"\n'
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("script injection" in p for p in problems)
        safe = _job(
            "      - run: echo \"$TITLE\"\n"
            "        env:\n"
            "          TITLE: ${{ github.event.issue.title }}\n"
        )
        assert check_workflow(_workflow(tmp_path, safe)) == []

    def test_secrets_inherit_is_flagged(self, tmp_path):
        from naabcheck.workflows import check_workflow

        body = (
            _WF_HEADER
            + "on: [push]\njobs:\n  caller:\n"
            + f"    uses: org/repo/.github/workflows/x.yml@{_SHA}\n"
            + "    secrets: inherit\n"
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("secrets: inherit" in p for p in problems)

    def test_local_action_escape_and_missing_are_flagged(self, tmp_path):
        from naabcheck.workflows import check_workflows

        _workflow(tmp_path, _job("      - uses: ./../outside\n"))
        assert any("escapes" in p for p in check_workflows(tmp_path))
        _workflow(tmp_path, _job("      - uses: ./.github/actions/missing\n"))
        assert any("does not exist" in p for p in check_workflows(tmp_path))
        action = tmp_path / ".github" / "actions" / "setup"
        action.mkdir(parents=True)
        (action / "action.yml").write_text(
            "name: Setup\nruns:\n  using: composite\n  steps:\n"
            "    - run: echo ok\n      shell: bash\n",
            encoding="utf-8",
        )
        _workflow(tmp_path, _job("      - uses: ./.github/actions/setup\n"))
        assert check_workflows(tmp_path) == []

    def test_docker_action_in_composite_is_flagged(self, tmp_path):
        from naabcheck.workflows import check_composite_action_pins

        action = tmp_path / ".github" / "actions" / "x"
        action.mkdir(parents=True)
        path = action / "action.yml"
        path.write_text(
            "name: X\nruns:\n  using: composite\n  steps:\n"
            "    - uses: docker://alpine:3.19\n",
            encoding="utf-8",
        )
        assert any(
            "Docker" in p for p in check_composite_action_pins(path, tmp_path)
        )

    @pytest.mark.parametrize(
        "image,ok",
        [
            ("alpine", False),
            ("alpine:latest", False),
            ("alpine:3.19", True),
            ("ghcr.io/org/img@sha256:" + "b" * 64, True),
            ("localhost:5000/img", False),
            ("localhost:5000/img:1.0", True),
        ],
    )
    def test_container_image_pinning(self, tmp_path, image, ok):
        from naabcheck.workflows import check_workflow

        body = _job(
            "      - run: echo ok\n", extra=f"    container: {image}\n"
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert (problems == []) is ok, problems

    @pytest.mark.parametrize(
        "runs_on",
        ["self-hosted", "[self-hosted, linux]", "{labels: [self-hosted]}"],
    )
    def test_self_hosted_runner_is_flagged(self, tmp_path, runs_on):
        from naabcheck.workflows import check_workflow

        body = (
            _WF_HEADER
            + "on: [push]\njobs:\n  build:\n"
            + f"    runs-on: {runs_on}\n"
            + "    steps:\n      - run: echo ok\n"
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("self-hosted" in p for p in problems)

    @pytest.mark.parametrize(
        "permissions,marker",
        [
            ("      packages: write\n", "forbidden"),
            ("      bogus-scope: read\n", "unknown"),
            ("      contents: bogus\n", "invalid value"),
        ],
    )
    def test_job_permission_problems(self, tmp_path, permissions, marker):
        from naabcheck.workflows import check_workflow

        body = _job(
            "      - run: echo ok\n",
            extra="    permissions:\n" + permissions,
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any(marker in p for p in problems)

    @pytest.mark.parametrize(
        "top_level",
        ["write-all", "read-all", "{contents: write}", "{contents: read, issues: read}"],
    )
    def test_top_level_permissions_must_be_exactly_contents_read(
        self, tmp_path, top_level
    ):
        from naabcheck.workflows import check_workflow

        body = (
            f"name: T\npermissions: {top_level}\non: [push]\njobs:\n"
            "  build:\n    runs-on: ubuntu-latest\n"
            "    steps:\n      - run: echo ok\n"
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("top-level permissions" in p for p in problems)

    def test_job_permissions_write_all_string_is_flagged(self, tmp_path):
        from naabcheck.workflows import check_workflow

        body = _job(
            "      - run: echo ok\n", extra="    permissions: write-all\n"
        )
        problems = check_workflow(_workflow(tmp_path, body))
        assert any("must be a mapping" in p for p in problems)

    def test_repository_workflows_still_pass(self):
        from naabcheck.workflows import check_workflows

        assert check_workflows(REPO_ROOT) == []


# --------------------------------------------------------------------- #
# 7. Source rendering and URL normalisation
# --------------------------------------------------------------------- #


class TestSourcesAndRegistryUrls:
    def test_escape_neutralises_table_injection(self):
        from naabcheck.sources import _escape, _escape_url

        evil = "a|b\nc`d [click](https://evil.example) ![x](y)"
        escaped = _escape(evil)
        assert "\n" not in escaped
        assert "\\|" in escaped
        assert "`" not in escaped
        assert "[click]" not in escaped
        assert "](https" not in escaped
        url = _escape_url("https://example.org/a b(c)|d`e\\f")
        assert all(char not in url for char in " ()|`\\")

    def test_rendered_row_has_no_extra_cells(self):
        from naabcheck.registry import SourceRecord
        from naabcheck.sources import build_source_markdown

        source = SourceRecord(
            source_id="SRC-EVIL",
            name="Evil | [x](https://evil.example)",
            current_version="1|2",
            publication_date="2026-01-01",
            verification_date="2026-01-01",
            status="stable",
            canonical_url="https://example.org/a(b)",
            license="CC|BY",
            notes="",
        )
        markdown = build_source_markdown([source])
        row = next(line for line in markdown.splitlines() if "Evil" in line)
        # Six columns => seven unescaped pipe delimiters.
        assert len(re.findall(r"(?<!\\)\|", row)) == 7
        assert "[x](https://evil.example)" not in row

    def test_notes_urls_do_not_whitelist(self):
        from naabcheck.registry import SourceRecord, registered_urls

        source = SourceRecord(
            source_id="SRC-ONE",
            name="One",
            current_version="1",
            publication_date="2026-01-01",
            verification_date="2026-01-01",
            status="stable",
            canonical_url="https://example.org/spec",
            license="X",
            notes="see also https://evil.example/other for details",
        )
        urls = registered_urls([source])
        assert "https://example.org/spec" in urls
        assert "https://evil.example/other" not in urls

    def test_normalize_url_userinfo_and_backslash(self):
        from naabcheck.registry import normalize_url

        assert normalize_url("https://user:pass@example.org/a/") == (
            "https://user:pass@example.org/a"
        )
        assert normalize_url("https://user@example.org/") != normalize_url(
            "https://example.org/"
        )
        # Browser resolution: backslash ends the authority.
        assert normalize_url("https://example.org\\@evil.example/") == (
            "https://example.org/@evil.example"
        )
        assert normalize_url("https://example.org\\path") == (
            "https://example.org/path"
        )


# --------------------------------------------------------------------- #
# 8. Heading anchors vs Python-Markdown
# --------------------------------------------------------------------- #


class TestAnchors:
    @pytest.mark.parametrize(
        "heading",
        [
            "Plain Heading",
            "![Alt Text](img.png) Heading",
            "![Alt Text](img.png)",
            "Heading {.class #custom-id}",
            "Heading {#custom-id .class}",
            "Heading {.class}",
            "Tab\tHere",
            "Non\u00a0Breaking Space",
            "API & Web Services",
        ],
    )
    def test_mkdocs_anchor_matches_python_markdown(self, heading):
        markdown = pytest.importorskip("markdown")
        from naabcheck.anchors import mkdocs_anchor

        html = markdown.markdown(
            f"# {heading}", extensions=["toc", "attr_list"]
        )
        match = re.search(r'id="([^"]*)"', html)
        assert match is not None
        assert mkdocs_anchor(heading) == match.group(1)

    def test_duplicate_custom_ids_stay_duplicate(self):
        markdown = pytest.importorskip("markdown")
        from naabcheck.anchors import mkdocs_anchor

        html = markdown.markdown(
            "# A {#dup}\n\n# B {#dup}", extensions=["toc", "attr_list"]
        )
        assert html.count('id="dup"') == 2
        seen: set[str] = set()
        assert mkdocs_anchor("A {#dup}", seen) == "dup"
        assert mkdocs_anchor("B {#dup}", seen) == "dup"
        # A later natural slug colliding with the custom id suffixes.
        assert mkdocs_anchor("Dup", seen) == "dup_1"

    def test_github_anchor_tab_and_nbsp_become_separators(self):
        from naabcheck.anchors import github_anchor

        assert github_anchor("Tab\tHere") == "tab-here"
        assert github_anchor("Non\u00a0Breaking") == "non-breaking"
