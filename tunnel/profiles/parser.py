"""Strict, non-activating parser for a limited WireGuard profile subset.

Private key material is checked for presence but never returned in parsed objects,
summaries, or error messages. This module does not apply profiles or change routes.
"""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from typing import Final

_KEY_RE: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9+/]{43}=$")
_ALLOWED_INTERFACE: Final[set[str]] = {
    "PrivateKey", "Address", "DNS", "MTU", "ListenPort", "Table", "SaveConfig"
}
_ALLOWED_PEER: Final[set[str]] = {
    "PublicKey", "PresharedKey", "AllowedIPs", "Endpoint", "PersistentKeepalive"
}


class ProfileError(ValueError):
    """Raised when a profile is malformed or contains unsupported directives."""


@dataclass(frozen=True, slots=True)
class ProfileSummary:
    """Non-secret profile metadata safe for display."""

    address_count: int
    peer_count: int
    has_dns: bool
    has_endpoint: bool
    has_preshared_key: bool


def _validate_key(value: str, field: str) -> None:
    if not _KEY_RE.fullmatch(value):
        raise ProfileError(f"{field} must be a 32-byte Base64-encoded key.")


def _parse_ip_list(value: str, field: str) -> list[str]:
    parts = [part.strip() for part in value.split(",")]
    if not parts or any(not part for part in parts):
        raise ProfileError(f"{field} contains an empty value.")
    try:
        for part in parts:
            ipaddress.ip_interface(part) if field == "Address" else ipaddress.ip_network(part, strict=False)
    except ValueError as exc:
        raise ProfileError(f"{field} contains an invalid IP value.") from exc
    return parts


def parse_profile(text: str) -> ProfileSummary:
    """Validate a deliberately small profile subset without retaining secret values."""
    if not isinstance(text, str) or not text.strip():
        raise ProfileError("Profile is empty.")
    if len(text) > 64 * 1024:
        raise ProfileError("Profile exceeds the 64 KiB size limit.")

    sections: list[tuple[str, dict[str, str]]] = []
    current_name: str | None = None
    current: dict[str, str] = {}

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            if current_name is not None:
                sections.append((current_name, current))
            current_name = line[1:-1].strip()
            if current_name not in {"Interface", "Peer"}:
                raise ProfileError(f"Unsupported section at line {line_number}.")
            current = {}
            continue
        if current_name is None or "=" not in line:
            raise ProfileError(f"Malformed directive at line {line_number}.")
        key, value = (part.strip() for part in line.split("=", 1))
        allowed = _ALLOWED_INTERFACE if current_name == "Interface" else _ALLOWED_PEER
        if key not in allowed:
            raise ProfileError(f"Unsupported directive '{key}' at line {line_number}.")
        if key in current:
            raise ProfileError(f"Duplicate directive '{key}' at line {line_number}.")
        if not value:
            raise ProfileError(f"Empty value for '{key}' at line {line_number}.")
        current[key] = value

    if current_name is not None:
        sections.append((current_name, current))

    interfaces = [values for name, values in sections if name == "Interface"]
    peers = [values for name, values in sections if name == "Peer"]
    if len(interfaces) != 1:
        raise ProfileError("Profile must contain exactly one Interface section.")
    if not peers:
        raise ProfileError("Profile must contain at least one Peer section.")

    interface = interfaces[0]
    if "PrivateKey" not in interface or "Address" not in interface:
        raise ProfileError("Interface must include PrivateKey and Address.")
    _validate_key(interface["PrivateKey"], "PrivateKey")
    addresses = _parse_ip_list(interface["Address"], "Address")

    if "DNS" in interface:
        _parse_ip_list(interface["DNS"], "DNS")
    if "MTU" in interface and not interface["MTU"].isdigit():
        raise ProfileError("MTU must be a positive integer.")
    if "ListenPort" in interface and not interface["ListenPort"].isdigit():
        raise ProfileError("ListenPort must be an integer.")

    has_endpoint = False
    has_preshared_key = False
    for peer in peers:
        if "PublicKey" not in peer or "AllowedIPs" not in peer:
            raise ProfileError("Each Peer must include PublicKey and AllowedIPs.")
        _validate_key(peer["PublicKey"], "PublicKey")
        _parse_ip_list(peer["AllowedIPs"], "AllowedIPs")
        if "PresharedKey" in peer:
            _validate_key(peer["PresharedKey"], "PresharedKey")
            has_preshared_key = True
        if "Endpoint" in peer:
            endpoint = peer["Endpoint"]
            if not re.fullmatch(r"[A-Za-z0-9.:[\]-]+:\d{1,5}", endpoint):
                raise ProfileError("Peer Endpoint has an invalid host:port format.")
            port = int(endpoint.rsplit(":", 1)[1])
            if not 1 <= port <= 65535:
                raise ProfileError("Peer Endpoint port is out of range.")
            has_endpoint = True
        if "PersistentKeepalive" in peer:
            value = peer["PersistentKeepalive"]
            if not value.isdigit() or int(value) > 65535:
                raise ProfileError("PersistentKeepalive must be an integer from 0 to 65535.")

    return ProfileSummary(
        address_count=len(addresses),
        peer_count=len(peers),
        has_dns="DNS" in interface,
        has_endpoint=has_endpoint,
        has_preshared_key=has_preshared_key,
    )
