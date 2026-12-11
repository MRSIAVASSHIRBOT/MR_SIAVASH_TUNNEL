# System Architecture

**Status:** Initial proposal — subject to validation during Phase 0.

## 1. Architecture principles

- Reuse WireGuard and official platform integrations; do not implement cryptography.
- Separate control plane (management) from data plane (packet transport).
- Keep platform-specific operations behind a narrow adapter.
- Default to local-first operation and minimal metadata.
- Treat configuration files, API input, and remote responses as untrusted.
- Keep secrets out of logs, telemetry, crash reports, and source control.

## 2. Logical components

```text
+------------------------------------------------------+
|                  Client Applications                 |
|             Windows MVP | Android later             |
+---------------------------+--------------------------+
                            |
                  Local, authenticated IPC
                            |
+---------------------------v--------------------------+
|                    Client Core                       |
| Profile validation | State machine | Diagnostics     |
| Secret-store adapter | Platform tunnel adapter       |
+---------------------------+--------------------------+
                            |
                  Official platform integration
                            |
+---------------------------v--------------------------+
|                WireGuard Data Plane                  |
|         Encrypted tunnel to authorized peer          |
+------------------------------------------------------+

       Optional future self-hosted control plane
+------------------------------------------------------+
| FastAPI | Device enrollment | Policy | Config lifecycle|
| Audit metadata (minimized) | Health checks             |
+---------------------------+--------------------------+
                            |
                    SQLite (development)
                    PostgreSQL (later evaluation)
```

## 3. Control plane vs data plane

**Data plane:** WireGuard handles encrypted packet transport. The product must use supported upstream components and must not modify cryptographic behavior.

**Control plane:** Optional management services handle device enrollment, profile lifecycle, authorization, and non-sensitive operational metadata. The control plane must not need access to users' private keys.

The initial Windows MVP should first prove a safe local client workflow. A hosted control plane is not a prerequisite for connecting to a user-managed endpoint.

## 4. Proposed repository modules

- `apps/desktop`: desktop shell and user interface.
- `apps/android`: future Android client; not part of MVP.
- `backend/api`: optional management API.
- `backend/identity`: authentication and device identity.
- `backend/devices`: enrollment and revocation.
- `backend/monitoring`: minimized health data.
- `core/profiles`: parsing, validation, and redaction.
- `core/platform`: OS-specific tunnel and secret-store adapters.
- `core/state`: connection state machine.
- `security`: threat model, security policy, and review records.
- `tests`: unit, integration, and platform acceptance tests.

## 5. Key flows

### Import profile
1. User selects a profile.
2. Parser treats all content as untrusted input.
3. Validate syntax and supported options.
4. Show a redacted summary and warnings.
5. Store secrets only through the supported OS secret facility where applicable.
6. Persist the non-secret profile metadata.

### Activate connection
1. Verify profile selection and user authorization.
2. Ask the platform adapter to activate the official WireGuard integration.
3. Read back actual platform state.
4. Update UI only from observed state.
5. Redact sensitive details from diagnostics.

### Revoke/remove profile
1. Stop the associated tunnel if active.
2. Remove local profile metadata and protected secrets according to the user's request.
3. Verify the profile is no longer available to the client.
4. Record only non-sensitive audit metadata if auditing is enabled.

## 6. Trust boundaries

- UI to privileged platform service.
- Client to local operating system.
- Client to optional control-plane API.
- Control plane to database.
- Device to remote WireGuard peer.
- Build and release pipeline to end-user binaries.

Each boundary requires authentication/authorization appropriate to its role, input validation, and explicit error handling.

## 7. Technology choices: provisional

| Concern | Candidate | Status |
|---|---|---|
| Tunnel | WireGuard official components | Selected direction |
| API | Python + FastAPI | Proposed |
| Local metadata | SQLite | Proposed |
| Hosted metadata | PostgreSQL | Deferred |
| Windows UI | To be evaluated | Open |
| Android | Official WireGuard Android integration | Later |
| CI | GitHub Actions | Proposed |
| Tests | Pytest + platform integration tests | Proposed |

## 8. Operational requirements

- Signed releases and a documented update trust model.
- Dependency pinning and vulnerability review.
- No secrets in CI logs or build artifacts.
- Reproducible or verifiable build process where practical.
- Explicit supported-platform matrix.
- Documented uninstall and recovery process.

## 9. Architecture decisions still open

- Desktop framework and privilege boundary.
- Whether a separate Windows service is necessary.
- Exact secret-storage mechanism and threat assumptions.
- API authentication model if a hosted control plane is added.
- Database schema and retention policy.
- License, contribution, and release governance.
