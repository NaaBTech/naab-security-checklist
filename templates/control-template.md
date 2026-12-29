# Control Authoring Template

Use this reference when adding a single control to an existing checklist. The structure is
enforced by `scripts/validate-checklists.py`; a control missing any of the eleven fields fails
validation.

---

## Required fields

Every control heading is a level-three heading inside the `## 5. Security Checklist` section
of a checklist document.

```markdown
### [DOMAIN-TOPIC-NNN] Control Title
```

| Field | Required | Guidance |
|---|---|---|
| **Requirement** | Yes | One testable condition. Split anything that can be verified independently into two controls. |
| **Security Objective** | Yes | The outcome the requirement produces. |
| **Risk** | Yes | The consequence of not meeting the requirement. Describe the outcome, not the vulnerability class. |
| **Applicability** | Yes | When the control binds. Name the platform, version or context when the requirement is conditional. |
| **Priority** | Yes | `Required`, `Recommended` or `Advanced`. This is an implementation expectation — **not** a severity and **not** a risk rating. |
| **Verification Type** | Yes | `Manual`, `Automated` or `Hybrid`. |
| **Verification Procedure** | Yes | Numbered, executable steps. State the required privilege level. |
| **Expected Result** | Yes | The observable pass condition, phrased so two independent assessors agree. |
| **Evidence** | Yes | The artefact to collect and where to store it, with secrets redacted or hashed (see below). |
| **Remediation** | Yes | How to fix a failure, with prerequisites and validation of the fix. |
| **References** | Yes | Source, version, exact section or requirement identifier, URL. |

## Writing rules

### Requirements

- State **what must be true**, not **what to configure** — unless the configuration value is
  itself the requirement, in which case give the value and its dependency.
- Do not write "ensure the firewall is secure". Write the specific condition, its scope, and
  how to observe it.
- One requirement per control. If a control needs an "and", check whether it is really two
  requirements that can be verified separately.
- Do not present a vendor-specific value as a universal rule. Where the value depends on the
  operating system, product version, deployment model or business context, state the
  dependency explicitly.

### Verification procedures

- Give the exact command or the exact configuration location, with the platform it applies to.
- State the required privilege level. A procedure that requires root is not performed as an
  unprivileged user.
- Give the expected output shape so the assessor can distinguish a pass from a tool error.
- Avoid destructive actions by default. If a check would modify state or interrupt service,
  either choose a read-only equivalent or state that it requires a maintenance window.
- Distinguish passive verification from active testing. Passive checks are safe to run at any
  time; active checks are only performed with authorisation.

**Evidence redaction.** Evidence must never contain live secrets: redact or hash
session values, tokens, credentials, private keys and other secret material before
recording it (record header/attribute names and configuration shape, not the secret
values), and store the collected evidence securely with access limited to those who
need it for the assessment.

### Priorities

| Priority | Meaning |
|---|---|
| `Required` | The control must be implemented for the system to be considered secure in this scope. Non-implementation is a finding regardless of compensating controls. |
| `Recommended` | Strongly expected, with a documented exception process. |
| `Advanced` | Maturity, defence-in-depth or threat-hardening controls. Absence is not a finding on its own. |

Priority is **independent** of the risk described in the *Risk* field and independent of the
assessment *Status*.

### References

Use the fixed format so the validator can check it mechanically:

```text
**References:** OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/
**References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AC-2(1) — https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
**References:** IETF RFC 9700 (BCP 240), Section 2.1.1 — https://www.rfc-editor.org/info/rfc9700
```

Rules:

- Always include the **version**. Identifiers are not stable across versions.
- For ASVS, use the comma form `OWASP ASVS v5.0.0, Vx.y.z` (the corpus-majority form,
  as in the examples above). The validator checks the identifier against the vendored
  requirement list and fails on an unknown identifier.
- If the requirement expresses this project's **interpretation** rather than a direct
  requirement of the standard, say so: `**References:** ... — applied as an interpretation;
  the standard does not mandate a specific mechanism.`
- If a control is **not** derived from any standard, say so explicitly and explain the basis.
- CIS Benchmarks are referenced by **benchmark name and canonical URL only**, never as
  a reproduced requirement and with no CIS text copied; the verification date is
  recorded in the source registry, not in each citation:
  `**References:** CIS Benchmarks, Apache HTTP Server — https://www.cisecurity.org/cis-benchmarks`

### Statuses

`PASS`, `FAIL`, `PARTIAL`, `NOT-TESTED`, `N/A` — in that exact spelling. `N/A` requires a
written justification in the assessment record.

---

## Worked example

```markdown
### WEB-EXAMPLE-001 Session Cookies Are Marked Secure and HttpOnly

- **Requirement:** The application sets the `Secure` and `HttpOnly` attributes on every
  session cookie it issues, including cookies created during authentication and any
  application-specific cookies that carry session state.
- **Security Objective:** Session identifiers cannot be read by client-side script and are
  not transmitted over an unencrypted connection.
- **Risk:** A session cookie disclosed to an attacker, or intercepted over plaintext HTTP,
  allows full session hijacking and impersonation of the account holder.
- **Applicability:** Applies to all cookies that carry or influence session state. Does not
  apply to cookies that are strictly non-sensitive, such as a cookie used only for UI
  preference.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate to the application and record the `Set-Cookie` header returned for the
     session cookie, using browser developer tools or an intercepting proxy configured for
     the test environment.
  2. Confirm the response header contains both `Secure` and `HttpOnly` for the session
     cookie and for any additional cookie that carries session state.
  3. Confirm the same attributes are present on the cookie issued by the authentication
     request itself, not only on subsequent requests.
  4. If the application supports non-HTTPS access, confirm the session cookie is not
     transmitted over that path.
- **Expected Result:** Every session-bearing cookie is issued with both `Secure` and
  `HttpOnly` attributes, on the authentication response as well as on subsequent responses.
- **Evidence:** Screenshot or captured header excerpt showing the `Set-Cookie` header
  names and attributes for the authentication response and one subsequent response,
  with cookie values redacted or hashed.
- **Remediation:** Set both attributes in the framework's session configuration. Verify the
  change against the authentication flow and at least one post-authentication request. If
  the application relies on client-side access to a session value, replace that access with a
  server-side endpoint before enabling `HttpOnly`.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/
```
