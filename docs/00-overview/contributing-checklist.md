# Authoring a Checklist or Control

This document is the practical guide for contributing security content. It complements
`CONTRIBUTING.md`, which covers the contribution *process*.

## Before you write

1. **Check the domain index.** The domain index for your target domain lists the planned
   checklist identifiers and their current status. If the checklist exists, you are improving
   it. If it does not, you are proposing a new one.
2. **Verify your sources before writing the control.** The most common defect in a
   security checklist is a confidently stated requirement that does not exist in the cited
   standard. Fetch the source. Confirm the version. Find the exact section.
3. **Pick the smallest unit that is independently verifiable.** If a topic contains two
   requirements that can be tested separately, write two controls.

## Starting from the template

Copy `templates/checklist-template.md` and
`templates/control-template.md`. The templates are
also the specification: the validator enforces their structure, so a checklist that
satisfies the template satisfies the validator.

Place the file in the domain directory with a lowercase, hyphen-separated name:

```text
docs/04-web-application-security/web-session-management.md
```

Add the checklist to the domain index with its identifier and status.

## Choosing the identifier

```text
<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>
```

- `DOMAIN-CODE` must be one of the registered codes: `GRC`, `NET`, `SRV`, `LNX`, `WND`,
  `WEB`, `API`, `DB`, `CLD`, `CTR`, `DEV`, `IAM`, `DPB`, `CRY`, `LOG`, `BDR`, `IR`, `EDM`,
  `END`, `MOB`, `PHY`, `AIS`.
- `TOPIC-CODE` is two to fifteen uppercase letters or digits. Use the vendor name for
  vendor-specific content: `DB-MYSQL-001`, `CLD-AWS-001`. The original bound was expanded
  during Phase 2 and Domain 04 for published identifiers such as `NET-REMOTE`, `NET-WIRELESS`,
  `DB-ENCTRANSIT`, and `WEB-AUTHRECOVERY`.
- `NNN` is the next free three-digit number within the topic code
  (`<DOMAIN-CODE>-<TOPIC-CODE>`), not within the domain as a whole — each topic
  numbers its controls independently. **Never reuse a
  number.** If a control is withdrawn, mark it `Retired` in the registry and leave the
  number unused.
- The checklist identifier is the domain and topic code without the numeric suffix:
  `DB-MYSQL`.

## Writing the requirement

The *Requirement* field states a condition that can be checked. Two rules:

**State the property, not the slogan.**

> Bad: Ensure the firewall is properly configured.
> Good: Every inbound rule from an untrusted network is explicitly denied, and each
> permitted rule names its source, destination, protocol, port and business justification.

**Split independent requirements.**

> Bad: The application validates all user input and escapes all output.
> Good (two controls): One control for input validation. One control for output encoding.
> Each is tested differently, fails differently and is remediated differently.

**State the dependency.** If a value depends on the operating system, product version,
deployment model or business context, say so:

```text
- **Requirement:** The SSH daemon rejects authentication attempts using a public-key
  credential when the account has exceeded `MaxAuthTries` within the `LoginGraceTime`
  window. Applies to OpenSSH 8.4 and later; earlier versions enforce this through
  `MaxSessions` semantics and must be assessed separately.
```

## Writing the verification procedure

The procedure must be executable by someone who has never read the checklist.

**Give the command or the exact location.** State the privilege level. State the platform
and version. State the expected output shape so the assessor can distinguish a pass from a
tool failure.

```text
- **Verification Procedure:**
  1. As root, run `sshd -T` and capture the effective configuration. Requires the
     privileges of the `sshd` service account, or root. Applies to OpenSSH 8.4 and later.
  2. Locate the `MaxAuthTries` line in the output and record the value.
  3. Inspect `sshd_config` and every file included from it with `Include` directives to
     confirm the effective value is not overridden lower in the chain.
  4. Compare the effective value with the local policy threshold and record the result.
```

**Prefer the effective configuration over the file.** A correct `sshd_config` that is
overridden by an included file is a failure. The procedure should read what the daemon
actually runs.

**Avoid destructive actions by default.** If a check would modify state or interrupt
service, choose a read-only equivalent, or state the requirement for a maintenance window
and the rollback procedure.

**Classify the check.** Passive checks are safe at any time. Active checks — sending a
payload, attempting an authentication, generating load — require written authorisation and a
defined scope. Say which one you mean.

## Writing the expected result

Write the pass condition so that two independent assessors would agree.

> Bad: The configuration looks correct.
> Good: Every session-bearing cookie is issued with both the `Secure` and `HttpOnly`
> attributes, on the authentication response as well as on subsequent responses.

## Writing the evidence

Name the artefact, not the category.

> Bad: Screenshots as evidence.
> Good: Captured `Set-Cookie` header excerpt for the authentication response and for one
> subsequent response, showing the `Secure` and `HttpOnly` attributes, stored with the
> assessment record under the reference `ASSESS-YYYY-NNN`.

State where the evidence is retained if the organisation has a defined process, and how long
it is kept.

## Writing the remediation

Remediation must be actionable and must account for the failure mode it introduces.

```text
- **Remediation:** Set both attributes in the framework's session configuration. Verify
  the change against the authentication flow and at least one post-authentication request.
  If the application relies on client-side access to a session value, replace that access
  with a server-side endpoint before enabling `HttpOnly`. Confirm no other consumer depends
  on the cookie being readable by script before applying the change.
```

Where the remediation risks lockout — disabling an administrative account, tightening a
firewall rule, changing a password policy — state the order of operations and the rollback
path.

## Writing the references

Use the fixed format so the validator can check it:

```text
**References:** OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/
**References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AC-2(1) — https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
**References:** IETF RFC 9700 (BCP 240), Section 2.1.1 — https://www.rfc-editor.org/info/rfc9700
```

Rules:

- **Always include the version.** Identifiers are not stable across versions.
- **ASVS uses verified 5.0.0 IDs** in the form `OWASP ASVS v5.0.0, Vx.y.z` (the validator
  also recognises `v5.0.0-Vx.y.z`) and checks every identifier against the vendored list, failing
  on an unknown one.
- **Preserve the strength of the requirement.** If RFC 9700 says `MUST`, the control says
  `MUST`. Do not soften a normative requirement into a recommendation.
- **Mark interpretation explicitly.** If the control expresses this project's reading
  rather than a direct requirement of the standard, say so.
- **CIS is alignment only.**

  ```text
  **References:** Alignment — CIS Benchmark (Apache HTTP Server), verified 2026-11-12 — https://www.cisecurity.org/cis-benchmarks
  ```

## Checklist-level sections

The `## 4. Prerequisites` section must include a **Verification safety** subsection naming
which checks are passive, which are active and which are disruptive, and identifying any
check that must not run against production without a maintenance window.

The `## 6. Assessment Summary` section must reproduce the status definitions and provide the
recording table. The summary template is standardised so that results from different
checklists aggregate into one report.

## The assessment summary section

Use the five allowed statuses exactly: `PASS`, `FAIL`, `PARTIAL`, `NOT-TESTED`, `N/A`.
Do not introduce alternatives such as "OK", "Passed", "Not Applicable" or "Deferred".

The **Summary** metric lines beneath the recording table must agree with the table itself:
per priority, the five counts are the numbers of rows in that priority with each status,
and the total equals the number of controls. In a newly authored checklist every row is
`NOT-TESTED`, so each priority's `NOT-TESTED` count equals its row count — copying the
template's zeroed metric lines into a finished checklist is an error the validator rejects
(`ASSESSMENT-COUNT-MISMATCH`). Every summary row must also carry a non-empty Status cell;
use `NOT-TESTED` until the control is assessed.

`N/A` requires a written justification in the finding or the note column. The justification
must state why the requirement does not bind in the environment assessed.

## Before you open a pull request

Run the validator and the tests:

```text
py -3 scripts/validate-checklists.py --strict
py -3 -m pytest tests -q
```

On Linux, macOS and GitHub Actions use `python3` in place of `py -3`.

Fix every error before pushing. Warnings must be either fixed or explicitly justified in
the pull request description.

## Adding the control to the registry

The registry at [`../references/control-registry.csv`](../references/control-registry.csv) is
append-only and is the project's ledger of identifiers. After authoring a control:

```text
py -3 scripts/build-registry.py --update
```

This appends newly defined controls and never removes a row; its one in-place change
is promoting a `Reserved` row when the reserved control is authored. If the
validator reports a control as missing from the registry, run this command and include the
resulting diff in your pull request.

The registry records the **control's** lifecycle state, which is separate from the
document's release state:

| Registry state | Meaning |
|---|---|
| `Reserved` | The identifier was allocated in advance; no control is written yet. |
| `Draft` | The control is written, but its checklist has not passed independent technical review. |
| `Published` | The control has passed its independent technical review and is released. |
| `Retired` | The control is withdrawn. The identifier is permanently unavailable. |

The tool derives the state from the checklist's `Review State` field, so a control in a
checklist whose authoring is complete but which has not been reviewed is registered as
`Draft`, never as `Published`. When a checklist moves to `Published`, running the tool
again promotes its controls.

## The lifecycle of a checklist

A new checklist declares two fields in its metadata:

```text
- **Status:** Draft
- **Review State:** Authoring Complete
```

`Status` records whether the document has been **released**; `Review State` records
**how far through authoring and review it has reached**. The permitted pairs are:

| `Status` | `Review State` | Meaning |
|---|---|---|
| `Draft` | `Authoring In Progress` | The content is still being written. |
| `Draft` | `Authoring Complete` | The content is complete and passes the automated gate; it awaits independent technical review. |
| `Review` | `Technical Review` | The document is with a reviewer; findings may be open. |
| `Published` | `Published` | The review is complete, its findings are closed, and the document is released. |

**Passing the automated validation does not promote a checklist.** The validator
establishes that the document is internally consistent and that its identifiers and
references resolve. It cannot establish that the technical content is correct. A
checklist moves to `Review` when a technical reviewer picks it up, and to `Published`
only when that review is complete.

## Review checklist

A reviewer checks, in this order:

1. **Accuracy** — is every factual claim about the cited source correct, at the cited
   version?
2. **Verifiability** — can an assessor who has never read the checklist execute the
   procedure and reach an unambiguous result?
3. **Traceability** — does the reference point to a specific, existing requirement?
4. **Safety** — is the authorisation requirement stated where the check is active?
5. **Remediation quality** — does the remedy address the failure without introducing a
   new one?
6. **Non-duplication** — is this requirement stated elsewhere in the repository? If so, it
   belongs in a profile by reference, not as a new control.
7. **Traceability of the identifier** — does the identifier stay with the requirement if the
   wording changes?
