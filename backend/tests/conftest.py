from __future__ import annotations

import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Use isolated DB before app imports settings cache
TEST_DB = Path("/tmp/wishlist-test.db")
os.environ["DATABASE_PATH"] = str(TEST_DB)
os.environ["CORS_ORIGINS"] = "http://test"


@pytest.fixture(autouse=True)
def _clean_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    from app.config import get_settings

    get_settings.cache_clear()
    settings = get_settings()
    settings.database_path = db_path
    yield
    get_settings.cache_clear()
    if db_path.exists():
        db_path.unlink()


@pytest_asyncio.fixture
async def client(_clean_db) -> AsyncIterator[AsyncClient]:
    from app.db import init_db
    from app.main import app

    await init_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
