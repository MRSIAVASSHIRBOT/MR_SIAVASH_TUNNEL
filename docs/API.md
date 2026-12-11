# Local Validation API

**Status:** Development-only API for validating profile syntax.

## Safety boundary

This API only validates a profile and returns non-secret metadata. It does not activate or deactivate a tunnel, change routes or DNS, persist profile contents, or provide authentication.

The API is intended for local development only. Bind it to loopback (127.0.0.1) and never expose it to a LAN, public interface, reverse proxy, or the internet. It is not a production service.

## Install

```bash
python -m pip install -e ".[dev]"
```

## Run locally

```bash
uvicorn tunnel.api:app --host 127.0.0.1 --port 8765
```

The optional API dependency set includes FastAPI. Install with `.[api]` if only the API extra is needed.

## Endpoints

### GET /healthz

Returns process health only.

### POST /v1/profiles/validate

Request JSON contains a single `profile_text` string. The API limits profile text to 64 KiB, rejects extra JSON fields, and returns validity plus non-secret metadata. It never returns the submitted profile text or key values.

## Production blockers

Before any network-exposed deployment, the API needs a reviewed authentication and authorization model, origin protections appropriate to its client, request-size enforcement at the server boundary, rate limiting, secure transport, an audit and retention policy, and a security review. Do not expose this development API as-is.