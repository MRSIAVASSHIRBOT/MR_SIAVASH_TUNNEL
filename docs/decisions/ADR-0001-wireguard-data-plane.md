# ADR-0001: Reuse WireGuard for the data plane

- **Status:** Proposed
- **Date:** 2026-12-11
- **Decision owners:** Project maintainers

## Context

The product needs secure network transport. Designing and maintaining a new cryptographic protocol would create unnecessary security risk and a large long-term maintenance burden.

## Decision

Use WireGuard and official, supported platform components for the data plane. Keep product-specific profile management, diagnostics, and optional device management outside the cryptographic implementation.

## Consequences

### Positive
- Reuses an established protocol and ecosystem.
- Avoids custom cryptography.
- Allows platform-specific integration behind a stable adapter.
- Reduces the amount of security-sensitive code maintained by this project.

### Trade-offs
- Platform integration and packaging still require careful testing.
- WireGuard does not itself provide a complete account, billing, device-management, or hosted control-plane product.
- Compatibility and behavior depend on supported upstream components and operating systems.

## Revisit when

- The Windows MVP validates actual integration constraints.
- Upstream support or licensing changes materially.
- A platform requirement cannot be met through supported official components.

## References

- https://www.wireguard.com/
- https://github.com/WireGuard
