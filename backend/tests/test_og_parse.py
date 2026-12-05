from __future__ import annotations

import pytest

from app.og import fetch_open_graph


@pytest.mark.asyncio
async def test_parses_og_tags(monkeypatch: pytest.MonkeyPatch):
    html = (
        "<html><head>"
        '<meta property="og:title" content="Mug" />'
        '<meta property="og:image" content="https://cdn.example/img.jpg" />'
        '<meta property="og:description" content="White mug" />'
        "</head></html>"
    ).encode("utf-8")

    async def fake_download(url: str):
        return 200, {"content-type": "text/html"}, html, url

    monkeypatch.setattr("app.og.validate_public_url", lambda url: url)
    monkeypatch.setattr("app.og._download", fake_download)

    result = await fetch_open_graph("https://shop.example/product/1")
    assert result.ok is True
    assert result.title == "Mug"
    assert result.image == "https://cdn.example/img.jpg"
    assert result.description == "White mug"
