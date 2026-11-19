"""Request-scoped dependencies: database connection, session actor, guards."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import Depends, Request

from shared.auth import Actor, read_session_token
from shared.auth.session import COOKIE_NAME
from shared.db import connect

from .errors import ApiException
from .settings import settings


def get_db_path() -> Path:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    return settings.data_dir / "app.db"


def get_db() -> Iterator[sqlite3.Connection]:
    conn = connect(get_db_path())
    try:
        yield conn
    finally:
        conn.close()


def get_actor(request: Request) -> Actor | None:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    payload = read_session_token(token, secret=settings.session_secret)
    if not payload:
        return None
    return Actor(
        user_id=str(payload.get("u") or ""),
        role=str(payload.get("r") or ""),
        tenant_id=payload.get("t") if payload.get("t") else None,  # type: ignore[arg-type]
    )


def require_actor(actor: Actor | None = Depends(get_actor)) -> Actor:
    if actor is None:
        raise ApiException("unauthenticated", "Sign in required", status=401)
    return actor


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


_CORPUS_DIR = Path(__file__).resolve().parent.parent / "corpus" / "fastapi"


def get_store() -> Iterator["Store"]:
    """One Store per request on the corpus DB; ingests on first use."""
    from docs_answer.store import Store

    db = settings.data_dir / "docs_answer.db"
    store = Store(db)
    try:
        if store.stats()["documents"] == 0:
            store.ingest(_CORPUS_DIR, licence="MIT", snapshot_date="2026-11-19")
        yield store
    finally:
        store.conn.close()
