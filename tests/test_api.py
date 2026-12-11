from fastapi.testclient import TestClient

from tunnel.api import app

client = TestClient(app)

VALID_PROFILE = """\
[Interface]
PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
Address = 10.0.0.2/32

[Peer]
PublicKey = BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=
AllowedIPs = 10.0.0.0/24
"""


def test_health_endpoint():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_validate_endpoint_returns_metadata_only():
    response = client.post(
        "/v1/profiles/validate",
        json={"profile_text": VALID_PROFILE},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["peer_count"] == 1
    assert "profile_text" not in data
    assert "private_key" not in data


def test_validate_endpoint_does_not_echo_invalid_input():
    secret = "PRIVATE-USER-INPUT-SHOULD-NOT-BE-ECHOED"
    response = client.post(
        "/v1/profiles/validate",
        json={"profile_text": secret},
    )
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert secret not in response.text


def test_validate_endpoint_rejects_extra_fields():
    response = client.post(
        "/v1/profiles/validate",
        json={"profile_text": VALID_PROFILE, "unexpected": "value"},
    )
    assert response.status_code == 422
    assert "unexpected" not in response.text
    assert "unexpected" not in response.text


def test_validate_endpoint_enforces_input_limit():
    response = client.post(
        "/v1/profiles/validate",
        json={"profile_text": "x" * (64 * 1024 + 1)},
    )
    assert response.status_code == 422



def test_oversized_secret_is_not_echoed_in_validation_error():
    secret = "SENSITIVE-" + ("x" * (64 * 1024))
    response = client.post(
        "/v1/profiles/validate",
        json={"profile_text": secret},
    )
    assert response.status_code == 422
    assert secret not in response.text
    assert "SENSITIVE-" not in response.text
