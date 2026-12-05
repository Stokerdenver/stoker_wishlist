from __future__ import annotations

from fastapi import Header, HTTPException, status

from app.security import verify_secret


async def require_edit_key(
    edit_key_hash: str,
    x_edit_key: str | None = Header(default=None, alias="X-Edit-Key"),
) -> str:
    if not x_edit_key or not verify_secret(x_edit_key, edit_key_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный или отсутствующий ключ редактирования",
        )
    return x_edit_key
