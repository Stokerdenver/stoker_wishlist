from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from app.db import get_db
from app.rate_limit import limiter
from app.schemas import (
    ItemAdmin,
    ItemCreate,
    ItemPublic,
    ItemUpdate,
    WishlistAdmin,
    WishlistCreate,
    WishlistCreated,
    WishlistPublic,
)
from app.security import verify_secret
from app import services

router = APIRouter(prefix="/api", tags=["wishlists"])


@router.post("/wishlists", response_model=WishlistCreated)
@limiter.limit("20/minute")
async def create_wishlist(request: Request, body: WishlistCreate, db=Depends(get_db)):
    created = await services.create_wishlist(db, body.title, body.hide_reservations)
    return WishlistCreated(**created)


@router.get("/wishlists/{wishlist_id}", response_model=WishlistPublic)
async def get_public_wishlist(wishlist_id: str, db=Depends(get_db)):
    wishlist = await services.get_wishlist_or_404(db, wishlist_id)
    items = await services.list_items(db, wishlist_id)
    return WishlistPublic(
        id=wishlist["id"],
        title=wishlist["title"],
        items=[ItemPublic(**services.item_public_view(i)) for i in items],
    )


@router.get("/wishlists/{wishlist_id}/admin", response_model=WishlistAdmin)
async def get_admin_wishlist(
    wishlist_id: str,
    db=Depends(get_db),
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
):
    wishlist = await services.get_wishlist_or_404(db, wishlist_id)
    if not x_edit_key or not verify_secret(x_edit_key, wishlist["edit_key_hash"]):
        raise HTTPException(status_code=401, detail="Неверный или отсутствующий ключ редактирования")
    hide = bool(wishlist["hide_reservations"])
    items = await services.list_items(db, wishlist_id)
    return WishlistAdmin(
        id=wishlist["id"],
        title=wishlist["title"],
        hide_reservations=hide,
        items=[ItemAdmin(**services.item_admin_view(i, hide)) for i in items],
    )


@router.post("/wishlists/{wishlist_id}/items", response_model=ItemAdmin)
async def create_item(
    wishlist_id: str,
    body: ItemCreate,
    db=Depends(get_db),
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
):
    wishlist = await services.get_wishlist_or_404(db, wishlist_id)
    if not x_edit_key or not verify_secret(x_edit_key, wishlist["edit_key_hash"]):
        raise HTTPException(status_code=401, detail="Неверный или отсутствующий ключ редактирования")
    item = await services.add_item(db, wishlist_id, body.model_dump())
    hide = bool(wishlist["hide_reservations"])
    return ItemAdmin(**services.item_admin_view(item, hide))


@router.patch("/wishlists/{wishlist_id}/items/{item_id}", response_model=ItemAdmin)
async def patch_item(
    wishlist_id: str,
    item_id: str,
    body: ItemUpdate,
    db=Depends(get_db),
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
):
    wishlist = await services.get_wishlist_or_404(db, wishlist_id)
    if not x_edit_key or not verify_secret(x_edit_key, wishlist["edit_key_hash"]):
        raise HTTPException(status_code=401, detail="Неверный или отсутствующий ключ редактирования")
    payload = body.model_dump(exclude_unset=True)
    item = await services.update_item(db, wishlist_id, item_id, payload)
    hide = bool(wishlist["hide_reservations"])
    return ItemAdmin(**services.item_admin_view(item, hide))


@router.delete("/wishlists/{wishlist_id}/items/{item_id}")
async def remove_item(
    wishlist_id: str,
    item_id: str,
    db=Depends(get_db),
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
):
    wishlist = await services.get_wishlist_or_404(db, wishlist_id)
    if not x_edit_key or not verify_secret(x_edit_key, wishlist["edit_key_hash"]):
        raise HTTPException(status_code=401, detail="Неверный или отсутствующий ключ редактирования")
    await services.delete_item(db, wishlist_id, item_id)
    return {"detail": "Удалено"}
