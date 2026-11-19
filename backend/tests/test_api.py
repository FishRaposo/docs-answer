"""API tests: ask answers/refuses, evals + corpus serve the real artifacts."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import create_app


def client() -> TestClient:
    return TestClient(create_app())


def test_ask_returns_cited_answer():
    r = client().post("/api/ask", json={"question": "How do I enable CORS middleware?"})
    assert r.status_code == 200
    d = r.json()["data"]
    assert d["refusal"] is False
    assert d["citation_check"]["unsupported"] == []
    assert d["citation_check"]["checked"] >= 1
    assert all(c["source"].endswith(".md") for c in d["citations"])
    assert len(d["retrieved"]) >= 1


def test_ask_refuses_nonsense():
    r = client().post("/api/ask", json={"question": "How do I bake bread?"})
    assert r.status_code == 200
    d = r.json()["data"]
    assert d["refusal"] is True
    assert "refuse" in d["text"].lower()


def test_ask_validates_input():
    r = client().post("/api/ask", json={"question": "hi"})
    assert r.status_code == 422


def test_ask_is_logged():
    c = client()
    c.post("/api/ask", json={"question": "How do I bake bread?"})
    # the answers table logs every call for audit/demo replay
    from backend.deps import get_db_path
    import sqlite3
    conn = sqlite3.connect(get_db_path().parent / "docs_answer.db")
    n = conn.execute("SELECT COUNT(*) FROM answers WHERE question LIKE '%bake bread%'").fetchone()[0]
    conn.close()
    assert n >= 1


def test_evals_serves_cases_and_runs():
    d = client().get("/api/evals").json()["data"]
    assert 30 <= len(d["cases"]) <= 50
    assert {c["expect"] for c in d["cases"]} == {"answer", "refuse"}
    assert len(d["runs"]) >= 1
    s = d["runs"][0]["summary"]
    assert s["total"] == len(d["cases"])
    assert 0 < s["citation_valid_rate"] <= 1


def test_corpus_serves_stats_and_docs():
    d = client().get("/api/corpus").json()["data"]
    assert d["stats"]["documents"] >= 30
    assert d["stats"]["chunks"] > 1000
    assert all(doc["licence"] == "MIT" for doc in d["documents"])
