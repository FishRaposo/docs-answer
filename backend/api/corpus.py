"""Corpus routes: stats + document list + provenance."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from docs_answer.store import Store

from ..deps import get_request_id, get_store
from ..envelope import ok

router = APIRouter()


@router.get("/corpus")
def corpus(request: Request, store: Store = Depends(get_store)) -> dict[str, object]:
    request_id = get_request_id(request)
    docs = [
        dict(r)
        for r in store.conn.execute(
            "SELECT source_path, title, licence, snapshot_date"
            " FROM documents ORDER BY source_path"
        )
    ]
    return ok({"stats": store.stats(), "documents": docs}, request_id)
