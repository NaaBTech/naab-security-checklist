# Security Policy

## Scope

This document covers **security issues in this repository** — that is, in the content, the
tooling, the documentation site or the CI configuration of NaaB Security Checklist itself.

It does **not** cover security issues in the systems that these checklists assess. For
those, use your organisation's normal vulnerability disclosure process. Reporting a
vulnerability you found in a third-party product to this project would be a mistake; report
it to the vendor or to the relevant CERT or coordinator.

## What counts as a security issue in this repository

| Issue | Examples |
|---|---|
| **Incorrect security guidance** | A control that recommends an insecure configuration; a verification procedure that gives a false pass; a citation that attributes a requirement to a standard that does not contain it. |
| **A validation bypass** | A way to make `scripts/validate-checklists.py` report success on content that violates the project's rules — for example causing a duplicate control identifier or an invalid priority value to pass. |
| **A link or reference injection** | A reference or profile that directs a reader to an attacker-controlled destination in a way that presents it as an authoritative source. |
| **A CI integrity problem** | A workflow that could execute untrusted pull request content with write permissions or access to secrets. |
| **A secrets exposure** | A credential, token or private key committed to the repository. |
| **An unsafe verification procedure** | A check whose instructions would cause disruption or damage if run as written, without a clear warning. |

## What does *not* count

- **Non-security questions:** Use
  [GitHub Discussions](https://github.com/NaaBTech/naab-security-checklist/discussions) or
  open an issue using the matching template in [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/).
- Disagreement with the technical content, or a belief that a control is not strict enough.
  These are content improvements — open a pull request or an issue using the
  **Incorrect Security Recommendation** template.
- A finding that depends on a spelling or formatting preference.
- A report about a control that is merely inconvenient or expensive to implement.
- A vulnerability in a third-party project that this repository merely references.

## Reporting a vulnerability

**Please do not open a public issue for a security problem in this repository.**

Use the private reporting channel for this project:

1. Open a private GitHub Security Advisory directly at
   [Report a vulnerability](https://github.com/NaaBTech/naab-security-checklist/security/advisories/new)
   (accessible from the repository's
   [Security tab](https://github.com/NaaBTech/naab-security-checklist/security)), or
2. If that channel is unavailable, email
   [security@naabtech.ir](mailto:security@naabtech.ir) with the subject line
   `Security report — naab-security-checklist` (avoid putting sensitive detail in
   the subject line), or open a regular issue via
   [GitHub Issues](https://github.com/NaaBTech/naab-security-checklist/issues/new) that
   contains **no technical detail**, title it `security-report`, and ask a maintainer for
   a private contact method.

A report should include:

| Field | Description |
|---|---|
| **Summary** | What the issue is, in one or two sentences. |
| **Affected component** | The file or document, with a path and, where relevant, a control identifier. |
| **Impact** | What an attacker, a reader or a contributor could achieve as a result. For a content issue, what wrong decision a reader could make. |
| **Reproduction** | How to demonstrate the issue. For a validator bypass, the exact input that produces the wrong result. |
| **Suggested remediation** | If you have one. |
| **Disclosure preference** | Whether you want to be credited in the fix, and any deadline you have in mind. |

Please do not include third-party credentials or live exploit code in a report. A proof of
concept against the repository's own tooling is welcome; a working exploit against a
production system is not, and belongs with that system's owner.

## What to expect

| Stage | What happens |
|---|---|
| Acknowledgement | Best-effort target of 7 days for a complete report (no binding SLA). |
| Triage | Best-effort target of 14 days (no binding SLA): the report is confirmed, categorised as a security issue or redirected to a normal content issue, and you are told which. |
| Fix | A pull request is prepared with a regression test where the issue is in the tooling. If the issue is in content, the affected control is corrected and the reference is re-verified. |
| Disclosure | You are notified when the fix is merged. If you requested a credit, it appears in the changelog entry. |

Maintainers will coordinate any public disclosure with you. Please give maintainers a
reasonable opportunity to publish a fix before disclosing publicly.

## Security-relevant design properties of this repository

These are the properties a maintainer should preserve. If a change appears to break one,
raise it before merging.

| Property | Why it exists | How it is enforced |
|---|---|---|
| **ASVS citations are authentic** | An invented requirement identifier sends a reader to a control that does not exist, or attributes a wrong requirement to the standard. | Every `OWASP ASVS v5.0.0, Vx.y.z` citation is checked against the vendored requirement list. |
| **Control identifiers are unique and never reused** | A reused identifier silently changes the meaning of every mapping, profile and assessment record that references it. | Global uniqueness check plus an append-only registry validated in CI. |
| **CI does not execute untrusted pull request code with write permissions** | A pull request can contain anything, including a workflow modification. | Workflows use `contents: read` by default; the Pages deploy job runs only on `main`; no pull-request code executes with write permissions (the `pull_request_target` labeler and first-interaction workflows use the `GITHUB_TOKEN` without checking out pull-request code); third-party actions are pinned to commit SHAs. |
| **External references are registered** | An unregistered URL is a reference that nobody has verified, pointing somewhere outside the audited source set. | The source registry records the canonical URL, version, status and licence for every source; unregistered URLs are reported. |
| **Third-party material is not redistributed** | CIS Controls and CIS Benchmarks are member-gated; redistributing their content would breach their terms. | The validator reports any external URL to a member-gated source in checklist content, and review enforces the identifiers-only rule. |
| **Verification procedures are safe to run** | A checklist whose procedure disrupts a production system without warning causes harm even when the guidance is correct. | Checklists state the authorisation requirement; destructive procedures state a maintenance window and a rollback path. |
| **No real credentials in the repository** | A committed credential is a live incident for whoever owns it. | Review and the secrets-scanning workflow in the development pipeline. |

## Security of the tooling

The Python tooling under `scripts/` and `tests/` is licensed under the Apache License 2.0
and is analysed by CodeQL on every push, pull request, and schedule, alongside secret
scanning, push protection, Trivy, `actionlint`, `pip-audit`, and OpenSSF Scorecard
configured in [`.github/workflows/`](.github/workflows/). The validator runs on every push
and pull request with no secrets and with read-only repository permissions.

If you believe you have found a vulnerability in the tooling, report it as described above
and include the exact input that produces the incorrect behaviour.

## Security of the documentation site

The site is built by MkDocs from the Markdown in this repository and deployed with GitHub
Pages. It contains no user input and no server-side logic. The principal risk is that
untrusted content reaches a published page — which is why the validator rejects
placeholder text, unregistered external references, and broken internal links, and why
issue and pull request templates require the author to declare the sources behind a change.

## Acknowledgements

Thank you to the researchers and practitioners who report issues in the content. A report
that identifies an incorrect control prevents a reader from making a wrong decision, and
that is the most valuable contribution a reader can make.
