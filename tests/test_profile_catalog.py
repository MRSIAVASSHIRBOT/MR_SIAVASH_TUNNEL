import sqlite3

import pytest

from tunnel.profiles.catalog import CatalogError, ProfileCatalog

VALID_PROFILE = """\
[Interface]
PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
Address = 10.0.0.2/32

[Peer]
PublicKey = BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=
AllowedIPs = 10.0.0.0/24
"""


def test_catalog_add_list_get_and_remove(tmp_path):
    catalog = ProfileCatalog(tmp_path / "profiles.sqlite3")
    created = catalog.add_profile("Home", VALID_PROFILE)

    assert created.name == "Home"
    assert created.peer_count == 1
    assert catalog.get_profile(created.profile_id) == created
    assert catalog.list_profiles() == [created]
    assert catalog.remove_profile(created.profile_id) is True
    assert catalog.get_profile(created.profile_id) is None
    assert catalog.remove_profile(created.profile_id) is False


def test_catalog_rejects_duplicate_names_case_insensitively(tmp_path):
    catalog = ProfileCatalog(tmp_path / "profiles.sqlite3")
    catalog.add_profile("Home", VALID_PROFILE)

    with pytest.raises(CatalogError, match="already exists"):
        catalog.add_profile("home", VALID_PROFILE)


def test_catalog_rejects_invalid_profile_without_persisting(tmp_path):
    database = tmp_path / "profiles.sqlite3"
    catalog = ProfileCatalog(database)

    with pytest.raises(ValueError):
        catalog.add_profile("Broken", "not a valid profile")

    assert catalog.list_profiles() == []


def test_catalog_never_persists_profile_secrets_or_raw_text(tmp_path):
    database = tmp_path / "profiles.sqlite3"
    catalog = ProfileCatalog(database)
    catalog.add_profile("Home", VALID_PROFILE)

    with sqlite3.connect(database) as connection:
        stored = " ".join(
            str(value)
            for row in connection.execute("SELECT * FROM profile_catalog")
            for value in row
        )

    assert "AAAAAAAAAAAAAAAA" not in stored
    assert "BBBBBBBBBBBBBBBB" not in stored
    assert "PrivateKey" not in stored
    assert "AllowedIPs" not in stored


def test_catalog_validates_display_name(tmp_path):
    catalog = ProfileCatalog(tmp_path / "profiles.sqlite3")

    with pytest.raises(CatalogError):
        catalog.add_profile(" " * 3, VALID_PROFILE)

    with pytest.raises(CatalogError):
        catalog.add_profile("x" * 81, VALID_PROFILE)
