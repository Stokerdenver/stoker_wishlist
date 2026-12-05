from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class WishlistCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    hide_reservations: bool = True


class WishlistCreated(BaseModel):
    id: str
    title: str
    edit_key: str
    hide_reservations: bool
    public_path: str
    admin_path: str


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    url: str | None = Field(default=None, max_length=2000)
    price_approx: float | None = Field(default=None, ge=0)
    currency: str = Field(default="RUB", max_length=8)
    note: str | None = Field(default=None, max_length=1000)
    image_url: str | None = Field(default=None, max_length=2000)


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    url: str | None = Field(default=None, max_length=2000)
    price_approx: float | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=8)
    note: str | None = Field(default=None, max_length=1000)
    image_url: str | None = Field(default=None, max_length=2000)


class ItemPublic(BaseModel):
    id: str
    title: str
    url: str | None
    price_approx: float | None
    currency: str
    note: str | None
    image_url: str | None
    reserved: bool
    reserved_by: str | None = None


class ItemAdmin(BaseModel):
    id: str
    title: str
    url: str | None
    price_approx: float | None
    currency: str
    note: str | None
    image_url: str | None
    reserved: bool | None = None
    reserved_by: str | None = None
    reserved_at: str | None = None


class WishlistPublic(BaseModel):
    id: str
    title: str
    items: list[ItemPublic]


class WishlistAdmin(BaseModel):
    id: str
    title: str
    hide_reservations: bool
    items: list[ItemAdmin]


class ReserveRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class ReserveResponse(BaseModel):
    reserve_token: str
    reserved_by: str


class OgRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2000)


class OgResponse(BaseModel):
    ok: bool
    url: str
    title: str | None = None
    image: str | None = None
    description: str | None = None
    error: str | None = None
    details: dict[str, Any] | None = None


class Message(BaseModel):
    detail: str
