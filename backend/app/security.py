from __future__ import annotations

import hashlib
import hmac
import secrets
import string

PUBLIC_ID_ALPHABET = string.ascii_letters + string.digits


def generate_public_id(length: int = 9) -> str:
    return "".join(secrets.choice(PUBLIC_ID_ALPHABET) for _ in range(length))


def generate_edit_key() -> str:
    return secrets.token_urlsafe(32)


def generate_reserve_token() -> str:
    return secrets.token_urlsafe(24)


def hash_secret(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def verify_secret(value: str, hashed: str | None) -> bool:
    if not hashed:
        return False
    return hmac.compare_digest(hash_secret(value), hashed)
