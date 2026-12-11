"""Local catalog for validated profile metadata.

Only non-secret metadata is persisted. Raw WireGuard profile text, private keys,
preshared keys, endpoints, and peer public keys are deliberately not stored.
This catalog cannot activate a tunnel.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator
from uuid import uuid4

from tunnel.profiles.parser import parse_profile


class CatalogError(ValueError):
    """Raised when a catalog operation cannot be completed safely."""


@dataclass(frozen=True, slots=True)
class ProfileRecord:
    """Non-secret profile metadata suitable for a local profile list."""

    profile_id: str
    name: str
    created_at: str
    address_count: int
    peer_count: int
    has_dns: bool
    has_endpoint: bool
    has_preshared_key: bool


class ProfileCatalog:
    """SQLite metadata catalog. The caller chooses a local database path."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS profile_catalog (
                    profile_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    created_at TEXT NOT NULL,
                    address_count INTEGER NOT NULL,
                    peer_count INTEGER NOT NULL,
                    has_dns INTEGER NOT NULL,
                    has_endpoint INTEGER NOT NULL,
                    has_preshared_key INTEGER NOT NULL
                )
                """
            )

    @staticmethod
    def _record(row: sqlite3.Row) -> ProfileRecord:
        return ProfileRecord(
            profile_id=row["profile_id"],
            name=row["name"],
            created_at=row["created_at"],
            address_count=row["address_count"],
            peer_count=row["peer_count"],
            has_dns=bool(row["has_dns"]),
            has_endpoint=bool(row["has_endpoint"]),
            has_preshared_key=bool(row["has_preshared_key"]),
        )

    def add_profile(self, name: str, profile_text: str) -> ProfileRecord:
        """Validate profile text and store only its safe summary."""
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
            raise CatalogError("Profile name must contain 1 to 80 characters.")

        summary = parse_profile(profile_text)
        record = ProfileRecord(
            profile_id=str(uuid4()),
            name=name.strip(),
            created_at=datetime.now(timezone.utc).isoformat(),
            address_count=summary.address_count,
            peer_count=summary.peer_count,
            has_dns=summary.has_dns,
            has_endpoint=summary.has_endpoint,
            has_preshared_key=summary.has_preshared_key,
        )
        try:
            with self._connection() as connection:
                connection.execute(
                    """
                    INSERT INTO profile_catalog (
                        profile_id, name, created_at, address_count, peer_count,
                        has_dns, has_endpoint, has_preshared_key
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record.profile_id, record.name, record.created_at,
                        record.address_count, record.peer_count, int(record.has_dns),
                        int(record.has_endpoint), int(record.has_preshared_key),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise CatalogError("A profile with this name already exists.") from exc
        return record

    def list_profiles(self) -> list[ProfileRecord]:
        """Return profile metadata ordered by most recently added."""
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM profile_catalog ORDER BY created_at DESC, name COLLATE NOCASE"
            ).fetchall()
        return [self._record(row) for row in rows]

    def get_profile(self, profile_id: str) -> ProfileRecord | None:
        """Return one metadata record, or None when it does not exist."""
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM profile_catalog WHERE profile_id = ?", (profile_id,)
            ).fetchone()
        return self._record(row) if row is not None else None

    def remove_profile(self, profile_id: str) -> bool:
        """Remove one metadata record. No network or OS configuration is changed."""
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM profile_catalog WHERE profile_id = ?", (profile_id,)
            )
        return cursor.rowcount == 1
