"""Local validation API for MR_SIAVASH_TUNNEL.

This API validates user-supplied profile text only. It never activates tunnels,
changes routes, persists profile secrets, or logs request bodies. Run it bound
to loopback only; do not expose this development API to an untrusted network.
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from tunnel.profiles import ProfileError, parse_profile

app = FastAPI(
    title="MR_SIAVASH_TUNNEL Local API",
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
)


@app.exception_handler(RequestValidationError)
async def sanitized_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return validation details without echoing potentially sensitive request input."""
    safe_errors = [
        {"loc": error.get("loc", ()), "msg": error.get("msg", "Invalid request."),
         "type": error.get("type", "value_error")}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": safe_errors})


class ProfileValidationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile_text: str = Field(min_length=1, max_length=64 * 1024)


class ProfileValidationResponse(BaseModel):
    valid: bool
    address_count: int | None = None
    peer_count: int | None = None
    has_dns: bool | None = None
    has_endpoint: bool | None = None
    has_preshared_key: bool | None = None
    error: str | None = None


@app.get("/healthz")
def health() -> dict[str, str]:
    """Return process health without exposing host or network details."""
    return {"status": "ok"}


@app.post("/v1/profiles/validate", response_model=ProfileValidationResponse)
def validate_profile(request: ProfileValidationRequest) -> ProfileValidationResponse:
    """Validate a profile and return metadata only; never echo supplied content."""
    try:
        summary = parse_profile(request.profile_text)
    except ProfileError as exc:
        return ProfileValidationResponse(valid=False, error=str(exc))

    return ProfileValidationResponse(
        valid=True,
        address_count=summary.address_count,
        peer_count=summary.peer_count,
        has_dns=summary.has_dns,
        has_endpoint=summary.has_endpoint,
        has_preshared_key=summary.has_preshared_key,
    )
