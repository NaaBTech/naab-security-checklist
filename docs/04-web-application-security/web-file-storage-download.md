# File Storage, Download and Temporary File Security

## Metadata

- **Checklist ID:** WEB-FILESTORE
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that store, process or serve files
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Once a file is stored, the risks change. The upload endpoint's validation is one
barrier; the storage location, the download path and the processing that happens
in between are others. A file stored in a public directory and served with the
wrong content type is an execution path. A download endpoint that trusts a
user-supplied file name is a path traversal and an injection into the response
headers. A temporary file created during processing and left behind is a
disclosure. An archive extracted without checking member paths overwrites
arbitrary files. An image processed by a vulnerable decoder is a remote code
execution.

This checklist states the requirements for the storage, temporary handling,
download, scanning, extraction and processing of files after they have been
accepted, drawn from OWASP ASVS V5 File Handling and V14 Data Protection, with
OWASP Top 10:2025 categories A01, A05, A06 and A08 providing the risk framing.

## 2. Scope

**In scope**

- The isolation of the storage location from the web root and from the code tree
- The security of temporary files created during processing
- The authorisation of file downloads
- The handling of file names and paths on download and on storage
- The scanning of files for malware before they are served
- The security of archive extraction
- The security of image processing
- The access control applied to stored files
- The handling of file metadata

**Out of scope**

- The validation of the upload itself — see
  [File Upload Security](web-file-upload-security.md)
- Path traversal against the file system generally — see Path Traversal
- The transport of downloaded files — see Secure Communication

## 3. Applicability

Every control applies to every feature that stores, processes or serves files.
A feature that cannot satisfy a control records it as not applicable with a
written justification, and the residual risk is recorded.

## 4. Prerequisites

- **Access required:** the application source, the storage configuration, the
  download endpoint definitions and the file processing pipeline.
- **Permissions:** authenticated access sufficient to exercise the download
  endpoint, and read access to the storage and temporary directories.
- **Preparation:** record the storage locations, the temporary directories, the
  download endpoints and the file processing libraries in use.
- **Authorisation:** verification procedures that request a file are active
  checks. They require written authorisation for the environment under test and a
  defined test account.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-FILESTORE-001 … WEB-FILESTORE-009 | Passive configuration and record review, plus active download tests against a test account | No — tests are confined to a test account |

No control in this checklist modifies production data. Active download tests are
performed against a test account only.

## 5. Security Checklist

### WEB-FILESTORE-001 Stored Files Are Isolated From the Web Root and From Code

- **Requirement:** Files stored by the application are not placed in a public
  folder from which they are executed as server-side program code when accessed
  directly, and the storage location is isolated from the application code.
- **Security Objective:** A stored file cannot be executed by the server
  regardless of its content type.
- **Risk:** A file stored under the web root is one misconfigured content type
  away from execution. Even where the upload validation holds, a polyglot or a
  server configuration error turns the storage location into an execution
  location. Isolation removes the execution path.
- **Applicability:** Applies to every feature that stores files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every storage location used for files.
  2. Confirm that none of them is under the web root or inside the code tree.
  3. Request a stored file directly by its URL and confirm that it is not
     executed.
  4. Confirm that the storage directories are not reachable as static file
     directories.
  5. Confirm that the web server cannot interpret stored files as code: script
     handlers/execution are disabled for the storage location, the filesystem is
     mounted `noexec` where the platform supports it, and files are served only
     through the controlled endpoint with a safe content type. (Do not rely on
     directory execute permission: on Linux the directory `x` bit is
     search/traversal permission — removing it breaks access to the files —
     and interpreted handlers execute regardless of file permissions.)
- **Expected Result:** Stored files are outside the web root and cannot be
  executed by the web server.
- **Evidence:** The storage path configuration, the handler/mount configuration,
  and the direct request result.
- **Remediation:** Move stored files outside the web root and the code tree,
  disable script handlers for the storage location, mount it `noexec` where
  supported, and serve files through an application endpoint that sets a safe
  content type.
- **References:** OWASP ASVS v5.0.0, V5.3.1 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-002 Temporary Files Are Created and Removed Securely

- **Requirement:** Temporary files created during processing are created in a
  location that is not world-readable, are named so that they cannot be guessed,
  and are removed when processing completes, including on error.
- **Security Objective:** A temporary file cannot be read by another user and
  does not outlive the operation that created it.
- **Risk:** A temporary file left in a shared directory with a predictable name
  is readable by any process on the host, including other tenants. A temporary
  file not removed on error accumulates sensitive data across requests. Both
  are reachable without any other vulnerability.
- **Applicability:** Applies to every feature that creates temporary files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the temporary directories used by the application.
  2. Confirm that they are not world-readable and are not under the web root.
  3. Trigger a file processing operation and observe the temporary file name.
  4. Confirm that the name is not predictable.
  5. Trigger a processing error and confirm that the temporary file is
     removed.
  6. Inspect the code to confirm that removal runs in a finally block or
     equivalent.
- **Expected Result:** Temporary files are created in a private location with
  unpredictable names and are removed on success and on error.
- **Evidence:** The temporary directory configuration and the code excerpt.
- **Remediation:** Create temporary files in a private directory with a
  cryptographically random name, and remove them in a finally block so that
  removal runs on error as well as on success.
- **References:** OWASP ASVS v5.0.0, V14.2.4 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-FILESTORE-003 File Downloads Require Authorisation

- **Requirement:** The download of a file is restricted to consumers with
  explicit permission to that file, and the permission is enforced at the
  trusted service layer.
- **Security Objective:** A user cannot download a file they are not authorised
  to access by guessing or manipulating an identifier.
- **Risk:** A download endpoint that takes a file identifier and returns the
  file without checking ownership is an insecure direct object reference.
  Any user who learns or guesses an identifier obtains the file. This is the
  most common file-related vulnerability.
- **Applicability:** Applies to every feature that serves files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as a user who owns a file and record its identifier.
  2. Authenticate as a different user and request the same file.
  3. Confirm that the request is rejected.
  4. Submit a request with no authentication and confirm rejection.
  5. Inspect the code to confirm that the ownership check runs before the
     file is read.
- **Expected Result:** Only the owner (or an explicitly authorised user) can
  download the file.
- **Evidence:** The two requests and responses, and the code excerpt.
- **Remediation:** Enforce the ownership check at the service layer before
  reading the file, and return a 403 or 404 for unauthorised requests.
- **References:** OWASP ASVS v5.0.0, V8.2.2 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-004 File Names and Paths Are Validated on Download and Storage

- **Requirement:** When the application creates file paths for file operations,
  including on download, it uses internally generated or trusted data instead
  of user-submitted file names, and where a user-submitted file name or file
  metadata must be used, strict validation and sanitisation is applied. The
  response specifies a file name in the `Content-Disposition` header.
- **Security Objective:** A user-supplied name cannot traverse the file
  system, inject into response headers, or cause a file inclusion.
- **Risk:** A download endpoint that uses a user-supplied name to build a
  path is a path traversal. A name that is written into the
  `Content-Disposition` header without encoding is a header injection and a
  cross-site scripting vector. Both are reachable by manipulating a single
  parameter.
- **Applicability:** Applies to every feature that serves files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a download request with a file name containing path traversal
     sequences, a null byte and control characters.
  2. Confirm that the request is rejected or that the name is not used to
     build a path.
  3. Submit a request with a name containing a newline and confirm that the
     `Content-Disposition` header is not split.
  4. Confirm that the response sets a `Content-Disposition` header with a
     file name.
  5. Confirm that the file name in the header is encoded according to RFC
     6266.
- **Expected Result:** Path traversal is rejected, the header is not split,
  and the response sets a safe `Content-Disposition` header.
- **Evidence:** The test requests and responses.
- **Remediation:** Use an internally generated identifier to locate the file,
  and set the `Content-Disposition` header with an encoded file name. Validate
  and sanitise any user-supplied name before use.
- **References:** OWASP ASVS v5.0.0, V5.3.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.4.1 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.4.2 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-005 Files Are Scanned for Malware Before Serving

- **Requirement:** Files obtained from untrusted sources are scanned by an
  antivirus scanner before they are served, to prevent serving known malicious
  content.
- **Security Objective:** Known malicious content is not delivered to users.
- **Risk:** A file stored without scanning is served to every subsequent
  downloader, including users who trust the application. A single malicious
  file served from a trusted origin bypasses email and browser protections.
- **Applicability:** Applies to every feature that serves files obtained from
  untrusted sources.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. In a test environment, upload a file containing the EICAR test signature
     through the normal production upload path (not by placing it directly in
     storage, which would bypass a scan-on-upload design and falsely fail it;
     if the design scans on serve rather than on upload, say so in the evidence
     and still exercise the upload path).
  2. Request the file through the download endpoint.
  3. Confirm that the request is rejected or that the file is quarantined.
  4. Confirm that the scan result is recorded.
  5. Confirm that a file that fails the scan is not reachable through the
     download endpoint.
- **Expected Result:** A file containing the EICAR signature is not served.
- **Evidence:** The request and response, and the scan result record.
- **Remediation:** Scan every file with an antivirus scanner before serving
  it, and reject or quarantine files that fail the scan. Record the result.
- **References:** OWASP ASVS v5.0.0, V5.4.3 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-006 Archive Extraction Is Secured Against Zip Slip

- **Requirement:** Server-side file processing, such as decompression, ignores
  user-provided path information, and the application checks compressed files
  against maximum uncompressed size and file count before extraction.
- **Security Objective:** An archive cannot write a file outside the intended
  directory.
- **Risk:** An archive member named `../../etc/passwd` is extracted to that
  path by a naive extractor, overwriting a system file. A small archive that
  expands to gigabytes exhausts disk. Both are delivered in a single upload.
- **Applicability:** Applies to every feature that extracts archives.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit an archive containing a member whose name includes a path
     traversal sequence.
  2. Confirm that the member is not written outside the target directory.
  3. Submit an archive whose uncompressed size exceeds the documented limit
     and confirm rejection before extraction.
  4. Submit an archive containing a symlink and confirm rejection.
  5. Inspect the code to confirm that member paths are resolved against the
     target directory and rejected if they escape it.
- **Expected Result:** Traversal, oversized and symlink-containing archives
  are rejected, and no file is written outside the target directory.
- **Evidence:** The test archives and the requests and responses.
- **Remediation:** Resolve each member path against the target directory and
  reject members that escape it. Check size and count before extraction, and
  reject symlinks unless explicitly required.
- **References:** OWASP ASVS v5.0.0, V5.2.3 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.2.5 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.3.3 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-007 Image Processing Is Secured Against Pixel Flood and Decoder Exploits

- **Requirement:** The application rejects uploaded images whose pixel size
  exceeds the maximum allowed, and image processing uses libraries that are
  kept current and are invoked in a way that does not execute embedded
  payloads.
- **Security Objective:** An image cannot exhaust memory during processing and
  cannot execute code through its decoder.
- **Risk:** An image with extreme dimensions exhausts memory when decoded.
  A crafted image targeting a vulnerable decoder achieves remote code
  execution. Both are delivered as ordinary image uploads.
- **Applicability:** Applies to every feature that processes images.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit an image whose dimensions exceed the maximum but whose file size
     is small, and confirm rejection before decoding.
  2. Confirm that the image processing library is at a supported version and
     that its version is recorded.
  3. Confirm that images are re-written or re-encoded before being stored or
     served.
  4. Confirm that the processing runs with the least privilege available.
- **Expected Result:** Oversized images are rejected, and processing uses a
  current library with re-encoding.
- **Evidence:** The test image, the library version record, and the code
  excerpt.
- **Remediation:** Check dimensions before decoding, keep the image library
  current, re-encode images to strip metadata and embedded payloads, and run
  processing with least privilege.
- **References:** OWASP ASVS v5.0.0, V5.2.6 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-008 File Access Control Is Enforced at the Service Layer

- **Requirement:** Access to a stored file is based on the originating subject's
  permissions, not on the permissions of any intermediary, and the check is
  enforced at the trusted service layer.
- **Security Objective:** A file cannot be accessed by a user who is not
  authorised, including through a service acting on their behalf.
- **Risk:** A download endpoint that delegates the access decision to the
  storage layer, or that uses a service account with broad read access,
  bypasses the application's authorisation. A user who reaches the storage
  layer directly, or through a service, obtains files they should not.
- **Applicability:** Applies to every feature that serves files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the access check runs in the application code before the
     file is read.
  2. Confirm that the storage is not directly reachable by the client.
  3. Confirm that the service account used to read files has only the access
     it needs.
  4. Submit a request as a user without permission and confirm rejection.
  5. Inspect the code to confirm that the permission is checked against the
     requesting user, not against a service account.
- **Expected Result:** File access is checked against the requesting user at
  the service layer, and the storage is not directly reachable.
- **Evidence:** The code excerpt and the request and response.
- **Remediation:** Move the access check into the application before the file
  is read, restrict storage access to the application, and use a least-
  privilege service account.
- **References:** OWASP ASVS v5.0.0, V8.2.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V8.3.1 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V8.3.3 —
  <https://asvs.owasp.org/>

### WEB-FILESTORE-009 File Metadata Is Sanitised and Sensitive Data Is Removed

- **Requirement:** File names served in HTTP response header fields or email
  attachments are encoded or sanitised to preserve document structure and
  prevent injection, and sensitive information is removed from the metadata of
  user-submitted files unless storage is consented to by the user.
- **Security Objective:** A file name cannot inject into a response header, and
  file metadata does not disclose sensitive information.
- **Risk:** A file name containing a newline splits the `Content-Disposition`
  header and enables header injection. Metadata embedded in an uploaded file,
  such as GPS coordinates or author names, is served to every downloader
  unless it is stripped. Both are delivered without any other vulnerability.
- **Applicability:** Applies to every feature that serves files.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a file whose name contains a newline and confirm that the
     response header is not split.
  2. Confirm that the file name in the `Content-Disposition` header is
     encoded according to RFC 6266.
  3. Upload a file containing metadata and confirm that the metadata is
     stripped before the file is stored or served, or that storage of the
     metadata is consented to by the user.
  4. Confirm that the application does not expose detailed version
     information of backend components in file-related responses.
- **Expected Result:** Header injection is prevented, and sensitive metadata
  is stripped or consented to.
- **Evidence:** The test requests and responses, and the code excerpt.
- **Remediation:** Encode the file name in the `Content-Disposition` header
  according to RFC 6266, and strip metadata from uploaded files before
  storage unless the user consents to its retention.
- **References:** OWASP ASVS v5.0.0, V5.4.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V14.2.8 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V13.4.6 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-FILESTORE-001 | Stored Files Are Isolated From the Web Root and From Code | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-002 | Temporary Files Are Created and Removed Securely | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-003 | File Downloads Require Authorisation | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-004 | File Names and Paths Are Validated on Download and Storage | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-005 | Files Are Scanned for Malware Before Serving | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-006 | Archive Extraction Is Secured Against Zip Slip | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-007 | Image Processing Is Secured Against Pixel Flood and Decoder Exploits | Recommended | NOT-TESTED | | | | |
| WEB-FILESTORE-008 | File Access Control Is Enforced at the Service Layer | Required | NOT-TESTED | | | | |
| WEB-FILESTORE-009 | File Metadata Is Sanitised and Sensitive Data Is Removed | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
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
