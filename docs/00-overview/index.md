# Overview

**NaaB Security Checklist** is an open-source, research-backed collection of cybersecurity
checklists designed for real assessment work: every control states a testable requirement,
how to verify it, what a successful result looks like, what evidence to collect, how to
remediate a failure, and which authoritative standard it comes from.

This page explains how the project is organised, how a control is structured, and how to use
the checklists.

## Contents

- [What this project is](#what-this-project-is)
- [Scope of the knowledge base](#scope-of-the-knowledge-base)
- [The four-axis assessment model](#the-four-axis-assessment-model)
- [Control priorities](#control-priorities)
- [Assessment statuses](#assessment-statuses)
- [Control identifier scheme](#control-identifier-scheme)
- [Checklist and control lifecycle](#checklist-and-control-lifecycle)
- [Identifier taxonomy](#identifier-taxonomy)
- [How to use a checklist](#how-to-use-a-checklist)
- [How to read a control](#how-to-read-a-control)
- [Verification safety](#verification-safety)
- [Source policy and licensing](#source-policy-and-licensing)
- [Repository layout](#repository-layout)
- [Profiles and mappings](#profiles-and-mappings)
- [Validation and CI](#validation-and-ci)
- [Related documents](#related-documents)

## What this project is

A **security knowledge base** with three properties that are unusual for checklist
collections:

1. **Controls are verifiable.** Every control describes a specific, observable condition and
   gives the procedure to test it. "Ensure the firewall is secure" is not a control; "every
   inbound rule from the internet is explicitly denied by default, and each permitted rule
   names its source, destination, protocol, port and business justification" is.
2. **Claims are traceable.** Every control cites the source that gave rise to it — with the
   version, the section or requirement identifier, and a URL. ASVS requirement identifiers are
   checked mechanically against the authoritative requirement list on every build, so an
   invented identifier cannot survive.
3. **Boundaries are respected.** External standards are referenced, not copied. CIS material
   is referenced by identifier only. Where a control states this project's interpretation
   rather than a standard's requirement, it says so.

## Scope of the knowledge base

Twenty security domains, each with an index page that states its scope, the checklists
planned for it, the standards it draws on, and its honest development status.

| # | Domain | Status |
|---|---|---|
| 01 | [Governance, Risk & Compliance](../01-governance-risk/index.md) | Draft |
| 02 | [Network Security](../02-network-security/index.md) | Draft |
| 03 | [Server & OS Security](../03-server-os-security/index.md) | Draft |
| 04 | [Web Application Security](../04-web-application-security/index.md) | Draft |
| 05 | [API & Web Services Security](../05-api-web-services-security/index.md) | Draft |
| 06 | [Database Security](../06-database-security/index.md) | Draft |
| 07 | [Cloud Security](../07-cloud-security/index.md) | Draft |
| 08 | [Container & Orchestration Security](../08-container-orchestration-security/index.md) | Draft |
| 09 | [DevSecOps & Software Development Security](../09-devsecops-security/index.md) | Draft |
| 10 | [Identity & Access Management](../10-identity-access-security/index.md) | Draft |
| 11 | [Data Protection & Privacy](../11-data-privacy-security/index.md) | Draft |
| 12 | [Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Draft |
| 13 | [Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Draft |
| 14 | [Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) | Draft |
| 15 | [Incident Response](../15-incident-response/index.md) | Draft |
| 16 | [Email, DNS & Domain Security](../16-email-dns-domain-security/index.md) | Draft |
| 17 | [Endpoint Security](../17-endpoint-security/index.md) | Draft |
| 18 | [Mobile Security](../18-mobile-security/index.md) | Draft |
| 19 | [Physical Security](../19-physical-security/index.md) | Draft |
| 20 | [Artificial Intelligence Security](../20-ai-security/index.md) | Draft |

**Development status values**

| Status | Meaning |
|---|---|
| `Planned` | The checklist is scoped and identified, but no content has been authored yet. |
| `Researching` | The source material for the checklist is being gathered and verified. |
| `In Progress` | Content is being authored; the checklist is not yet published. |
| `Draft` | Content exists in full, but has not completed review. |
| `Review` | Content is complete and is in technical review (`Review State: Technical Review`; see the lifecycle pairing below). |
| `Published` | Content is complete, reviewed and validated. |

No checklist document is created until its content is real. An empty file is never used to
make a domain look complete.

## The four-axis assessment model

Four things are described in a checklist, and this project keeps them strictly separate.
Conflating them is the most common source of ambiguity in security reporting.

| Axis | Where it appears | Values |
|---|---|---|
| **Priority** | Control metadata | `Required`, `Recommended`, `Advanced` |
| **Risk** | Control metadata (free text) | The consequence of not meeting the requirement |
| **Applicability** | Control metadata (free text) | The conditions under which the control binds |
| **Assessment status** | Assessment record | `PASS`, `FAIL`, `PARTIAL`, `NOT-TESTED`, `N/A` |

A `Recommended` control may still `FAIL` and be a genuine finding. A `Required` control may
be `N/A` with a written justification. A control may have a serious risk and still be
`Advanced`. These axes never substitute for one another.

## Control priorities

| Priority | Meaning |
|---|---|
| `Required` | The control must be implemented for the system to be considered secure within the stated scope. Its absence is a finding regardless of compensating controls. |
| `Recommended` | Strongly expected. Absence requires a documented exception. |
| `Advanced` | Maturity, defence-in-depth or threat-hardening controls. Absence is not a finding on its own, but is relevant to a higher threat model. |

Priority is an **implementation expectation**. It is not a severity, not a risk rating and
not an assessment result.

## Assessment statuses

| Status | Meaning |
|---|---|
| `PASS` | The requirement is implemented and was verified. |
| `FAIL` | The requirement is not satisfied. |
| `PARTIAL` | The requirement is partially satisfied. |
| `NOT-TESTED` | The requirement has not been assessed. |
| `N/A` | The requirement does not apply. **A written justification is mandatory.** |

`N/A` is a decision that must be argued, not a default. An assessor who cannot explain why
a control does not apply has not finished the assessment.

## Control identifier scheme

```text
<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>
```

| Element | Rule |
|---|---|
| `DOMAIN-CODE` | Two to five uppercase letters mapped to exactly one domain directory. Domain 03 is subdivided into `SRV`, `LNX` and `WND`. |
| `TOPIC-CODE` | Two to fifteen uppercase letters or digits for the subject. Vendor-specific subjects use the vendor, for example `DB-MYSQL-001` and `CLD-AWS-001`. The original two-to-five rule was expanded during Phase 2 and Domain 04 for identifiers such as `NET-WIRELESS`, `DB-ENCTRANSIT`, and `WEB-AUTHRECOVERY`. |
| `NNN` | Three digits, monotonically increasing within the topic code (`<DOMAIN-CODE>-<TOPIC-CODE>`), **never reused**. |

Identifiers are **append-only**: a retired control is marked `Retired` in
[`references/control-registry.csv`](../references/control-registry.csv) and points to its
successor. A renamed control keeps its identifier. A materially different requirement gets a
new identifier. The four distinct kinds of identifier in this repository are set out in
[Identifier taxonomy](#identifier-taxonomy) below.

This design is what makes one vendor's configuration guidance impossible to mistake for
another's: a MySQL control is `DB-MYSQL-*` and a PostgreSQL control is `DB-PGSQL-*`, and
neither ever appears in the other's checklist.

## Checklist and control lifecycle

The release state of a **document** and the lifecycle state of a **control** are
different questions, and the repository keeps them apart.

### The document

A checklist declares two fields:

| Field | Question it answers | Values |
|---|---|---|
| `Status` | Has the document been released? | `Draft`, `Review`, `Published`, `Retired` |
| `Review State` | How far through authoring and review has it reached? | `Authoring In Progress`, `Authoring Complete`, `Technical Review`, `Published` |

The two fields are paired, and the pairing is enforced by the validator:

| `Status` | `Review State` | Meaning |
|---|---|---|
| `Draft` | `Authoring In Progress` | The content is still being written. |
| `Draft` | `Authoring Complete` | The content is complete and passes every automated gate. It has not been submitted for independent technical review, and it is not released. |
| `Review` | `Technical Review` | The document is with a reviewer. Findings may be open. |
| `Published` | `Published` | The independent technical review is complete, its findings are closed, and the document is released. |

**Passing the automated validation does not promote a checklist.** The validator
establishes that a document is internally consistent, that its control identifiers
are registered, that its references resolve and that its links are valid. It cannot
establish that the technical content is correct. Only a human technical review can do
that, and only a reviewed document moves to `Published`.

### The control

Each row of the append-only
[control registry](../references/control-registry.csv) carries the lifecycle state of
that control:

| Registry state | Meaning |
|---|---|
| `Reserved` | The identifier has been allocated in advance. No control is written yet. The identifier must not be reused for anything else. |
| `Draft` | The control is written and registered, but the checklist that defines it has not passed its independent technical review. |
| `Published` | The control has passed its independent technical review and is released with its checklist. |
| `Retired` | The control has been withdrawn. The identifier is permanently unavailable and its successor is recorded. |

A control's registry state follows the checklist that defines it: a control in a
checklist at `Authoring Complete` is registered as `Draft`, and it becomes `Published`
only when the checklist is released. The registry tool enforces this correspondence, so
a control cannot be represented as published before its document has been reviewed.

### The identifier policy

Identifiers are **append-only**. A published identifier is never reused for a
different requirement and never reassigned. A reserved identifier is claimed in
advance so that it cannot be taken by something else; when the control that fulfils it
is authored, the reservation is promoted in place and the row keeps its position and
its history.

## Identifier taxonomy

Four different kinds of identifier appear in this repository. They are deliberately
distinct, and confusing them is a common source of error in assessment records.

| Concept | Form | Example | Where it lives | Lifecycle |
|---|---|---|---|---|
| **Checklist document identifier** | `DOMAIN-TOPIC` | `NET-FW` | The `Checklist ID` field of a checklist's metadata block, and the "Planned Checklists" table of a domain index | Stable for the life of the checklist. Renaming a checklist keeps its identifier. |
| **Security control identifier** | `DOMAIN-TOPIC-NNN` | `NET-FW-001` | The level-three heading of a control inside a checklist | Append-only. Never reused, never reassigned. |
| **Reserved control identifier** | `DOMAIN-TOPIC-NNN` | `NET-FW-001` | `references/control-registry.csv` with status `Reserved` | An identifier that has been claimed but whose control is not yet published. |
| **Planned checklist topic** | A row in a domain index | "Firewall Security" → `NET-FW` | The "Planned Checklists" table of a domain index | A statement of intent. It is not a published document and it contains no controls. |

### How they relate

1. A **planned checklist topic** is a promise that a checklist with a given **document
   identifier** will exist. It contains no controls.
2. A **checklist document** is published with its **document identifier** and contains
   security controls.
3. Each **control** inside it receives a **control identifier**.
4. A control identifier is added to the **control registry** when the control is authored.
   While a control is planned but not yet written, its identifier may be **reserved** so
   that a later author does not reuse it for something else.

### Why reservation matters

Identifiers cited in documentation or reserved ahead of domain authoring are recorded as
**reservations** so no unrelated requirement can claim an identifier readers have already
seen associated with a specific topic. All twenty domains (`01`–`20`) were authored under this
scheme, promoting every earlier reservation (such as `NET-FW-001`, `LNX-SSH-001`,
`WEB-AUTH-001`, `DB-ACCESS-001`, `CLD-AWS-001`, `CTR-IMAGE-001`, and `IAM-MFA-001`).
No identifier currently remains `Reserved`.

### The append-only rule

A control identifier, once published, is **never** reused for an unrelated requirement and
is **never** reassigned. If a control is withdrawn, its registry row changes to `Retired`
and records the `successor_id`. The identifier is then permanently unavailable. Renaming a
control keeps its identifier; a materially different requirement receives a new one.

The registry is validated on every build: a control defined in a document but absent from
the registry is an error, and a registry row marked `Published` with no defining document is
an error.

## How to use a checklist

1. **Start from the domain index.** Choose the domain that matches the system under
   assessment. A production server usually involves domains 02, 03, 06 and 12 at minimum.
2. **Or start from a profile.** The [profiles](../profiles/index.md) section assembles
   controls from multiple domains for a specific environment — a production Linux server, a
   Kubernetes cluster, an internet-facing web application — and references the original
   control identifiers rather than repeating them.
3. **Verify, do not assume.** Each control's *Verification Procedure* states the exact steps
   and the privilege level required.
4. **Record the result.** The *Assessment Summary* section provides the recording template
   and the summary counts.
5. **Write the findings.** Use the
   `templates/assessment-report-template.md` and, where a
   finding is accepted rather than fixed, the
   `templates/risk-acceptance-template.md`.

**Evidence redaction.** Evidence must never contain live secrets: redact or hash
session values, tokens, credentials, private keys and other secret material before
recording it (record header/attribute names and configuration shape, not the secret
values), and store the collected evidence securely with access limited to those who
need it for the assessment.

## How to read a control

Every control has the same eleven fields:

| Field | What it tells you |
|---|---|
| **Requirement** | The testable condition that must hold. |
| **Security Objective** | The security outcome the requirement produces. |
| **Risk** | What happens if the requirement is not met. |
| **Applicability** | When the control binds. Names the platform, version or context when the requirement is conditional. |
| **Priority** | `Required`, `Recommended` or `Advanced`. |
| **Verification Type** | `Manual`, `Automated` or `Hybrid`. |
| **Verification Procedure** | The exact steps, including the privilege level and the expected output shape. |
| **Expected Result** | The observable pass condition. |
| **Evidence** | The artefact to collect and where to store it. |
| **Remediation** | How to correct a failure, with prerequisites and fix validation. |
| **References** | The source, version, exact section or requirement identifier, and URL. |

## Verification safety

Security testing must be authorised. The project applies this consistently:

- **Passive verification** — read-only inspection of configuration, logs, settings and
  artefacts. Safe to perform at any time on a system you are authorised to assess.
- **Active verification** — generating traffic, sending payloads, attempting authentication,
  or exercising error paths. Requires explicit written authorisation, a defined scope, and
  a stated test window where the check could affect availability.
- **Disruptive verification** — checks that could interrupt service or change state. These
  are marked explicitly, and a safe read-only alternative is given wherever one exists.

Where a control's verification is active, the procedure states the authorisation requirement
in the checklist's *Prerequisites* and again in the control body. Where a control risks
locking an administrator out of a host, the required order of operations and the rollback
procedure are stated.

## Source policy and licensing

This project references authoritative material and does not reproduce it.

- **Standards** are cited by identifier, version, section and URL. OWASP ASVS requirement
  identifiers are verified mechanically against the authoritative requirement list.
- **CIS Controls and CIS Benchmarks** are member-gated. Only identifiers and names are
  referenced. No description, safeguard text, assessment procedure or guidance is reproduced,
  and no derivative content is created from it. A CIS Benchmark citation gives the
  benchmark name and the canonical CIS URL; the verification date is recorded in the
  source registry, not in each citation, and no CIS text is reproduced.
- **Vendor documentation** is cited by page and last-updated date, never redistributed.

Project-authored documentation is licensed **CC BY-SA 4.0**. The Python tooling is licensed
**Apache-2.0**. The single vendored artefact retains its upstream licence. Full details are
in `THIRD_PARTY_NOTICES.md` and
`LICENSE` at the repository root.

## Repository layout

```text
docs/       documentation site source: 20 security domains, the overview,
            the technology profiles, the standards mappings, the reference
            registry and the site assets
templates/  checklist, control, assessment report and risk acceptance templates
scripts/    the Python validator, link checker and build helpers (Apache-2.0)
tests/      automated tests for the tooling (Apache-2.0)
.github/    issue templates, pull request template and CI workflows
```

The repository-root documents — `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
`SECURITY.md`, `CHANGELOG.md`, `LICENSE`, `NOTICE` and `THIRD_PARTY_NOTICES.md` — are
the project's GitHub front door and are not duplicated into the site. `templates/` stays
at the repository root because MkDocs reserves the name `docs/templates/` for theme
template overrides, which would silently exclude the templates from the built site.

## Profiles and mappings

**Profiles** are the practical entry point for most assessments. A profile names a target
environment, lists the domains it draws from, and lists required, recommended and advanced
controls by **referencing their original identifiers**. A profile never restates a control's
text — there is exactly one authoritative statement of each requirement in the repository.

**Mappings** record the relationship between an internal control and an external requirement,
with the relationship typed as `Direct`, `Partial` or `Related`. A mapping is a traceability
record, never a claim of equivalence.

## Validation and CI

Every change is validated automatically. The validator checks control identifier uniqueness
and format, checklist structure, the eleven required control fields, enumeration values,
internal link resolution, control reference resolution, ASVS citation authenticity, source
registry coverage, mapping integrity, filename conventions and placeholder text.

```text
py -3 scripts/validate-checklists.py --strict
py -3 -m pytest tests -q
py -3 scripts/build-nav.py --check
```

The strict validator exits non-zero on any error, and in strict mode a warning also fails
the run. Continuous integration runs it on every push and pull request, alongside Markdown
linting, scheduled external link checking, a documentation site build, and CodeQL analysis of
the Python tooling.

## Related documents

| Document | Purpose |
|---|---|
| [`contributing-checklist.md`](contributing-checklist.md) | How to author a checklist or a control. |
| [`roadmap.md`](roadmap.md) | Development phases and what is in scope for each. |
| [`phase-0-architecture.md`](phase-0-architecture.md) | The approved architecture, research findings and design decisions. |
| `CONTRIBUTING.md` | Contribution process, licensing of contributions and review expectations. |
| `SECURITY.md` | How to report a security issue with this repository. |
| `THIRD_PARTY_NOTICES.md` | Third-party sources, licences and redistribution terms. |
