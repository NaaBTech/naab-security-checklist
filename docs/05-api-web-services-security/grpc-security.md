# gRPC Security

## Metadata

- **Checklist ID:** API-GRPC
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every gRPC service in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

gRPC is a high-performance remote procedure call framework operating over HTTP/2 and binary
Protocol Buffers (protobuf). While offering compact serialization and bidirectional streaming,
gRPC introduces unique operational security considerations: HTTP/2 framing vulnerabilities,
reflection-based reconnaissance, metadata-carried authentication tokens, and long-lived streaming
resource exhaustion. This checklist specifies defensive requirements for gRPC channels, interceptors,
protobuf validation, error handling, and server reflection.

## 2. Scope

**In scope**

- Transport security and Mutual TLS (mTLS) for gRPC channels
- Server and client authentication via gRPC interceptors
- Protocol Buffer schema validation and field constraint enforcement
- Standard gRPC status codes and error detail sanitization
- gRPC Server Reflection control in production
- Message payload size limits and memory exhaustion defense
- Streaming RPC concurrency, timeout, and keepalive management

**Out of scope**

- Edge API Gateway ingress configuration — see [API Gateway Security](api-gateway-security.md)
- REST-to-gRPC transcoding — see [REST API Security](rest-api-security.md)
- Operating system certificate authority management — covered in Cryptography & Secrets Management

## 3. Applicability

This checklist applies to all microservices, backend systems, and mobile/desktop integration
gateways communicating via the gRPC protocol over HTTP/2.

## 4. Prerequisites

- **Access required:** Protocol Buffer service definitions (`.proto` files), server configuration code,
  interceptor chain implementations, and TLS certificate deployment manifests.
- **Permissions:** Read access to source code and network query access to testing gRPC endpoints.
- **Preparation:** Obtain the inventory of active gRPC services, exported package names, and listening ports.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Code reviews and schema inspections carry zero operational risk.
- Active testing against streaming endpoints or message size limits involves resource boundaries and must
  be confined to staging environments.

## 5. Security Checklist

### API-GRPC-001 Mandatory TLS and Mutual TLS (mTLS) Transport Are Enforced

- **Requirement:** All gRPC channels MUST enforce encrypted transport using TLS 1.3 or approved configurations
  of TLS 1.2 per NIST SP 800-52 Rev. 2 (under review). Insecure channels (`grpc.insecure_channel()` or plaintext HTTP/2) MUST NOT
  be permitted in production. For service-to-service internal communications, gRPC channels MUST enforce Mutual
  TLS (mTLS) with cryptographic identity verification of client and server certificates.
- **Security Objective:** Guarantee confidentiality, data integrity, and bidirectional peer authentication for
  all gRPC remote procedure calls across network boundaries.
- **Risk:** Plaintext or unauthenticated gRPC traffic is vulnerable to interception, manipulation, and man-in-the-middle
  eavesdropping across internal cloud networks and corporate boundaries.
- **Applicability:** All gRPC servers and client stubs in production and pre-production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect gRPC channel creation code in client and server implementations.
  2. Verify that `SslCredentials` or `ChannelCredentials.create(new TlsChannelCredentials(...))` is enforced.
  3. Attempt to establish a plaintext connection to a running gRPC server using a tool such as `grpcurl -plaintext`.
  4. Verify that the server immediately drops the connection and does not process plaintext frames.
  5. Verify that internal service channels require client certificate verification against a trusted internal CA.
- **Expected Result:** Plaintext connections are rejected, and mTLS is enforced for internal services.
- **Evidence:** Server TLS configuration excerpts and command output showing connection rejection for plaintext requests.
- **Remediation:** Remove insecure channel factory methods and configure gRPC servers with valid TLS credentials and
  client authentication requirements.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GRPC-002 Authentication Interceptors Are Enforced on All Non-Public Methods

- **Requirement:** gRPC servers MUST implement server-side interceptors that authenticate every incoming call
  before dispatching to method handlers. Authentication credentials (such as JWT bearer tokens or API keys) MUST
  be transmitted in the gRPC request metadata (`authorization` header). Unauthenticated or invalid calls MUST be
  terminated immediately by the interceptor with gRPC status code `UNAUTHENTICATED` (code 16).
- **Security Objective:** Ensure that identity verification is uniformly enforced across all RPC methods and cannot
  be bypassed by directly invoking individual handler methods.
- **Risk:** If authentication is implemented ad-hoc inside individual method bodies rather than in an interceptor,
  new or newly refactored RPC methods may omit the check, exposing backend functionality to unauthenticated callers.
- **Applicability:** Every gRPC service exposing private or tenant data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the gRPC server initialization code to confirm that an authentication interceptor is registered globally.
  2. Send an RPC request omitting the `authorization` metadata header to a protected service method.
  3. Verify that the interceptor rejects the request with status code `UNAUTHENTICATED` (code 16).
  4. Send an RPC request with an expired or malformed token and confirm immediate rejection.
- **Expected Result:** Calls lacking valid credentials receive status code `UNAUTHENTICATED` before handler execution.
- **Evidence:** Interceptor source code and automated integration test results for missing/invalid credential scenarios.
- **Remediation:** Implement a global server interceptor (e.g., `grpc.UnaryServerInterceptor` and `grpc.StreamServerInterceptor`)
  that validates credentials before passing the context to the handler.
- **References:** OWASP ASVS v5.0.0, V6.1.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API2:2023 — <https://api-security.owasp.org/>

### API-GRPC-003 Protobuf Schema Validation and Field Constraints Are Enforced

- **Requirement:** Protocol Buffer message payloads MUST be validated for business and data integrity constraints
  (string lengths, numeric ranges, email formats, required presence, and collection boundaries) prior to business
  logic execution. Services SHOULD utilize automated validation interceptors generated from constraint annotations
  (e.g., `protoc-gen-validate` or `buf validate`).
- **Security Objective:** Enforce strict data contract validation on binary serialized messages and prevent corrupted
  or out-of-range data from reaching backend processing layers.
- **Risk:** While Protocol Buffers enforce data types, they do not enforce value ranges or string patterns. Unvalidated
  inputs can lead to SQL injection, path traversal, buffer overflows, or application crashes in downstream services.
- **Applicability:** All gRPC RPC methods receiving client-provided parameters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `.proto` definitions for validation rule annotations (e.g., `validate.rules` or equivalent constraints).
  2. Confirm that a validation interceptor is registered in the server chain.
  3. Send an RPC request with an invalid field value (e.g., a negative number in an age field or an oversized string).
  4. Verify that the server rejects the request with status code `INVALID_ARGUMENT` (code 3) and does not process the payload.
- **Expected Result:** Constraint violations are intercepted and rejected with status code `INVALID_ARGUMENT`.
- **Evidence:** Proto definitions containing field rules and automated test execution reports.
- **Remediation:** Add validation rules to `.proto` message definitions and register validation interceptors in the server pipeline.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/>

### API-GRPC-004 Standard gRPC Status Codes and Error Sanitization Are Enforced

- **Requirement:** gRPC services MUST communicate error states using standard gRPC status codes (e.g., `INVALID_ARGUMENT`,
  `UNAUTHENTICATED`, `PERMISSION_DENIED`, `NOT_FOUND`, `RESOURCE_EXHAUSTED`, `INTERNAL`). Technical stack traces,
  internal server file paths, database error strings, and internal microservice addresses MUST NOT be returned in
  error messages or metadata trailers.
- **Security Objective:** Prevent technical implementation disclosures while providing standard, programmatic error
  handling for client SDKs.
- **Risk:** Leaking internal exception details in gRPC trailers exposes system architecture, database technologies,
  and library versions to malicious callers.
- **Applicability:** All gRPC services and error handling interceptors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Trigger deliberate server-side errors (e.g., database connection timeout, unhandled runtime exception) in a staging environment.
  2. Inspect the resulting gRPC status message and trailing metadata.
  3. Confirm that the status code is set appropriately (e.g., `INTERNAL` or `UNAVAILABLE`).
  4. Verify that the error message is user-safe and that trailing metadata contains zero stack traces or internal logs.
- **Expected Result:** Errors return standard gRPC status codes with sanitized messages; details are confined to server logs.
- **Evidence:** Automated test captures of gRPC error responses and server logging policies.
- **Remediation:** Implement an error handling interceptor that catches unhandled exceptions, logs the full technical stack
  internally with a correlation ID, and returns a generic `INTERNAL` status to the client.
- **References:** OWASP ASVS v5.0.0, V16.5.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GRPC-005 gRPC Server Reflection Is Disabled in Production

- **Requirement:** The gRPC Server Reflection Protocol (such as `grpc.reflection.v1alpha.ServerReflection` or
  `grpc.reflection.v1.ServerReflection`) MUST be disabled in production environments. Reflection SHOULD only be enabled
  in development and testing environments where active debugging is required.
- **Security Objective:** Prevent unauthorized clients from interrogating the server to extract service definitions,
  method signatures, and message structures.
- **Risk:** When server reflection is enabled, attackers can use tools like `grpcurl` or Postman to discover all available
  RPC methods, internal data types, and service contracts without having access to the original `.proto` files.
- **Applicability:** All production gRPC server configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a reflection query against the production gRPC server using a reflection client:
     `grpcurl -tls <host>:<port> list`.
  2. Verify that the server rejects the reflection request with status code `UNIMPLEMENTED` (code 12) or connection termination.
  3. Verify that reflection registration code is conditional on non-production environment variables.
- **Expected Result:** Reflection queries fail with `UNIMPLEMENTED` on production instances.
- **Evidence:** Command output from reflection probes and server initialization source code.
- **Remediation:** Remove reflection service registration (e.g., `reflection.Register(server)` in Go or
  `ProtoReflectionService.newInstance()` in Java) from production startup routines.
- **References:** OWASP API Security Top 10:2023, API9:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GRPC-006 Inbound Message Size Limits Are Enforced

- **Requirement:** gRPC servers MUST configure explicit upper bounds on maximum inbound message sizes (e.g.,
  maximum 4 megabytes or lower depending on business requirements). Unbounded message receipt MUST be disabled.
- **Security Objective:** Prevent memory exhaustion and denial-of-service attacks caused by oversized protobuf payloads.
- **Risk:** Without message size limits, an attacker can transmit an excessively large binary message that forces the server
  to allocate hundreds of megabytes of memory for deserialization, causing memory exhaustion and process termination.
- **Applicability:** All gRPC server listener configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the gRPC server initialization code for message size settings (e.g., `MaxRecvMsgSize` or `max_receive_message_length`).
  2. Send a validly formed RPC message whose size exceeds the configured limit (e.g., 5 MB when the limit is 4 MB).
  3. Verify that the server rejects the message with status code `RESOURCE_EXHAUSTED` (code 8) before deserialization completes.
- **Expected Result:** Messages exceeding configured size limits are rejected immediately with status code `RESOURCE_EXHAUSTED`.
- **Evidence:** Server configuration files and automated test logs demonstrating size limit enforcement.
- **Remediation:** Set explicit limits on `max_receive_message_length` when building the gRPC server instance.
- **References:** OWASP API Security Top 10:2023, API4:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GRPC-007 Streaming RPC Concurrency and Keepalive Controls Are Enforced

- **Requirement:** For streaming RPCs (client-streaming, server-streaming, and bidirectional-streaming), servers
  MUST enforce concurrency limits, idle stream timeouts, and HTTP/2 keepalive parameters. The server MUST terminate
  idle streams after a defined timeout and limit the maximum number of concurrent active streams per connection.
- **Security Objective:** Prevent stream starvation, connection exhaustion, and slowloris denial-of-service attacks
  against persistent HTTP/2 connections.
- **Risk:** Attackers can open thousands of concurrent streaming connections and transmit data at extremely slow rates
  or leave streams idle, exhausting file descriptors and thread pools on the gRPC server.
- **Applicability:** All gRPC services implementing streaming methods.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect gRPC server settings for HTTP/2 keepalive policies (e.g., `MaxConnectionIdle`, `MaxConnectionAge`,
     `KeepaliveParams`, and `MaxConcurrentStreams`).
  2. Establish a streaming connection and leave it idle without sending messages or acknowledgments.
  3. Verify that the server automatically terminates the idle stream upon reaching the configured timeout.
  4. Attempt to open streams exceeding the `MaxConcurrentStreams` threshold and verify that excess streams are rejected.
- **Expected Result:** Idle streams are automatically pruned, and concurrent stream limits are strictly enforced.
- **Evidence:** Server configuration parameters and timeout test logs.
- **Remediation:** Configure `keepalive.ServerParameters` and `keepalive.EnforcementPolicy` on gRPC servers to enforce
  connection recycling and idle stream termination.
- **References:** OWASP API Security Top 10:2023, API4:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-GRPC-001 | Mandatory TLS and Mutual TLS (mTLS) Transport Are Enforced | Required | NOT-TESTED | | | | |
| API-GRPC-002 | Authentication Interceptors Are Enforced on All Non-Public Methods | Required | NOT-TESTED | | | | |
| API-GRPC-003 | Protobuf Schema Validation and Field Constraints Are Enforced | Required | NOT-TESTED | | | | |
| API-GRPC-004 | Standard gRPC Status Codes and Error Sanitization Are Enforced | Required | NOT-TESTED | | | | |
| API-GRPC-005 | gRPC Server Reflection Is Disabled in Production | Required | NOT-TESTED | | | | |
| API-GRPC-006 | Inbound Message Size Limits Are Enforced | Required | NOT-TESTED | | | | |
| API-GRPC-007 | Streaming RPC Concurrency and Keepalive Controls Are Enforced | Recommended | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security (TLS) Implementations_ (August 2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
