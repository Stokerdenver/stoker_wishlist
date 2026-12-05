from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import get_settings
from app.schemas import OgResponse

BLOCKED_HOSTS = {
    "localhost",
    "metadata.google.internal",
    "metadata.google",
}


def _is_blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def validate_public_url(url: str) -> str:
    """Return normalized URL or raise ValueError if SSRF-unsafe."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Разрешены только http и https")
    if not parsed.hostname:
        raise ValueError("В URL нет хоста")
    host = parsed.hostname.lower().rstrip(".")
    if host in BLOCKED_HOSTS or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Этот хост недоступен для OG-запроса")
    if parsed.username or parsed.password:
        raise ValueError("URL с учётными данными запрещён")

    # Literal IP in hostname
    try:
        literal = ipaddress.ip_address(host)
        if _is_blocked_ip(literal):
            raise ValueError("Запрещён доступ к частным или служебным адресам")
    except ValueError as exc:
        if "Запрещён" in str(exc):
            raise
        # not a literal IP — resolve DNS
        try:
            infos = socket.getaddrinfo(
                host,
                parsed.port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror as gai_exc:
            raise ValueError("Не удалось разрешить имя хоста") from gai_exc
        if not infos:
            raise ValueError("Не удалось разрешить имя хоста") from None
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if _is_blocked_ip(ip):
                raise ValueError("Запрещён доступ к частным или служебным адресам")

    return parsed._replace(fragment="").geturl()


async def _download(url: str) -> tuple[int, dict[str, str], bytes, str]:
    settings = get_settings()
    headers = {
        "User-Agent": "WishlistBot/1.0 (+local; OpenGraph preview)",
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
    }
    timeout = httpx.Timeout(settings.og_timeout_seconds)
    async with httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=False,
        trust_env=False,
    ) as client:
        async with client.stream("GET", url, headers=headers) as response:
            content = bytearray()
            async for chunk in response.aiter_bytes():
                content.extend(chunk)
                if len(content) > settings.og_max_bytes:
                    raise ValueError("Ответ страницы слишком большой")
            header_map = {k.lower(): v for k, v in response.headers.items()}
            return response.status_code, header_map, bytes(content), str(response.url)


async def fetch_open_graph(url: str) -> OgResponse:
    try:
        current = validate_public_url(url)
    except ValueError as exc:
        return OgResponse(ok=False, url=url, error=str(exc))

    redirects = 0
    visited: set[str] = set()
    status = 0
    headers: dict[str, str] = {}
    body = b""
    final_url = current

    try:
        while True:
            if current in visited:
                return OgResponse(ok=False, url=url, error="Циклический редирект")
            visited.add(current)
            current = validate_public_url(current)
            status, headers, body, final_url = await _download(current)
            if status in {301, 302, 303, 307, 308}:
                location = headers.get("location")
                if not location:
                    return OgResponse(ok=False, url=url, error="Редирект без Location")
                next_url = urljoin(current, location)
                redirects += 1
                if redirects > 5:
                    return OgResponse(ok=False, url=url, error="Слишком много редиректов")
                current = next_url
                continue
            if status >= 400:
                return OgResponse(
                    ok=False,
                    url=url,
                    error=f"Страница ответила кодом {status}",
                )
            break
    except ValueError as exc:
        return OgResponse(ok=False, url=url, error=str(exc))
    except httpx.TimeoutException:
        return OgResponse(ok=False, url=url, error="Таймаут при загрузке страницы")
    except httpx.HTTPError:
        return OgResponse(ok=False, url=url, error="Не удалось загрузить страницу")

    html = body.decode("utf-8", errors="replace")
    soup = BeautifulSoup(html, "html.parser")

    def meta(*keys: str) -> str | None:
        for key in keys:
            tag = soup.find("meta", property=key) or soup.find("meta", attrs={"name": key})
            if tag and tag.get("content"):
                value = str(tag["content"]).strip()
                if value:
                    return value
        return None

    title = meta("og:title")
    if not title and soup.title and soup.title.string:
        title = soup.title.string.strip()
    image = meta("og:image", "og:image:url", "twitter:image")
    description = meta("og:description", "description", "twitter:description")

    if image:
        image = urljoin(final_url, image)
        try:
            validate_public_url(image)
        except ValueError:
            image = None

    if not title and not image:
        return OgResponse(
            ok=False,
            url=url,
            error="На странице нет подходящих Open Graph тегов",
        )

    return OgResponse(
        ok=True,
        url=final_url,
        title=title,
        image=image,
        description=description,
    )
