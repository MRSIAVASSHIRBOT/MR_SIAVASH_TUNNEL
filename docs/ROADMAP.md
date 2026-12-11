# Development Roadmap

**Current phase:** Phase 1 — Windows local-client foundation.

## Phase 0 — Product and security foundation
- [ ] Approve PRD and MVP boundaries.
- [ ] Approve architecture and platform support matrix.
- [ ] Review threat model and privacy rules.
- [ ] Select desktop framework and packaging.
- [ ] Select project license and contribution policy.
- [ ] Define API contracts only if a control plane is confirmed.
- [ ] Define test plan and release acceptance criteria.

**Exit gate:** documented decisions, reviewed security boundaries, and a testable MVP specification.

## Phase 1 — Windows local-client proof of concept
- [x] Repository scaffold and development environment.
- [x] Profile parser and validator.
- [x] Redaction and safe diagnostics.
- [x] Local metadata catalog that deliberately does not persist profile secrets.
- [x] Local validation API with sanitized request errors.
- [x] CI coverage on Python 3.11, 3.12, and 3.13.
- [ ] Platform tunnel adapter using official WireGuard components.
- [ ] Connection state machine based on observed OS state.
- [ ] Unit and Windows integration tests.

**Exit gate:** safe import, activation, deactivation, and failure handling on a supported Windows test machine.

## Phase 2 — Windows MVP
- [ ] User interface and profile management.
- [ ] OS-backed secret storage.
- [ ] Installer, upgrade, and uninstall.
- [ ] Accessibility and usability review.
- [ ] Security review and release candidate.

**Exit gate:** acceptance tests pass and no unresolved critical/high security findings.

## Phase 3 — Optional self-hosted control plane
- [ ] Confirm product need and deployment model.
- [ ] Device enrollment and revocation.
- [ ] Authentication, authorization, and rate limiting.
- [ ] Minimal metadata schema and retention controls.
- [ ] API integration and isolation tests.

**Exit gate:** security review of all remote trust boundaries.

## Phase 4 — Android
- [ ] Confirm Android scope and support policy.
- [ ] Use official WireGuard Android components.
- [ ] Implement profile lifecycle and platform state.
- [ ] Device-specific security and lifecycle testing.

## Phase 5 — Public product readiness
- [ ] License and contribution governance.
- [ ] Signed builds and release provenance.
- [ ] Vulnerability reporting and incident response.
- [ ] Documentation, support policy, and compatibility matrix.
- [ ] Independent security assessment where feasible.

## Deferred
- HUB_AI integration until core interfaces and trust boundaries are stable.
- Public relay/server network and billing until legal, operational, and security models are separately reviewed.
