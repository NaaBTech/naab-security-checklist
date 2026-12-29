# Contributing to NaaB Security Checklist

Thank you for considering a contribution. This project depends on people with deep,
practical knowledge of specific security domains, and the quality bar is high on purpose.
This document explains the process, what is expected of a contribution, and how reviews
work.

## Code of conduct

By participating you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).

## What to contribute

| Contribution type | Where |
|---|---|
| A new checklist | A domain index, by agreement with the maintainers (all 20 domains are authored) |
| A new control in an existing checklist | Any existing checklist (all are currently `Draft` / `Authoring Complete`) |
| A correction to an existing control | Any existing checklist |
| An updated reference or version | [`docs/references/source-registry.csv`](docs/references/source-registry.csv) |
| A tooling improvement | [`scripts/`](scripts/), [`tests/`](tests/) |
| A profile | [`docs/profiles/`](docs/profiles/) |
| A standards mapping | [`docs/mappings/`](docs/mappings/) |
| A translation | Not currently planned: the site is English-only and has no locale/i18n configuration; a translation would first need an explicit i18n decision in `mkdocs.yml` |

**Corrections are as valuable as new content.** A published control that cites a superseded
version or an inaccurate requirement is actively harmful, and fixing it is a high-impact
contribution.

## The contribution process

1. **Open an issue or discussion first** for anything beyond a trivial typo fix. Use
   [GitHub Discussions](https://github.com/NaaBTech/naab-security-checklist/discussions) for
   open-ended questions or the matching issue template. This avoids duplicated effort and
   lets the design decision be discussed before the work is done.
2. **Claim the work.** Say which domain and checklist you intend to work on, so two
   contributors do not write the same content.
3. **Verify your sources before writing.** Fetch the cited standard. Confirm the version.
   Find the exact section or requirement identifier. This is the step most often skipped
   and most often the source of defects.
4. **Author the content** using the templates and the authoring guide.
5. **Run the validator and the tests.** Both must pass. Prerequisites: Python 3.11+
   (the floor is set by mkdocs-material 9.8.2, which requires >=3.11)
   with `pip install --require-hashes -r requirements-dev.lock` (or
   `pip install -r requirements-dev.txt` for local development), and — only for the Markdown
   lint gate (`scripts/check-markdown.py`) — Node.js/`npx`, which fetches the pinned
   `markdownlint-cli2` version at run time (CI uses the equivalent pinned GitHub
   Action; keep the two pins in step when bumping either).
6. **Open a pull request** using the pull request template. Complete every field.
7. **Respond to review.** Technical review focuses on accuracy, verifiability and safety.

## Authoring standards

Read [`docs/00-overview/contributing-checklist.md`](docs/00-overview/contributing-checklist.md)
before authoring. It covers the control template, the identifier scheme, how to write a
requirement that can actually be verified, how to write a safe verification procedure, and
the reference format.

The short version:

- **One control, one independently verifiable requirement.** If a control needs an "and",
  it is probably two controls.
- **State the dependency.** Platform, version, deployment model and business context.
- **Give the exact command or location**, the privilege level and the expected output shape.
- **Never include a real credential, token or key** in any procedure or example.
- **Classify the check** as passive, active or disruptive, and state the authorisation
  requirement where it is active.
- **Preserve the normative strength** of the cited requirement.
- **Never duplicate a control.** Cross-reference the original identifier instead.

## Control identifiers

```text
<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>
```

- The 22 registered domain codes are: `GRC`, `NET`, `SRV`, `LNX`, `WND`, `WEB`, `API`,
  `DB`, `CLD`, `CTR`, `DEV`, `IAM`, `DPB`, `CRY`, `LOG`, `BDR`, `IR`, `EDM`, `END`, `MOB`,
  `PHY`, `AIS`.
- The next free three-digit number within the topic code (`<DOMAIN-CODE>-<TOPIC-CODE>`),
  not within the domain as a whole — each topic numbers its controls independently.
- **Identifiers are never reused.** A retired control keeps its number and is marked
  `Retired` in the registry.

After adding a control, append it to the registry:

```text
py -3 scripts/build-registry.py --update
```

The command is append-only: it appends newly defined controls and never removes a
row. The one in-place change it makes is promoting a `Reserved` row to its defined
state when the reserved control is authored. Include the resulting diff in your
pull request.

## Third-party material

This project references authoritative sources; it does not reproduce them.

- **Do not copy text from a standard** into a checklist. Summarise the requirement
  independently and cite the source, version and section.
- **Do not reproduce CIS Controls or CIS Benchmark content.** These are member-gated.
  Reference identifiers and names only. Never create derivative content from them.
- **Do not redistribute vendor documentation.**
- **Do not add third-party files to the repository** without discussing it first. The one
  vendored artefact — the OWASP ASVS 5.0.0 requirement export — was added under its
  upstream CC BY-SA 4.0 licence with the attribution recorded in
  [`docs/references/vendor/README.md`](docs/references/vendor/README.md).

If you believe a control can be expressed more clearly by quoting a short, specific
requirement, raise it in an issue before writing it. The default is paraphrase plus
precise citation.

## Licensing of contributions

By opening a pull request you agree that:

- Contributions to `docs/` (including `docs/profiles/`, `docs/mappings/` and
  `docs/references/`), to `templates/`, and to the repository-root documentation are
  licensed under **CC BY-SA 4.0**.
- Contributions to `scripts/` and `tests/`, and to project configuration and CI
  artefacts (`.github/`, `mkdocs.yml`, `requirements-dev.txt`,
  `requirements-audit.txt`, `requirements-dev.lock`, `requirements-audit.lock`,
  `pytest.ini` and the listed dotfiles), are licensed under the **Apache License 2.0**.
- Exception: `docs/references/vendor/` is not project-authored content. It holds the
  vendored OWASP ASVS 5.0.0 requirement export under its upstream **CC BY-SA 4.0**
  terms, unmodified; do not contribute edits there except through the documented
  vendor update procedure.
- You have the right to license the contribution, and you have clearly identified any
  third-party material in it with its licence.
- If your contribution is derived from third-party material, you have identified it and
  confirmed the licence permits redistribution and adaptation under the licence you are
  assigning.

Do not add content licensed under a non-commercial, share-alike-with-extra-restrictions,
or no-derivatives licence, because it cannot be integrated into this project.

## Validation before you push

```text
py -3 -m pip install -r requirements-dev.txt
py -3 scripts/validate-checklists.py --strict
py -3 -m pytest tests -q
py -3 scripts/build-registry.py --check
py -3 scripts/build-nav.py --check
py -3 scripts/check-workflows.py
py -3 scripts/check-links.py
py -3 -m mkdocs build --strict
```

On Linux, macOS and GitHub Actions use `python3` in place of `py -3`.

All of these must pass (the same gates CI runs — see `AGENTS.md`). Fix every error. If a
warning cannot be fixed, explain it in the pull request description. Markdown linting
(`py -3 scripts/check-markdown.py`) is also part of CI and should be run locally when you
edit Markdown.

## What a reviewer checks

1. **Accuracy** — is every factual claim about the cited source correct, at the cited
   version? Has the source actually been opened?
2. **Verifiability** — can an assessor who has never read the checklist execute the
   procedure and reach an unambiguous result?
3. **Traceability** — does each reference point to a specific, existing requirement?
4. **Safety** — is the authorisation requirement stated wherever the check is active? Is a
   destructive action avoided or clearly flagged?
5. **Remediation quality** — does the remedy address the failure without introducing a
   new one? Is the rollback path stated where lockout is possible?
6. **Non-duplication** — is the requirement already stated elsewhere in the repository?
7. **Identifier hygiene** — will the identifier stay with this requirement if the wording
   changes?

Reviews are about the content, not the contributor. A review comment means the content
needs to be more precise, not that you did it wrong.

## Reporting a problem instead of fixing it

If you find an error but cannot fix it confidently — particularly in a control whose
verification you have not performed — open an issue using the **Incorrect Security
Recommendation** or **Outdated Reference** template. A partial fix with an unverified
procedure is worse than an accurate report of the problem.

## Adding a source to the registry

1. Fetch the source from its publisher and confirm the current version.
2. Record the version, publication date, the date you verified it, its lifecycle status,
   its canonical URL and its licence.
3. Note whether the source is `stable`, `draft`, `archived`, `deprecated`, `obsolete` or
   `under-review`. A source under review is still citable, but the reference line must say
   so.
4. Use the canonical URL. If a page has a versioned form, cite the versioned form.

## Code of conduct expectations

Behaviour expectations and how to report a concern are in
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

## Security issues

Do not report a security defect in this repository's content as a public issue. Follow
[`SECURITY.md`](SECURITY.md).

## Licensing questions

The split licence model is documented in [`LICENSE`](LICENSE), with full texts in
[`LICENSES/`](LICENSES/) and third-party attribution in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). If you are unsure whether a
contribution can be licensed, ask in an issue **before** writing it.
