"""Health + session probe — the two routes every repo starts with."""

from __future__ import annotations

import sqlite3
from fastapi import APIRouter, Depends, Request

from ..deps import get_actor, get_db, get_request_id
from ..envelope import ok

router = APIRouter()


@router.get("/health")
def health(
    request: Request, conn: sqlite3.Connection = Depends(get_db)
) -> dict[str, object]:
    request_id = get_request_id(request)
    conn.execute("SELECT 1")
    return ok({"status": "ok"}, request_id)


@router.get("/me")
def me(request: Request) -> dict[str, object]:
    request_id = get_request_id(request)
    actor = get_actor(request)
    if actor is None:
        return ok(None, request_id)
    return ok(
        {
            "id": actor.user_id,
            "role": actor.role,
            "tenant_id": actor.tenant_id,
        },
        request_id,
    )
