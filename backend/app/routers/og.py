from __future__ import annotations

from fastapi import APIRouter, Request

from app.og import fetch_open_graph
from app.rate_limit import limiter
from app.schemas import OgRequest, OgResponse

router = APIRouter(prefix="/api", tags=["og"])


@router.post("/og", response_model=OgResponse)
@limiter.limit("40/minute")
async def open_graph(request: Request, body: OgRequest):
    return await fetch_open_graph(body.url)
