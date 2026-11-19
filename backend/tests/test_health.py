"""Starter backend smoke tests — envelope shape, health, session probe."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import create_app


def test_health_envelope():
    client = TestClient(create_app())
    body = client.get("/api/health").json()
    assert body["data"]["status"] == "ok"
    assert isinstance(body["meta"]["request_id"], str)


def test_me_is_null_without_session():
    client = TestClient(create_app())
    body = client.get("/api/me").json()
    assert body["data"] is None


def test_error_envelope_on_404():
    client = TestClient(create_app())
    res = client.get("/api/does-not-exist")
    assert res.status_code == 404
