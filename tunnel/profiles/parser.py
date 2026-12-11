"""Strict, non-activating parser for a limited WireGuard profile subset.

Private key material is checked for presence but never returned in parsed objects,
summaries, or error messages. This module does not apply profiles or change routes.
"""
from __future__ import annotations

import base64
import binascii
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
    try:
        decoded = base64.b64decode(value, validate=True)
    except binascii.Error as exc:
        raise ProfileError(f"{field} is not valid Base64.") from exc
    if len(decoded) != 32:
        raise ProfileError(f"{field} must decode to exactly 32 bytes.")



def _bounded_integer(value: str, field: str, minimum: int, maximum: int) -> int:
    """Parse a bounded decimal integer without exposing huge-int edge cases."""
    if not value.isascii() or not value.isdigit() or len(value) > len(str(maximum)):
        raise ProfileError(f"{field} must be an integer from {minimum} to {maximum}.")
    parsed = int(value)
    if not minimum <= parsed <= maximum:
        raise ProfileError(f"{field} must be an integer from {minimum} to {maximum}.")
    return parsed


def _parse_dns_list(value: str) -> list[str]:
    """Validate DNS server addresses as IP addresses, not IP networks."""
    parts = [part.strip() for part in value.split(",")]
    if not parts or any(not part for part in parts):
        raise ProfileError("DNS contains an empty value.")
    try:
        for part in parts:
            ipaddress.ip_address(part)
    except ValueError as exc:
        raise ProfileError("DNS contains an invalid IP address.") from exc
    return parts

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



def _validate_endpoint(value: str) -> None:
    """Validate a WireGuard endpoint host and port without resolving DNS."""
    if value.startswith("["):
        closing = value.find("]")
        if closing < 0 or value[closing + 1 : closing + 2] != ":":
            raise ProfileError("Peer Endpoint has an invalid host:port format.")
        host = value[1:closing]
        port_text = value[closing + 2 :]
        try:
            ipaddress.IPv6Address(host)
        except ValueError as exc:
            raise ProfileError("Peer Endpoint has an invalid IPv6 address.") from exc
    else:
        if value.count(":") != 1:
            raise ProfileError("Peer Endpoint has an invalid host:port format.")
        host, port_text = value.rsplit(":", 1)
        try:
            ipaddress.ip_address(host)
        except ValueError:
            if re.fullmatch(r"[0-9.]+", host):
                raise ProfileError("Peer Endpoint has an invalid IP address.")
            label = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
            hostname = r"(?=.{1,253}\Z)" + label + rf"(?:\.{label})*\.?"
            if not re.fullmatch(hostname, host):
                raise ProfileError("Peer Endpoint has an invalid hostname.")
    if not port_text.isdigit() or not 1 <= int(port_text) <= 65535:
        raise ProfileError("Peer Endpoint port must be an integer from 1 to 65535.")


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
            raise ProfileError(f"Unsupported directive at line {line_number}.")
        if key in current:
            raise ProfileError(f"Duplicate directive at line {line_number}.")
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
        _parse_dns_list(interface["DNS"])
    if "MTU" in interface:
        _bounded_integer(interface["MTU"], "MTU", 576, 65535)
    if "ListenPort" in interface:
        _bounded_integer(interface["ListenPort"], "ListenPort", 1, 65535)
    if "SaveConfig" in interface and interface["SaveConfig"].lower() not in {"true", "false"}:
        raise ProfileError("SaveConfig must be true or false.")
    if "Table" in interface and interface["Table"].lower() not in {"auto", "off"}:
        _bounded_integer(interface["Table"], "Table", 1, 4294967295)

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
            _validate_endpoint(peer["Endpoint"])
            has_endpoint = True
        if "PersistentKeepalive" in peer:
            _bounded_integer(peer["PersistentKeepalive"], "PersistentKeepalive", 0, 65535)

    return ProfileSummary(
        address_count=len(addresses),
        peer_count=len(peers),
        has_dns="DNS" in interface,
        has_endpoint=has_endpoint,
        has_preshared_key=has_preshared_key,
    )
