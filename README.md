# MR_SIAVASH_TUNNEL

An open-source, privacy-focused network connectivity product built around established standards and auditable components.

> **Project status:** Phase 1 — Windows local-client foundation in progress. The repository currently contains a non-activating profile parser, a metadata-only SQLite catalog, a loopback-oriented validation API, and automated tests. No Windows GUI, OS secret storage, tunnel activation, server deployment, or production-ready security claims exist yet.

## Project goals

- Provide a clear, maintainable client for managing authorized secure network connections.
- Reuse established, independently reviewed networking components instead of inventing cryptography.
- Keep the control plane separate from the data plane.
- Protect private keys and minimize collection of connection metadata.
- Support Windows first, with Android considered for a later milestone.
- Build toward a responsibly maintainable public product.

## Initial architecture

- **Data plane:** WireGuard, using official platform-supported components.
- **Control plane:** Python and FastAPI for device enrollment, configuration lifecycle, policy, and health reporting.
- **Initial metadata store:** SQLite for local development; PostgreSQL may be evaluated for hosted deployments.
- **Desktop:** Windows-first client; UI framework remains an architecture decision until the MVP constraints are validated.
- **Quality:** automated tests, dependency review, reproducible builds, and documented release criteria.

## Repository map

- `docs/PRD.md` — product requirements and MVP scope
- `docs/ARCHITECTURE.md` — system boundaries and component design
- `docs/THREAT_MODEL.md` — assets, trust boundaries, threats, and mitigations
- `docs/ROADMAP.md` — phased delivery and acceptance gates
- `docs/decisions/` — architecture decision records

## Non-goals for the initial MVP

- Creating a new cryptographic protocol.
- Operating a global VPN network or promising universal reachability.
- Collecting browsing history or selling user data.
- Circumventing access controls or violating applicable laws or service terms.
- Claiming anonymity or security guarantees that have not been independently tested.

## Development principles

1. Inspect before changing; preserve existing work.
2. Prefer official upstream components and pinned, reviewed dependencies.
3. Never commit private keys, credentials, production configs, or personal connection logs.
4. Make security-sensitive actions explicit and auditable.
5. Test failure states, not only the happy path.
6. Do not label a phase complete without evidence.

## Status

See [Roadmap](docs/ROADMAP.md) and [Product Requirements](docs/PRD.md).

## License

A public repository is not automatically open-source licensed. The project license is intentionally undecided and must be selected before public distribution or reuse terms are claimed.
