# Profile Catalog

The local profile catalog stores display metadata for validated profiles in SQLite.

## Current behavior

- Validates imported profile text before creating a catalog record.
- Stores a generated profile ID, display name, creation timestamp, and non-secret summary flags/counts.
- Supports listing, lookup, and removal of catalog records.
- Rejects duplicate display names without regard to case.
- Uses SQL parameters for values.

## Important security boundary

The catalog deliberately does **not** persist raw profile text, private keys, preshared keys, peer public keys, endpoints, or IP values. This is intentional until a separately reviewed platform-backed secret-storage layer is implemented.

Consequently, a catalog entry is not yet a usable tunnel configuration and cannot connect or activate a tunnel. Do not treat metadata cataloging as profile backup.

## Example

```python
from tunnel.profiles import ProfileCatalog

catalog = ProfileCatalog("./data/profile-catalog.sqlite3")
record = catalog.add_profile("Home", profile_text)
print(record.profile_id, record.name, record.peer_count)
for item in catalog.list_profiles():
    print(item.name, item.address_count, item.has_dns)
catalog.remove_profile(record.profile_id)
```

Pass profile text from a trusted local input path. Do not log it, print it, include it in crash reports, or send it to remote services.

## Not implemented

- OS-backed secret storage (Windows Credential Manager / DPAPI integration).
- Encrypted profile import/export or profile restoration.
- WireGuard activation, routing, DNS changes, or privileged service control.
- GUI.