# File Upload Security

## Metadata

- **Checklist ID:** WEB-FILEUPLOAD
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that accept user-supplied file uploads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

File uploads are a direct channel from an untrusted client into the server's data
store, and frequently into the server's execution context. An upload endpoint that
trusts the file name, the client-provided MIME type or the file extension is
trusting the attacker's own description of the payload. The same endpoint that
accepts a JPEG can be used to deliver a PHP web shell, a polyglot that passes
type checks, or an archive that expands into a path traversal.

This checklist states the requirements that every upload feature must satisfy
before it is reachable: the size and count of files a single user may submit, the
verification that the file's content matches its declared type, the validation of
the extension, the inspection of the content, the handling of the file name, the
isolation of the storage location, the scanning of the content, and the
authorisation of the act of uploading. The requirements are drawn from OWASP ASVS
V5 File Handling and V14 Data Protection, with OWASP Top 10:2025 categories A01,
A03, A04 and A08 providing the risk framing.

## 2. Scope

**In scope**

- Every endpoint that accepts a file from an untrusted client, whether the file
  is a single part or a member of an archive
- The validation, inspection, naming, storage and scanning of the uploaded file
- The authorisation of the upload act itself
- The documentation of the permitted file types, extensions and sizes

**Out of scope**

- The storage and download of files after the upload is complete — see
  [File Storage, Download and Temporary File Security](web-file-storage-download.md)
- Path traversal against the file system — see Path Traversal
- Input validation of non-file parameters — see Input Validation
- The transport of the upload — see Secure Communication

## 3. Applicability

Every control applies to every upload feature in the application. A feature that
cannot satisfy a control records it as not applicable with a written
justification, and the residual risk is recorded.

## 4. Prerequisites

- **Access required:** the application source, the upload endpoint definitions,
  the storage configuration and the list of permitted file types per feature.
- **Permissions:** authenticated access to the application sufficient to exercise
  the upload endpoint, and read access to the storage location used for uploads.
- **Preparation:** record the upload endpoints, the permitted file types and
  sizes documented for each, and the storage location and access controls that
  apply to uploaded files.
- **Authorisation:** verification procedures that send a file to an endpoint are
  active checks. They require written authorisation for the environment under test
  and a defined test account. The cleanup step removes every file uploaded during
  the test.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-FILEUPLOAD-001 … WEB-FILEUPLOAD-009 | Passive configuration and record review, plus active upload tests against a test account | No — tests are confined to a test account and the uploaded files are removed afterwards |

No control in this checklist modifies production data. Active upload tests are
performed against a test account only, and every file uploaded during a test is
deleted in the cleanup step.

## 5. Security Checklist

### WEB-FILEUPLOAD-001 Permitted File Types, Extensions and Sizes Are Documented Per Upload Feature

- **Requirement:** The application's documentation defines, for each upload
  feature, the permitted file types, the expected file extensions, the maximum
  file size (including the maximum uncompressed size where the upload is an
  archive), and how the application behaves when a malicious file is detected.
- **Security Objective:** The upload contract is stated once and can be tested
  against, rather than being implicit in the code.
- **Risk:** An undocumented upload contract is one that no one has reviewed, and
  the implementation drifts from whatever the original author intended. The
  absence of a documented limit is the absence of a limit, and the absence of a
  documented permitted type is an acceptance of every type.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the upload endpoints in the application and its API.
  2. For each endpoint, locate the documentation of the permitted file types,
     the expected extensions and the maximum size.
  3. Confirm that the documentation also states the behaviour when a malicious
     file is detected.
  4. Compare the documented contract with the effective behaviour of the
     endpoint by submitting a file that matches and one that does not.
  5. Record the endpoints for which no documentation exists.
- **Expected Result:** Every upload feature has documented permitted types,
  extensions and sizes, and the effective behaviour matches the documentation.
- **Evidence:** The documentation excerpt and the comparison result.
- **Remediation:** Document the contract for each upload feature, and bring the
  implementation into line with it. Where the implementation is more permissive
  than the documentation, tighten the implementation rather than widening the
  documentation.
- **References:** OWASP ASVS v5.0.0, V5.1.1 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-002 File Size and Count Limits Are Enforced

- **Requirement:** The application accepts only files whose size it can process
  without loss of performance or denial of service, and enforces a file size
  quota and a maximum number of files per user.
- **Security Objective:** A single user cannot exhaust storage or processing
  capacity through uploads.
- **Risk:** An upload endpoint with no size limit is a denial of service waiting
  to be triggered: a single large file exhausts memory, disk or the processing
  queue. An endpoint with no count limit allows a user to fill the storage with
  many small files. Both are reachable by any authenticated user.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the documented maximum file size and maximum file count per user.
  2. Submit a file larger than the maximum and confirm that the request is
     rejected with an appropriate error and that no file is stored.
  3. Submit files until the count limit is reached and confirm that the next
     upload is rejected.
  4. Confirm that the limit is enforced on the server, not only in the client.
  5. Inspect the server configuration for a body size limit (for example, the
     reverse proxy or application server limit) and confirm it is no larger than
     the documented maximum.
- **Expected Result:** Oversized and over-quota uploads are rejected server
  side, and the transport layer does not accept a body larger than the
  documented maximum.
- **Evidence:** The request and response for the oversized upload, the count
  limit test result, and the server configuration excerpt.
- **Remediation:** Enforce the size and count limits in the application and in
  the transport layer, and return a clear error to the client. Set the
  transport-level limit to the documented maximum rather than to a generous
  default.
- **References:** OWASP ASVS v5.0.0, V5.2.1 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.2.4 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-003 File Extension Is Validated Against an Allowlist

- **Requirement:** The application checks that the file extension matches an
  expected file extension for the upload feature, using an allowlist of
  permitted extensions.
- **Security Objective:** Only file types the feature is designed to handle are
  accepted.
- **Risk:** A blocklist of dangerous extensions is defeated by every extension
  the author did not think of, and by case variations and double extensions. An
  allowlist of the extensions the feature needs is the only approach that
  remains correct as new file types appear.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the allowlist of permitted extensions for the upload feature.
  2. Submit a file with an extension not on the allowlist and confirm
     rejection.
  3. Submit a file with a permitted extension but an unrelated content type
     and confirm that the extension check alone does not accept it.
  4. Submit files with case variations, double extensions and a trailing dot
     and confirm that the normalised extension is what is checked.
  5. Confirm that the check is performed on the server.
- **Expected Result:** Only allowlisted extensions are accepted, and the check
  is performed server side on the normalised extension.
- **Evidence:** The test requests and responses for the disallowed extensions.
- **Remediation:** Implement an allowlist of permitted extensions and reject
  everything else. Normalise the extension (lowercase, strip trailing
  characters) before checking it.
- **References:** OWASP ASVS v5.0.0, V5.2.2 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-004 File Content Is Verified to Match the Declared Type

- **Requirement:** When the application accepts a file, it validates that the
  contents correspond to the type represented by the extension, including
  checking the initial magic bytes, performing image re-writing where
  applicable, and using specialised libraries for file content validation.
- **Security Objective:** A file whose content does not match its extension is
  rejected, so that a renamed executable is not accepted as an image.
- **Risk:** Client-provided MIME types and extensions are attacker-controlled.
  A web shell saved as `shell.jpg` passes an extension check and a MIME check
  that trusts the client. Only inspection of the bytes establishes what the
  file actually is.
- **Applicability:** Applies to every upload feature. For level 1 this may
  focus on files used to make security decisions; for higher levels it applies
  to all files accepted.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a file whose extension is permitted but whose bytes are those of
     a different type (for example, a text file renamed to `.jpg`).
  2. Confirm that the request is rejected.
  3. Submit a polyglot file that is valid as both an image and a script and
     confirm that image re-writing, where implemented, strips the scriptable
     portion.
  4. Confirm that the validation uses the file's bytes (magic bytes or a
     parser) rather than the client-provided `Content-Type`.
  5. Inspect the code path to confirm that a specialised library is used
     rather than a hand-rolled check.
- **Expected Result:** A file whose bytes do not match its extension is
  rejected, and image uploads are re-written where the feature supports images.
- **Evidence:** The test requests and responses, and the code excerpt showing
  the validation.
- **Remediation:** Validate the content against the declared type using magic
  bytes or a parser, and re-write images to strip metadata and embedded
  payloads. Do not trust the client-provided `Content-Type`.
- **References:** OWASP ASVS v5.0.0, V5.2.2 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-005 Compressed Uploads Are Checked Before Extraction

- **Requirement:** When the application accepts a compressed file, it checks the
  file against the maximum allowed uncompressed size and the maximum number of
  files before uncompressing it, and does not allow symlinks in the archive
  unless they are specifically required and restricted to an allowlist.
- **Security Objective:** An archive cannot be used to exhaust resources or to
  place a file outside the intended directory.
- **Risk:** A small archive that expands to gigabytes is a denial of service.
  An archive containing a symlink is a path traversal delivered in a single
  file. Both are accepted by an endpoint that uncompresses before it checks.
- **Applicability:** Applies to every upload feature that accepts compressed
  files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the documented limits state a maximum uncompressed size and a
     maximum file count.
  2. Submit an archive whose uncompressed size exceeds the limit and confirm
     rejection before extraction.
  3. Submit an archive containing more files than the limit and confirm
     rejection.
  4. Submit an archive containing a symlink and confirm rejection unless the
     feature explicitly requires symlinks.
  5. Confirm that the checks run on the size and count of the archive contents
     before any file is written.
- **Expected Result:** Oversized, over-count and symlink-containing archives
  are rejected before extraction.
- **Evidence:** The test archives, the requests and responses, and the
  configuration excerpt.
- **Remediation:** Check the uncompressed size and file count of the archive
  before extracting, and reject archives containing symlinks unless they are
  explicitly required and restricted to an allowlist.
- **References:** OWASP ASVS v5.0.0, V5.2.3 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.2.5 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-006 Uploaded Images Are Checked for Pixel Flood

- **Requirement:** The application rejects uploaded images whose pixel size
  exceeds the maximum allowed, to prevent pixel flood attacks.
- **Security Objective:** An image whose dimensions exhaust memory during
  processing is rejected before it is processed.
- **Risk:** An image with extreme dimensions but a small file size passes a
  file size check and then exhausts memory when decoded. The cost of decoding
  is proportional to the pixel count, not the file size, so the file size
  limit does not bound it.
- **Applicability:** Applies to every upload feature that accepts images.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the maximum pixel dimensions documented for image uploads.
  2. Submit an image whose dimensions exceed the maximum but whose file size
     is small.
  3. Confirm that the request is rejected before the image is decoded.
  4. Confirm that the check uses the image's declared dimensions or a
     streaming decoder rather than fully decoding the image first.
- **Expected Result:** An image exceeding the pixel limit is rejected without
  being fully decoded.
- **Evidence:** The test image and the request and response.
- **Remediation:** Check the image dimensions before decoding, and reject
  images that exceed the maximum. Use a streaming decoder or read the header
  rather than decoding the whole image.
- **References:** OWASP ASVS v5.0.0, V5.2.6 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-007 The File Name Is Validated or Replaced

- **Requirement:** When the application creates file paths for file operations,
  it uses internally generated or trusted data instead of user-submitted file
  names, and where a user-submitted file name or file metadata must be used,
  strict validation and sanitisation is applied.
- **Security Objective:** The file name cannot be used to traverse the file
  system, include a file, or forge a request.
- **Risk:** A file name is attacker-controlled text that reaches the file
  system, the database and the HTTP response. Used without validation it is a
  path traversal, a stored cross-site scripting vector, and a header
  injection. The safest handling is to discard the client's name and generate
  one.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a file whose name contains path traversal sequences, a null byte,
     control characters and a long value.
  2. Confirm that the stored file name does not contain any of the submitted
     characters, or that the request is rejected.
  3. Confirm that the stored file name is internally generated, or that the
     submitted name is strictly validated and sanitised.
  4. Inspect the code path to confirm that the file name is not used to build
     a file path without validation.
- **Expected Result:** The stored file name is internally generated or
  strictly validated, and path traversal sequences are rejected.
- **Evidence:** The test request and the stored file record.
- **Remediation:** Generate the stored file name internally (for example, a
  UUID) and store the client's name separately as display metadata. Where the
  client's name must be used, validate it strictly and reject traversal
  sequences, null bytes and control characters.
- **References:** OWASP ASVS v5.0.0, V5.3.2 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-008 Uploaded Files Are Stored Outside the Web Root and Not Executed

- **Requirement:** Files uploaded or generated by untrusted input are not
  stored in a public folder from which they are executed as server-side
  program code when accessed directly with an HTTP request, and the storage
  location is isolated from the application code.
- **Security Objective:** An uploaded file cannot be executed by the server
  even if its type check is bypassed.
- **Risk:** A file stored under the web root and served with the wrong
  content type is an execution path. Even where the content type check holds,
  a misconfigured server or a polyglot may cause the file to be interpreted.
  Storing uploads outside the web root removes the execution path entirely.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the storage location for uploaded files.
  2. Confirm that it is outside the web root and outside the application's
     code tree.
  3. Request an uploaded file directly by its URL and confirm that it is not
     executed as server-side code.
  4. Confirm that the storage location is not reachable as a static file
     directory.
  5. Confirm that the permissions on the storage directory do not allow
     execution.
- **Expected Result:** Uploaded files are stored outside the web root and are
  not executable.
- **Evidence:** The storage path configuration and the direct request result.
- **Remediation:** Move uploaded files outside the web root and outside the
  code tree, and serve them through an application endpoint that sets a safe
  content type. Remove execute permission from the storage directory.
- **References:** OWASP ASVS v5.0.0, V5.3.1 —
  <https://asvs.owasp.org/>

### WEB-FILEUPLOAD-009 Uploads Are Authorised and Scanned for Malware

- **Requirement:** The upload act is restricted to consumers with explicit
  permission, and files obtained from untrusted sources are scanned by an
  antivirus or malware scanner before they are stored or served.
- **Security Objective:** Only authorised users may upload, and known
  malicious content is not stored or served.
- **Risk:** An upload endpoint reachable by an unauthenticated user is a
  free hosting service for malware. An endpoint that stores without scanning
  serves known malicious files to every subsequent downloader. Both are
  exploitable without any other vulnerability.
- **Applicability:** Applies to every upload feature.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit an upload request without authentication and confirm rejection.
  2. Submit an upload request as a user without the upload permission and
     confirm rejection.
  3. Submit a file containing the EICAR test signature and confirm that the
     upload is rejected or quarantined.
  4. Confirm that the scan result is recorded and that a file that fails the
     scan is not stored in the normal storage location.
  5. Confirm that the authorisation check is enforced at the trusted service
     layer.
- **Expected Result:** Unauthorised uploads are rejected, and a file
  containing the EICAR signature is rejected or quarantined.
- **Evidence:** The unauthorised request results and the scan result record.
- **Remediation:** Enforce the upload permission at the service layer, and
  scan every uploaded file with an antivirus or malware scanner before it is
  stored. Reject or quarantine files that fail the scan, and record the
  result.
- **References:** OWASP ASVS v5.0.0, V8.2.1 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.4.3 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-FILEUPLOAD-001 | Permitted File Types, Extensions and Sizes Are Documented Per Upload Feature | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-002 | File Size and Count Limits Are Enforced | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-003 | File Extension Is Validated Against an Allowlist | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-004 | File Content Is Verified to Match the Declared Type | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-005 | Compressed Uploads Are Checked Before Extraction | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-006 | Uploaded Images Are Checked for Pixel Flood | Recommended | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-007 | The File Name Is Validated or Replaced | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-008 | Uploaded Files Are Stored Outside the Web Root and Not Executed | Required | NOT-TESTED | | | | |
| WEB-FILEUPLOAD-009 | Uploads Are Authorised and Scanned for Malware | Required | NOT-TESTED | | | | |

**Status definitions**

| Status | Meaning |
|---|---|
| `PASS` | Requirement is implemented and was verified. |
| `FAIL` | Requirement is not satisfied. |
| `PARTIAL` | Requirement is partially satisfied. |
| `NOT-TESTED` | Requirement has not been assessed. |
| `N/A` | Requirement does not apply. **A written justification is mandatory.** |

**Summary**

| Metric | Count |
|---|---|
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2024) —
  <https://asvs.owasp.org/> — OWASP Foundation
- OWASP Top 10:2025 — <https://top10.owasp.org/> — OWASP Foundation
- OWASP Cheat Sheet Series, _File Upload Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html> — OWASP Foundation
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
