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



def test_catalog_closes_connections_after_each_operation(tmp_path, monkeypatch):
    catalog = ProfileCatalog(tmp_path / "profiles.sqlite3")
    opened = []
    original_connect = catalog._connect

    def tracked_connect():
        connection = original_connect()
        opened.append(connection)
        return connection

    monkeypatch.setattr(catalog, "_connect", tracked_connect)
    created = catalog.add_profile("Home", VALID_PROFILE)
    catalog.list_profiles()
    catalog.get_profile(created.profile_id)
    catalog.remove_profile(created.profile_id)

    assert len(opened) == 4
    for connection in opened:
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            connection.execute("SELECT 1")
