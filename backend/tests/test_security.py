from __future__ import annotations

import pytest
from httpx import AsyncClient

from app.security import hash_secret, verify_secret


def test_hash_is_not_plaintext():
    key = "super-secret-edit-key-value"
    hashed = hash_secret(key)
    assert hashed != key
    assert key not in hashed
    assert len(hashed) == 64
    assert verify_secret(key, hashed)
    assert not verify_secret("wrong", hashed)


@pytest.mark.asyncio
async def test_edit_key_not_stored_plaintext(client: AsyncClient, tmp_path):
    resp = await client.post(
        "/api/wishlists",
        json={"title": "ДР", "hide_reservations": True},
    )
    assert resp.status_code == 200
    data = resp.json()
    edit_key = data["edit_key"]
    wishlist_id = data["id"]

    from app.config import get_settings
    import aiosqlite

    db_path = get_settings().database_path
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT edit_key_hash FROM wishlists WHERE id = ?", (wishlist_id,))
        row = await cur.fetchone()
        assert row is not None
        stored = row["edit_key_hash"]
        assert stored != edit_key
        assert edit_key not in stored
        assert stored == hash_secret(edit_key)
