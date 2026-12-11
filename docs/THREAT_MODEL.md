# Threat Model

**Status:** Initial draft. This is not a completed security audit.

## 1. Security objectives

- Preserve confidentiality and integrity of tunnel configuration and credentials.
- Prevent unauthorized device enrollment or control.
- Avoid exposing private keys and sensitive connection metadata.
- Prevent the UI from reporting a state that the operating system has not confirmed.
- Limit the impact of compromised client, API, or build dependencies.

## 2. Assets

- WireGuard private keys and preshared keys.
- User-provided tunnel configurations.
- Device identity and enrollment credentials.
- API tokens and session credentials, if a control plane is introduced.
- Local profile metadata.
- Release signing keys and build credentials.
- Minimal operational logs.

## 3. Adversaries and failure sources

- Malicious or compromised network peers.
- Malicious configuration files or API responses.
- Unauthorized local processes or users.
- Stolen device or exposed backup.
- Compromised dependencies, CI credentials, or release pipeline.
- Accidental disclosure through logs, screenshots, support bundles, or telemetry.
- Misconfiguration and platform service failure.

## 4. Trust boundaries

1. Imported profile to parser.
2. UI process to privileged tunnel adapter.
3. Client to optional remote API.
4. API to database.
5. Client device to remote peer.
6. Source repository to CI and release artifacts.

## 5. Threats and mitigations

| Threat | Mitigation |
|---|---|
| Private key disclosure | OS-backed secret storage; never log or commit secrets |
| Malicious profile input | Strict parser, allowlisted options, validation, safe preview |
| Unauthorized local control | Narrow IPC, OS access controls, least privilege |
| API account takeover | Strong authentication, scoped tokens, revocation, rate limits |
| Cross-device data exposure | Per-device authorization and isolation |
| Stale or false connection state | Read actual platform state; explicit unknown/error states |
| Dependency compromise | Pin dependencies, review updates, scan and document provenance |
| CI/release compromise | Least-privilege CI, protected secrets, signed artifacts |
| Metadata overcollection | Data minimization, short retention, telemetry opt-in |
| DNS or route misconfiguration | Documented tests and truthful limitations; no unsupported guarantees |

## 6. Privacy rules

- Never collect browsing history.
- Do not store traffic contents.
- Keep telemetry disabled by default.
- Redact keys, tokens, full configuration text, and sensitive endpoint details from logs.
- Define retention before enabling any remote audit or health reporting.
- Provide users a clear way to inspect and remove local profiles.

## 7. Security verification

Before MVP release:
- Parser fuzzing and malformed-input tests.
- Secret-redaction tests.
- Permission-boundary review.
- Authentication and authorization tests for any API.
- Dependency and license review.
- Windows tunnel lifecycle and failure-recovery tests.
- Independent review of critical security-sensitive code.

## 8. Residual risks and limitations

A VPN does not make a user anonymous, eliminate endpoint compromise, or guarantee access to every service. DNS, routing, operating-system behavior, provider policy, and remote service policy can affect results. Security claims must be limited to tested behavior.

## 9. Incident response

- Publish a security contact before public releases.
- Define a process for reporting, triaging, fixing, and disclosing vulnerabilities.
- Support revocation and replacement of compromised device credentials.
- Preserve only the minimum evidence required for incident response.
