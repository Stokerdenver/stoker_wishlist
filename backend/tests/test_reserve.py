from __future__ import annotations

import asyncio

import pytest
from httpx import AsyncClient


async def _create_item(client: AsyncClient) -> tuple[str, str, str]:
    created = await client.post(
        "/api/wishlists",
        json={"title": "Список", "hide_reservations": False},
    )
    assert created.status_code == 200
    data = created.json()
    wishlist_id = data["id"]
    edit_key = data["edit_key"]
    item_resp = await client.post(
        f"/api/wishlists/{wishlist_id}/items",
        headers={"X-Edit-Key": edit_key},
        json={"title": "Книга", "url": "https://example.com/book", "price_approx": 500},
    )
    assert item_resp.status_code == 200
    return wishlist_id, edit_key, item_resp.json()["id"]


@pytest.mark.asyncio
async def test_atomic_reserve_conflict(client: AsyncClient):
    _, _, item_id = await _create_item(client)

    first = await client.post(f"/api/items/{item_id}/reserve", json={"name": "Аня"})
    assert first.status_code == 200
    assert "reserve_token" in first.json()
    token = first.json()["reserve_token"]

    second = await client.post(f"/api/items/{item_id}/reserve", json={"name": "Боря"})
    assert second.status_code == 409
    assert "уже забронирован" in second.json()["detail"].lower() or "забронирован" in second.json()["detail"]

    # Unreserve with token works
    cleared = await client.delete(
        f"/api/items/{item_id}/reserve",
        headers={"X-Reserve-Token": token},
    )
    assert cleared.status_code == 200

    # Stranger without token cannot clear after re-reserve
    again = await client.post(f"/api/items/{item_id}/reserve", json={"name": "Вика"})
    assert again.status_code == 200
    denied = await client.delete(f"/api/items/{item_id}/reserve")
    assert denied.status_code == 401


@pytest.mark.asyncio
async def test_hide_reservations_from_owner(client: AsyncClient):
    created = await client.post(
        "/api/wishlists",
        json={"title": "Сюрприз", "hide_reservations": True},
    )
    data = created.json()
    edit_key = data["edit_key"]
    wishlist_id = data["id"]
    item = await client.post(
        f"/api/wishlists/{wishlist_id}/items",
        headers={"X-Edit-Key": edit_key},
        json={"title": "Наушники"},
    )
    item_id = item.json()["id"]
    await client.post(f"/api/items/{item_id}/reserve", json={"name": "Гость"})

    public = await client.get(f"/api/wishlists/{wishlist_id}")
    assert public.json()["items"][0]["reserved"] is True
    assert public.json()["items"][0]["reserved_by"] == "Гость"

    admin = await client.get(
        f"/api/wishlists/{wishlist_id}/admin",
        headers={"X-Edit-Key": edit_key},
    )
    assert admin.status_code == 200
    admin_item = admin.json()["items"][0]
    assert admin_item["reserved"] is None
    assert admin_item["reserved_by"] is None
