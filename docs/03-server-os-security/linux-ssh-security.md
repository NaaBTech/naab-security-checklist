# Linux SSH Security

## Metadata

- **Checklist ID:** LNX-SSH
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Linux servers that offer SSH
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

SSH is the remote administration protocol for every Linux server in the environment.
It is also the single most common way a Linux server is compromised remotely: a weak
credential, a deprecated algorithm, a configuration that overrides itself, or a
forwarding feature that was enabled by default.

The two identifiers `LNX-SSH-001` and `LNX-SSH-002` were reserved in the Phase 1
registry because the documentation already cited them as examples. They are now
allocated here, to the first two controls of this checklist, so that the example in the
documentation and the real control are the same control.

## 2. Scope

**In scope**

- The SSH daemon's effective configuration, not the file alone
- The authentication methods offered and the accounts permitted
- The cryptographic algorithms offered
- The forwarding and other optional features
- The connection limits and the session behaviour
- The protection of the host keys

**Out of scope**

- The general remote administration requirements — see
  [Server Remote Administration](server-remote-administration.md)
- The host firewall that protects the SSH port — see
  Linux Firewall Security
- The PAM configuration that SSH uses — see
  Linux User and Group Management

## 3. Applicability

Every control applies to every Linux server that offers SSH. A server that does not
offer SSH records the controls as not applicable with a justification.

Controls that depend on the SSH daemon version state that dependency, because the
effective configuration directives and the defaults differ between OpenSSH versions.

## 4. Prerequisites

- **Access required:** read access to the SSH daemon configuration and the host keys,
  and administrative privilege on the server.
- **Permissions:** read access in a non-privileged role for `sshd -T`; administrative
  privilege for reading the host keys and the running process.
- **Preparation:** record the OpenSSH version on each server, because the directives
  and defaults differ between versions. On Linux, `sshd -V` reports the version.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control restarts the SSH daemon or changes the
configuration.

## 5. Security Checklist

### LNX-SSH-001 The Effective SSH Configuration Is Read and Verified

- **Requirement:** The effective configuration of the SSH daemon is read with the
  daemon's own configuration dump command, which resolves included files and the
  directives they contain, and the result is compared against the documented baseline.
- **Security Objective:** The configuration that is actually applied is the one that
  is verified, not the one that is written.
- **Risk:** The SSH daemon configuration commonly includes other files, and a
  directive in an included file overrides the directive in the main file. A
  configuration that looks correct in the file can be wrong in effect, and a
  configuration that looks wrong in the file can be correct in effect. Verifying the
  file alone catches neither case.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective configuration. On OpenSSH 7.1 or later, `sshd -T` prints the
     effective configuration, including the values in effect from any included files;
     the command requires read access to the configuration and to the host keys.
  2. Compare the output against the documented baseline for the server's role.
  3. Confirm that the configuration file includes no path that is not under the
     organisation's control, and that no included file is writable by an
     unprivileged user.
  4. Confirm that the daemon's version matches the version the baseline was written
     for, and that a version change triggers a review of the baseline.
- **Expected Result:** The effective configuration is known, matches the baseline, and
  the included files are controlled.
- **Evidence:** The `sshd -T` output, the baseline, and the file permissions of the
  included files.
- **Remediation:** Correct the configuration and the included files, and re-read the
  effective configuration to confirm the change. Apply the change with a tested
  rollback, because a misconfiguration of the SSH daemon can lock every
  administrator out.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SSH-002 SSH Authentication Methods Are Restricted

- **Requirement:** The SSH daemon offers only the authentication methods the
  organisation's policy requires, direct root login is disabled, and the accounts
  permitted to authenticate are restricted to those that need SSH access.
- **Security Objective:** A password alone is not sufficient to obtain a shell, and
  the root account cannot be used remotely.
- **Risk:** Password authentication is phishable and is present in breach data. A
  daemon that offers it gives an attacker who has obtained a password a shell
  without any further control. Direct root login removes the separation between
  authentication and authorisation, so a single compromised credential yields full
  control of the host.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective configuration with `sshd -T` and confirm the value of
     `passwordauthentication`, `kbdinteractiveauthentication`,
     `pubkeyauthentication`, `gssapiauthentication`, `hostbasedauthentication`,
     `permitrootlogin`, `allowusers` and `allowgroups`.
  2. Confirm that password authentication is disabled, and that keyboard-interactive
     authentication is disabled unless it is used for multi-factor authentication.
  3. Confirm that direct root login is disabled, or that it is permitted only with a
     public key and never with a password.
  4. Confirm that the permitted accounts and groups are restricted to those that
     need SSH access, and that no unprivileged account is permitted.
  5. Confirm that the maximum number of authentication attempts and the login grace
     time are set.
- **Expected Result:** Only the required authentication methods are offered, direct
  root login is disabled, and the permitted accounts are restricted.
- **Evidence:** The effective SSH configuration.
- **Remediation:** Set the authentication methods, the root login policy and the
  account restrictions in the configuration, and re-read the effective
  configuration to confirm the change. Apply the change with a tested rollback, and
  confirm that a second administrator can still connect before removing the
  previous method.
- **References:** IETF RFC 4252, The Secure Shell (SSH) Authentication Protocol,
  Section 4 — <https://www.rfc-editor.org/info/rfc4252>; NIST SP 800-53 Rev. 5, IA-2,
  Identification and Authentication (Organizational Users) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, AC-6,
  Least Privilege — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SSH-003 The SSH Cryptographic Algorithms Are Current

- **Requirement:** The SSH daemon offers only the current key exchange, cipher,
  message authentication and host key algorithms, and offers no algorithm that is
  deprecated or that is known to be weak.
- **Security Objective:** The transport is protected by algorithms with no known
  weakness.
- **Risk:** The SSH daemon offers a wide set of algorithms, and the default
  configuration commonly still includes key exchange methods and ciphers that are
  deprecated. An attacker who can influence the negotiation can force the session
  onto a weaker algorithm.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective configuration with `sshd -T` and confirm the value of
     `kexalgorithms`, `ciphers`, `macs`, `hostkeyalgorithms` and
     `pubkeyacceptedalgorithms`.
  2. Confirm that no deprecated algorithm is offered: the `ssh-rsa` and `ssh-dss`
     public key algorithms, `diffie-hellman-group1-sha1`, the CBC-mode ciphers, and
     the HMAC-SHA-1 message authentication algorithms.
  3. Confirm that the host key algorithms include the `rsa-sha2` family and the
     elliptic curve algorithms, and that the host keys themselves are of adequate
     length.
  4. Confirm that the daemon's version matches the version the algorithm set was
     written for, and that a version change triggers a review.
- **Expected Result:** Only current algorithms are offered.
- **Evidence:** The effective SSH configuration.
- **Remediation:** Restrict the algorithm sets to the current ones, and re-read the
  effective configuration to confirm the change. Apply the change with a tested
  rollback, and confirm that a second administrator can still connect.
- **References:** IETF RFC 8332, Use of RSA Keys with SHA-256 and SHA-512 in the
  Secure Shell (SSH) Protocol, Section 3 —
  <https://www.rfc-editor.org/info/rfc8332>; IETF RFC 4253, The Secure Shell (SSH)
  Transport Layer Protocol, Section 7 —
  <https://www.rfc-editor.org/info/rfc4253>; NIST SP 800-131A Rev. 2, Transitioning
  Cryptographic Technologies —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

### LNX-SSH-004 SSH Forwarding and Optional Features Are Disabled

- **Requirement:** TCP forwarding, agent forwarding and X11 forwarding are disabled
  unless a documented requirement exists, and the forwarding features that are
  enabled are recorded.
- **Security Objective:** A client cannot use the SSH server to tunnel traffic into
  the network it protects.
- **Risk:** Forwarding features permit a client to reach services on the server's own
  network, and through it the internal network, without any of the network's access
  controls applying. A forwarding feature that is enabled by default is a feature
  that is usually on without anyone deciding that it should be.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective configuration with `sshd -T` and confirm the value of
     `allowtcpforwarding`, `allowagentforwarding` and `x11forwarding`.
  2. Confirm that each is disabled, or that it is enabled and recorded with the
     requirement and the compensating control.
  3. Confirm that `gatewayports` is disabled, so that a forwarded port is not bound
     to a remote address.
  4. Confirm that `permituserenvironment` is disabled, so that a client cannot set
     environment variables that alter the daemon's behaviour.
- **Expected Result:** The forwarding features are disabled unless a documented
  requirement exists.
- **Evidence:** The effective SSH configuration and the requirement record.
- **Remediation:** Disable the forwarding features in the configuration, and re-read
  the effective configuration to confirm the change. Where a feature is required,
  record the requirement and the compensating control.
- **References:** IETF RFC 4254, The Secure Shell (SSH) Connection Protocol,
  Section 7 — <https://www.rfc-editor.org/info/rfc4254>; NIST SP 800-53 Rev. 5, SC-7,
  Boundary Protection — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SSH-005 SSH Host Keys Are Protected and Rotated

- **Requirement:** The SSH host keys are stored with permissions that restrict read
  access to the root account, the host keys are rotated when the server's identity
  changes, and the host keys are not reused across servers.
- **Security Objective:** The host's identity on the network is protected, and a host
  key cannot be extracted by an unprivileged account.
- **Risk:** A host key that is readable by an unprivileged account can be extracted
  and used to impersonate the host. A host key that is reused across servers means
  that one compromised host yields the key for all of them.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the host key files. On OpenSSH, the keys are at
     `/etc/ssh/ssh_host_*_key`, and `stat -c '%a %U %G' /etc/ssh/ssh_host_*_key`
     reports the mode and owner; the mode must not grant read to group or other.
  2. Confirm that the host keys are not reused across servers, by comparing the
     public keys in `/etc/ssh/ssh_host_*_key.pub` with those of the other servers.
  3. Confirm the host key rotation procedure, and that the rotation is recorded.
  4. Confirm that the daemon's version matches the version the key algorithm set
     was written for.
- **Expected Result:** The host keys are protected, unique to the host, and rotated
  on a defined schedule.
- **Evidence:** The host key permissions, the public key comparison, and the
  rotation record.
- **Remediation:** Correct the host key permissions, and regenerate the host keys
  where they are shared or weak. Regenerating the host keys causes clients that have
  cached the old key to warn, so plan the rotation with the affected users.
- **References:** IETF RFC 4253, The Secure Shell (SSH) Transport Layer Protocol,
  Section 4 — <https://www.rfc-editor.org/info/rfc4253>; NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### LNX-SSH-006 SSH Connection Limits and Logging Are Configured

- **Requirement:** The SSH daemon limits the number of concurrent connections and the
  rate of authentication attempts, and logs authentication events, session
  establishment and session termination to the system log.
- **Security Objective:** A brute-force attack on SSH is detected and slowed, and
  every session is recorded.
- **Risk:** A daemon with no connection limit can be exhausted by connection
  attempts, and a daemon with no authentication rate limit permits unlimited
  guessing. A daemon that does not log cannot support an investigation.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective configuration with `sshd -T` and confirm the value of
     `maxsessions`, `maxstartups` and `loglevel`.
  2. Confirm that `maxstartups` is set, and that the value is appropriate for the
     host's capacity and its expected connection rate.
  3. Confirm that the log level is at least `VERBOSE`, so that the key fingerprint
     of each authentication attempt is recorded.
  4. Confirm that the daemon's log is forwarded to the central store, and that the
     forwarding is verified to be operating.
  5. Confirm that the log records the authentication attempts, the sessions
     established and the sessions terminated.
- **Expected Result:** The daemon limits connections and authentication attempts, and
  logs every session.
- **Evidence:** The effective SSH configuration and the log configuration.
- **Remediation:** Set the connection and startup limits and the log level, and
  confirm the log is forwarded. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SC-5, Denial-of-Service Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### LNX-SSH-007 SSH Access Is Restricted by Source Address

- **Requirement:** The SSH service is reachable only from the designated
  administrative source addresses, and the restriction is enforced by the host
  firewall or by the daemon's own access control, not only by the network.
- **Security Objective:** A host on the user or server network cannot reach the SSH
  service.
- **Risk:** A service that is reachable from the segments it serves is reachable from
  any compromised device on those segments. The SSH service is the highest-value
  target on the host.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the access control applied to the SSH service. On Linux, the
     `AllowUsers` and `AllowGroups` directives in `sshd_config` restrict the
     accounts, and the host firewall rule restricts the source addresses.
  2. Confirm that the permitted source addresses are on the management network, and
     that no user or server segment is permitted.
  3. Confirm that the restriction is enforced on the host rather than only at the
     network layer.
  4. Confirm that the host firewall rule and the daemon's access control agree.
- **Expected Result:** The SSH service is reachable only from the designated
  administrative sources.
- **Evidence:** The SSH daemon access control, the host firewall rule, and the
  management network routing.
- **Remediation:** Restrict the access control to the designated sources, and ensure
  the restriction is enforced on the host. Apply the change with a rollback, because
  restricting the source list while the administrator is connected from a non-listed
  address will terminate the session.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1,
  Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### LNX-SSH-008 The SSH Client Configuration Is Restricted

- **Requirement:** The SSH client on the server is configured so that it does not
  accept host keys from unknown hosts without verification, and does not forward
  credentials, and uses the current algorithms.
- **Security Objective:** A process on the host that uses SSH to reach another host
  does not weaken the security of the connection.
- **Risk:** The SSH client configuration is commonly left at its default, which
  permits the acceptance of a host key from a host that has not been seen before,
  and permits agent forwarding. A process that uses SSH with the default
  configuration is a process that can be redirected to an attacker-controlled host.
- **Applicability:** Applies to every Linux server that uses SSH as a client.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the client configuration. On OpenSSH, the client configuration is in
     `/etc/ssh/ssh_config` and `~/.ssh/config`, and `ssh -G <host>` reports the
     effective configuration for a host. The command requires no administrative
     privilege.
  2. Confirm that `StrictHostKeyChecking` is set to `accept-new` or `yes`, and that
     the `UserKnownHostsFile` is not disabled.
  3. Confirm that `ForwardAgent` is disabled, and that `ForwardX11` is disabled.
  4. Confirm that the client's algorithm set is the current one, and matches the
     server's.
- **Expected Result:** The SSH client verifies host keys, does not forward
  credentials, and uses current algorithms.
- **Evidence:** The effective client configuration.
- **Remediation:** Set the client configuration to verify host keys, disable
  forwarding, and use the current algorithms. Apply the change with a tested
  rollback, because a misconfiguration of the client can prevent the host from
  reaching its dependencies.
- **References:** IETF RFC 4253, The Secure Shell (SSH) Transport Layer Protocol,
  Section 7 — <https://www.rfc-editor.org/info/rfc4253>; IETF RFC 8332, Use of RSA Keys
  with SHA-256 and SHA-512 in the Secure Shell (SSH) Protocol —
  <https://www.rfc-editor.org/info/rfc8332>

### LNX-SSH-009 The SSH Daemon's Configuration Is Monitored for Change

- **Requirement:** The SSH daemon's configuration is compared against the recorded
  baseline at a defined interval, and a change is detected and reviewed, and the
  comparison covers the effective configuration rather than the file alone.
- **Security Objective:** A change to the SSH configuration is detected before it is
  relied upon.
- **Risk:** A change to the SSH configuration that is not detected becomes the new
  baseline, and the hardening is eventually absent without anyone knowing.
- **Applicability:** Applies to every Linux server that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the comparison runs at a defined interval, and that the result is
     delivered to a person who can act on it.
  2. Confirm that the comparison covers the effective configuration, by running
     `sshd -T` and comparing the output against the baseline.
  3. Confirm that a change to the configuration is detected, and that the detection
     produces a review.
  4. Confirm that the baseline is versioned, and that a change to it requires review.
- **Expected Result:** The SSH configuration is monitored for change, and a change is
  detected and reviewed.
- **Evidence:** The comparison tool configuration, the comparison results for the
  period, and the review record.
- **Remediation:** Configure the comparison tool to run `sshd -T` and compare the
  output against the baseline, and schedule it. Where a tool cannot be deployed,
  perform a manual review at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 2.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-SSH-001 | The Effective SSH Configuration Is Read and Verified | Required | NOT-TESTED | | | | |
| LNX-SSH-002 | SSH Authentication Methods Are Restricted | Required | NOT-TESTED | | | | |
| LNX-SSH-003 | The SSH Cryptographic Algorithms Are Current | Required | NOT-TESTED | | | | |
| LNX-SSH-004 | SSH Forwarding and Optional Features Are Disabled | Required | NOT-TESTED | | | | |
| LNX-SSH-005 | SSH Host Keys Are Protected and Rotated | Required | NOT-TESTED | | | | |
| LNX-SSH-006 | SSH Connection Limits and Logging Are Configured | Required | NOT-TESTED | | | | |
| LNX-SSH-007 | SSH Access Is Restricted by Source Address | Required | NOT-TESTED | | | | |
| LNX-SSH-008 | The SSH Client Configuration Is Restricted | Recommended | NOT-TESTED | | | | |
| LNX-SSH-009 | The SSH Daemon's Configuration Is Monitored for Change | Required | NOT-TESTED | | | | |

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

- IETF RFC 4252, _The Secure Shell (SSH) Authentication Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4252> — IETF Trust legal provisions
- IETF RFC 4253, _The Secure Shell (SSH) Transport Layer Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4253> — IETF Trust legal provisions
- IETF RFC 4254, _The Secure Shell (SSH) Connection Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4254> — IETF Trust legal provisions
- IETF RFC 8332, _Use of RSA Keys with SHA-256 and SHA-512 in the Secure Shell (SSH)
  Protocol_ (2018) — <https://www.rfc-editor.org/info/rfc8332> — IETF Trust legal
  provisions
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- NIST SP 800-131A Rev. 2, _Transitioning Cryptographic Technologies_ (2018) —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
