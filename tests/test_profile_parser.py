import pytest

from tunnel.profiles import ProfileError, parse_profile


VALID_PROFILE = """[Interface]
PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
Address = 10.0.0.2/32
DNS = 1.1.1.1

[Peer]
PublicKey = BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=
AllowedIPs = 10.0.0.0/24
Endpoint = vpn.example.test:51820
PersistentKeepalive = 25
"""


def test_valid_profile_returns_only_non_secret_summary():
    summary = parse_profile(VALID_PROFILE)
    assert summary.address_count == 1
    assert summary.peer_count == 1
    assert summary.has_dns is True
    assert summary.has_endpoint is True
    assert not hasattr(summary, "private_key")


@pytest.mark.parametrize(
    "profile",
    [
        "",
        "[Interface]\nAddress=10.0.0.2/32",
        VALID_PROFILE.replace("Address = 10.0.0.2/32", "Address = not-an-ip"),
        VALID_PROFILE.replace("PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=", "PrivateKey = secret"),
        VALID_PROFILE.replace("AllowedIPs = 10.0.0.0/24", "AllowedIPs = invalid"),
        VALID_PROFILE + "\n[Peer]\nPublicKey=bad\nAllowedIPs=0.0.0.0/0",
        VALID_PROFILE.replace("Endpoint = vpn.example.test:51820", "Endpoint = vpn.example.test:99999"),
    ],
)
def test_invalid_profiles_are_rejected(profile):
    with pytest.raises(ProfileError):
        parse_profile(profile)


def test_unknown_directives_are_rejected():
    with pytest.raises(ProfileError, match="Unsupported directive"):
        parse_profile(VALID_PROFILE.replace("DNS = 1.1.1.1", "UnknownOption = yes"))

 
def test_private_key_is_not_exposed_in_summary_representation():
    summary = parse_profile(VALID_PROFILE)
    assert "AAAAAAAA" not in repr(summary)


def test_oversized_profile_is_rejected():
    with pytest.raises(ProfileError, match="64 KiB"):
        parse_profile(VALID_PROFILE + (" " * (64 * 1024)))



@pytest.mark.parametrize(
    "endpoint",
    [
        "[not-ipv6]:51820",
        "invalid host:51820",
        "vpn.example.test:0",
        "vpn.example.test:65536",
        "2001:db8::1:51820",
        "999.999.999.999:51820",
        "bad..domain.example:51820",
        "_service.example:51820",
        ("a" * 64) + ".example:51820",
    ],
)
def test_invalid_endpoint_hosts_and_ports_are_rejected(endpoint):
    profile = VALID_PROFILE.replace("vpn.example.test:51820", endpoint)
    with pytest.raises(ProfileError):
        parse_profile(profile)


def test_bracketed_ipv6_endpoint_is_accepted():
    profile = VALID_PROFILE.replace(
        "vpn.example.test:51820",
        "[2001:db8::1]:51820",
    )
    summary = parse_profile(profile)
    assert summary.has_endpoint is True

@pytest.mark.parametrize(
    "profile",
    [
        VALID_PROFILE.replace("DNS = 1.1.1.1", "DNS = 1.1.1.1/24"),
        VALID_PROFILE.replace("Endpoint = vpn.example.test:51820", "Endpoint = vpn.example.test:" + ("9" * 5000)),
        VALID_PROFILE.replace("PersistentKeepalive = 25", "PersistentKeepalive = " + ("9" * 5000)),
        VALID_PROFILE.replace("Address = 10.0.0.2/32", "Address = 10.0.0.2/32\nMTU = " + ("9" * 5000)),
    ],
)
def test_invalid_or_unbounded_numeric_and_dns_values_are_rejected(profile):
    with pytest.raises(ProfileError):
        parse_profile(profile)


def test_numeric_table_identifier_is_bounded():
    profile = VALID_PROFILE.replace(
        "Address = 10.0.0.2/32",
        "Address = 10.0.0.2/32\nTable = 4294967296",
    )
    with pytest.raises(ProfileError, match="Table"):
        parse_profile(profile)

