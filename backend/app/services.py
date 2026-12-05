from __future__ import annotations

import uuid
from typing import Any

import aiosqlite
from fastapi import HTTPException, status

from app.security import (
    generate_edit_key,
    generate_public_id,
    generate_reserve_token,
    hash_secret,
    verify_secret,
)


def row_to_dict(row: aiosqlite.Row) -> dict[str, Any]:
    return dict(row)


async def create_wishlist(
    db: aiosqlite.Connection,
    title: str,
    hide_reservations: bool,
) -> dict[str, Any]:
    edit_key = generate_edit_key()
    for _ in range(8):
        public_id = generate_public_id(9)
        try:
            await db.execute(
                """
                INSERT INTO wishlists (id, title, edit_key_hash, hide_reservations)
                VALUES (?, ?, ?, ?)
                """,
                (public_id, title.strip(), hash_secret(edit_key), 1 if hide_reservations else 0),
            )
            await db.commit()
            return {
                "id": public_id,
                "title": title.strip(),
                "edit_key": edit_key,
                "hide_reservations": hide_reservations,
                "public_path": f"/w/{public_id}",
                "admin_path": f"/w/{public_id}/edit",
            }
        except aiosqlite.IntegrityError:
            continue
    raise HTTPException(status_code=500, detail="Не удалось создать идентификатор вишлиста")


async def get_wishlist_or_404(db: aiosqlite.Connection, wishlist_id: str) -> dict[str, Any]:
    cursor = await db.execute("SELECT * FROM wishlists WHERE id = ?", (wishlist_id,))
    row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Вишлист не найден")
    return row_to_dict(row)


async def list_items(db: aiosqlite.Connection, wishlist_id: str) -> list[dict[str, Any]]:
    cursor = await db.execute(
        """
        SELECT * FROM items
        WHERE wishlist_id = ?
        ORDER BY datetime(created_at) ASC
        """,
        (wishlist_id,),
    )
    rows = await cursor.fetchall()
    return [row_to_dict(r) for r in rows]


def item_public_view(item: dict[str, Any]) -> dict[str, Any]:
    reserved = bool(item.get("reserved_by"))
    return {
        "id": item["id"],
        "title": item["title"],
        "url": item.get("url"),
        "price_approx": item.get("price_approx"),
        "currency": item.get("currency") or "RUB",
        "note": item.get("note"),
        "image_url": item.get("image_url"),
        "reserved": reserved,
        "reserved_by": item.get("reserved_by") if reserved else None,
    }


def item_admin_view(item: dict[str, Any], hide_reservations: bool) -> dict[str, Any]:
    base = {
        "id": item["id"],
        "title": item["title"],
        "url": item.get("url"),
        "price_approx": item.get("price_approx"),
        "currency": item.get("currency") or "RUB",
        "note": item.get("note"),
        "image_url": item.get("image_url"),
    }
    if hide_reservations:
        base["reserved"] = None
        base["reserved_by"] = None
        base["reserved_at"] = None
    else:
        reserved = bool(item.get("reserved_by"))
        base["reserved"] = reserved
        base["reserved_by"] = item.get("reserved_by") if reserved else None
        base["reserved_at"] = item.get("reserved_at") if reserved else None
    return base


async def add_item(
    db: aiosqlite.Connection,
    wishlist_id: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    item_id = str(uuid.uuid4())
    await db.execute(
        """
        INSERT INTO items (
            id, wishlist_id, title, url, price_approx, currency, note, image_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            item_id,
            wishlist_id,
            payload["title"].strip(),
            (payload.get("url") or None),
            payload.get("price_approx"),
            payload.get("currency") or "RUB",
            payload.get("note"),
            payload.get("image_url"),
        ),
    )
    await db.commit()
    cursor = await db.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    row = await cursor.fetchone()
    return row_to_dict(row)


async def update_item(
    db: aiosqlite.Connection,
    wishlist_id: str,
    item_id: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    cursor = await db.execute(
        "SELECT * FROM items WHERE id = ? AND wishlist_id = ?",
        (item_id, wishlist_id),
    )
    existing = await cursor.fetchone()
    if not existing:
        raise HTTPException(status_code=404, detail="Подарок не найден")
    current = row_to_dict(existing)

    fields = {
        "title": payload.get("title", current["title"]),
        "url": payload["url"] if "url" in payload else current["url"],
        "price_approx": payload["price_approx"] if "price_approx" in payload else current["price_approx"],
        "currency": payload.get("currency", current["currency"]) or "RUB",
        "note": payload["note"] if "note" in payload else current["note"],
        "image_url": payload["image_url"] if "image_url" in payload else current["image_url"],
    }
    if fields["title"] is not None:
        fields["title"] = str(fields["title"]).strip()

    await db.execute(
        """
        UPDATE items
        SET title = ?, url = ?, price_approx = ?, currency = ?, note = ?, image_url = ?,
            updated_at = datetime('now')
        WHERE id = ? AND wishlist_id = ?
        """,
        (
            fields["title"],
            fields["url"],
            fields["price_approx"],
            fields["currency"],
            fields["note"],
            fields["image_url"],
            item_id,
            wishlist_id,
        ),
    )
    await db.commit()
    cursor = await db.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    row = await cursor.fetchone()
    return row_to_dict(row)


async def delete_item(db: aiosqlite.Connection, wishlist_id: str, item_id: str) -> None:
    cursor = await db.execute(
        "DELETE FROM items WHERE id = ? AND wishlist_id = ?",
        (item_id, wishlist_id),
    )
    await db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Подарок не найден")


async def reserve_item(db: aiosqlite.Connection, item_id: str, name: str) -> dict[str, str]:
    token = generate_reserve_token()
    token_hash = hash_secret(token)
    cursor = await db.execute(
        """
        UPDATE items
        SET reserved_by = ?, reserve_token_hash = ?, reserved_at = datetime('now'),
            updated_at = datetime('now')
        WHERE id = ? AND reserved_by IS NULL
        """,
        (name.strip(), token_hash, item_id),
    )
    await db.commit()
    if cursor.rowcount == 0:
        # Distinguish missing vs already reserved
        check = await db.execute("SELECT reserved_by FROM items WHERE id = ?", (item_id,))
        row = await check.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Подарок не найден")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Этот подарок уже забронирован",
        )
    return {"reserve_token": token, "reserved_by": name.strip()}


async def unreserve_item(
    db: aiosqlite.Connection,
    item_id: str,
    *,
    reserve_token: str | None = None,
    edit_key: str | None = None,
) -> None:
    cursor = await db.execute(
        """
        SELECT items.*, wishlists.edit_key_hash
        FROM items
        JOIN wishlists ON wishlists.id = items.wishlist_id
        WHERE items.id = ?
        """,
        (item_id,),
    )
    row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Подарок не найден")
    item = row_to_dict(row)
    if not item.get("reserved_by"):
        raise HTTPException(status_code=400, detail="Подарок не забронирован")

    allowed = False
    if edit_key and verify_secret(edit_key, item["edit_key_hash"]):
        allowed = True
    if reserve_token and verify_secret(reserve_token, item.get("reserve_token_hash")):
        allowed = True
    if not allowed:
        raise HTTPException(
            status_code=401,
            detail="Нужен токен брони или ключ редактирования",
        )

    await db.execute(
        """
        UPDATE items
        SET reserved_by = NULL, reserve_token_hash = NULL, reserved_at = NULL,
            updated_at = datetime('now')
        WHERE id = ?
        """,
        (item_id,),
    )
    await db.commit()
