from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import aiosqlite

from app.config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS wishlists (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    edit_key_hash TEXT NOT NULL,
    hide_reservations INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,
    wishlist_id TEXT NOT NULL REFERENCES wishlists(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    url TEXT,
    price_approx REAL,
    currency TEXT NOT NULL DEFAULT 'RUB',
    note TEXT,
    image_url TEXT,
    reserved_by TEXT,
    reserve_token_hash TEXT,
    reserved_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_items_wishlist ON items(wishlist_id);
"""


def _db_path() -> Path:
    settings = get_settings()
    path = settings.database_path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


async def get_db() -> AsyncIterator[aiosqlite.Connection]:
    db = await aiosqlite.connect(_db_path())
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
    finally:
        await db.close()


async def init_db() -> None:
    path = _db_path()
    async with aiosqlite.connect(path) as db:
        await db.executescript(SCHEMA)
        await db.commit()


async def connect_db(path: Path | None = None) -> aiosqlite.Connection:
    db_path = path or _db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(db_path)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA foreign_keys = ON")
    await db.executescript(SCHEMA)
    await db.commit()
    return db
