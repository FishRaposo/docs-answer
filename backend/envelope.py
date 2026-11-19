"""Success envelope — the backend's one success shape, matching shared/api."""

from __future__ import annotations


def ok(data: object, request_id: str) -> dict[str, object]:
    return {"data": data, "meta": {"request_id": request_id}}
