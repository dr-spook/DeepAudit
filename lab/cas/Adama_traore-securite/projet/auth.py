"""Authentification par jeton HMAC signé."""

import hashlib
import hmac
import sqlite3
from typing import Any

import config


def make_token(user_id: int) -> str:
    payload = str(user_id)
    sig = hmac.new(
        config.API_SECRET_KEY.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"{payload}.{sig}"


def verify_token(token: str) -> int | None:
    if "." not in token:
        return None
    payload, sig = token.split(".", 1)
    if not payload.isdigit():
        return None
    expected = hmac.new(
        config.API_SECRET_KEY.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return int(payload)


def get_current_user(conn: sqlite3.Connection, auth_header: str | None) -> dict[str, Any] | None:
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ", 1)[1].strip()
    user_id = verify_token(token)
    if user_id is None:
        return None
    row = conn.execute("SELECT id, email, role FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def compute_export_checksum(content: str) -> str:
    """Empreinte de contrôle d'intégrité pour les exports CSV."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()
