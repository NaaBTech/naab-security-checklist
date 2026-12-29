# Vendored Third-Party Artefact

## OWASP Application Security Verification Standard 5.0.0 — machine-readable requirement export

| Field | Value |
|---|---|
| **Artefact** | `references/vendor/asvs-5.0.0-requirements.csv` |
| **Source** | OWASP Application Security Verification Standard |
| **Version** | 5.0.0 (stable release) |
| **Publication date** | 30 May 2025 |
| **Downloaded from** | `https://github.com/OWASP/ASVS/raw/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv` (the tagged source file; verified byte-identical by SHA-256 — the generated release asset under tag `v5.0.0_release` differs) |
| **Upstream project** | `https://github.com/OWASP/ASVS` (recorded as text; the registered canonical URL is the upstream documentation below) |
| **Upstream documentation** | <https://asvs.owasp.org/> |
| **Licence** | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) |
| **Licence text** | `LICENSES/CC-BY-SA-4.0.txt` |
| **Upstream licence file** | `LICENSE.md` in the `OWASP/ASVS` repository at tag `v5.0.0` |
| **Retrieved on** | 2026-11-12 |
| **SHA-256 (vendored file)** | `98c8fe911b9edb403af8ee05d3ce8201ecac2659e313b053890a62847cdcf680` |

### Why this file is vendored

The CSV is the **authoritative requirement list** for ASVS 5.0.0. It is vendored (rather than
fetched at validation time) so that:

1. Validation is **deterministic and offline** — CI results do not depend on network availability.
2. Every ASVS requirement identifier cited anywhere in this repository can be **checked
   mechanically** against the real requirement list. An invented identifier such as
   `ASVS v5.0.0-V6.2.99` fails the build instead of silently misdirecting a reader.
3. The specific edition of the standard is pinned. ASVS requirement identifiers are **not
   stable across major versions**; upstream explicitly recommends versioned citation of the
   form `v5.0.0-Vx.y.z`.

### Verification and expected content

The file contains a header row and **345 data rows**:

```text
chapter_id,chapter_name,section_id,section_name,req_id,req_description,L
```

Chapter distribution verified on retrieval:

| Chapter | Name | Requirements |
|---|---|---|
| V1 | Encoding and Sanitization | 30 |
| V2 | Validation and Business Logic | 13 |
| V3 | Web Frontend Security | 31 |
| V4 | API and Web Service | 16 |
| V5 | File Handling | 13 |
| V6 | Authentication | 47 |
| V7 | Session Management | 19 |
| V8 | Authorization | 13 |
| V9 | Self-contained Tokens | 7 |
| V10 | OAuth and OIDC | 36 |
| V11 | Cryptography | 24 |
| V12 | Secure Communication | 12 |
| V13 | Configuration | 21 |
| V14 | Data Protection | 13 |
| V15 | Secure Coding and Architecture | 21 |
| V16 | Security Logging and Error Handling | 17 |
| V17 | WebRTC | 12 |

### Scope of use and redistribution

The vendored file is distributed under its original **CC BY-SA 4.0** terms, which this
repository satisfies by:

- retaining the upstream attribution, source URL and version in this notice;
- shipping the complete CC BY-SA 4.0 licence text in `LICENSES/CC-BY-SA-4.0.txt`;
- **not modifying** the vendored file — it is a byte-for-byte copy of the tagged upstream
  source file named above (the generated release asset differs and must not be substituted);
- linking to the upstream document rather than reproducing its prose in project checklists.

The project-authored checklists in `docs/` are **independent summaries** written against this
requirement list. They are **not** derivative works of the ASVS document text and are not
substituted for it. Readers who need the normative wording must consult the upstream standard.

### Update procedure

To move to a future ASVS edition:

1. Download the new edition's CSV from the tagged source file in `OWASP/ASVS`
   (path pattern `v<version>/5.0/docs_en/…_en.csv`) — not the generated release asset,
   whose bytes differ.
2. Replace this file, rename it to `asvs-<version>-requirements.csv`, and update this notice.
3. Update the `SRC-OWASP-ASVS` row in `references/source-registry.csv`.
4. Update the `ASVS_VERSION` constant in `scripts/naabcheck/model.py` (the vendored
   filename, the release-URL template and every hardcoded reference derive from it).
5. Re-run `py -3 scripts/validate-checklists.py --strict` — every ASVS citation in the
   repository must be re-verified against the new edition before the update is accepted.
