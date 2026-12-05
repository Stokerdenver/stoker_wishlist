from __future__ import annotations

from fastapi import APIRouter, Depends, Header, Request

from app.db import get_db
from app.rate_limit import limiter
from app.schemas import Message, ReserveRequest, ReserveResponse
from app import services

router = APIRouter(prefix="/api", tags=["items"])


@router.post("/items/{item_id}/reserve", response_model=ReserveResponse)
@limiter.limit("30/minute")
async def reserve(
    request: Request,
    item_id: str,
    body: ReserveRequest,
    db=Depends(get_db),
):
    result = await services.reserve_item(db, item_id, body.name)
    return ReserveResponse(**result)


@router.delete("/items/{item_id}/reserve", response_model=Message)
async def unreserve(
    item_id: str,
    db=Depends(get_db),
    x_reserve_token: str | None = Header(default=None, alias="X-Reserve-Token"),
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
):
    await services.unreserve_item(
        db,
        item_id,
        reserve_token=x_reserve_token,
        edit_key=x_edit_key,
    )
    return Message(detail="Бронь снята")
