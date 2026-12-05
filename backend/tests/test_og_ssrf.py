from __future__ import annotations

import pytest
from httpx import AsyncClient

from app.og import validate_public_url


def test_rejects_loopback_literal():
    with pytest.raises(ValueError, match="частн|служебн|хост"):
        validate_public_url("http://127.0.0.1/latest/meta-data")


def test_rejects_private_literal():
    with pytest.raises(ValueError, match="частн|служебн"):
        validate_public_url("http://192.168.1.10/admin")


def test_rejects_metadata_link_local():
    with pytest.raises(ValueError, match="частн|служебн"):
        validate_public_url("http://169.254.169.254/latest/meta-data")


def test_rejects_localhost_name():
    with pytest.raises(ValueError):
        validate_public_url("http://localhost:8000/secret")


def test_rejects_file_scheme():
    with pytest.raises(ValueError, match="http"):
        validate_public_url("file:///etc/passwd")


@pytest.mark.asyncio
async def test_og_endpoint_blocks_private_ip(client: AsyncClient):
    resp = await client.post("/api/og", json={"url": "http://127.0.0.1/"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is False
    assert body["error"]
