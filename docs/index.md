# NaaB Security Checklist

**A research-backed, verifiable cybersecurity checklist knowledge base.**

This is the documentation site. It covers twenty security domains, the controls planned
for each, the technology and environment profiles that assemble those controls, the
standards mappings that trace them, and the reference registry that records where every
standard stands.

The repository's front door — the project introduction, the contribution process, the code
of conduct, the security policy, the changelog and the licence notices — is in the
repository root, not here.

## Where to start

| If you want to… | Go to |
|---|---|
| Understand the model, the priorities and the assessment statuses | [Overview](00-overview/index.md) |
| Find the controls for a system or environment | [Profiles](profiles/index.md) |
| Find the controls for a technology area | [Security Domains](00-overview/index.md) |
| Trace a control to an external standard | [Standards Mappings](mappings/index.md) |
| Check which version of a standard is current | [References](references/index.md) |
| Write a checklist or a control | [Authoring a Checklist](00-overview/contributing-checklist.md) |
| See what is planned and what is published | [Roadmap](00-overview/roadmap.md) |

## The shape of a control

Every control in this knowledge base states a testable requirement, the exact procedure to
verify it, the expected result, the evidence to collect, how to remediate a failure, and
the authoritative source it comes from — with the version and the exact requirement
identifier.

The four axes are kept separate on purpose:

| Axis | Values |
|---|---|
| **Priority** | `Required` · `Recommended` · `Advanced` |
| **Risk** | The consequence of not meeting the requirement |
| **Applicability** | When the control binds |
| **Assessment status** | `PASS` · `FAIL` · `PARTIAL` · `NOT-TESTED` · `N/A` |

## Current state

The knowledge base is being built domain by domain. Every domain index records its own
honest development status, and no checklist is published before its content is real. See
the [Roadmap](00-overview/roadmap.md) for the plan and the
[Phase 0 architecture report](00-overview/phase-0-architecture.md) for the research and
design decisions behind it.

---

*NaaB Security Checklist. Project-authored documentation under CC BY-SA 4.0; the
validation tooling under Apache-2.0; third-party material retains its original licence.
See `LICENSE` and `THIRD_PARTY_NOTICES.md` in the repository root.*
