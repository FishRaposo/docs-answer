"""Regression tests for the docs_answer core package.

Every test here guards a defect that was actually observed during
development: the nonsense-question answer leak, contentless-FTS5 reset,
stem asymmetries (cookie/cookies, body/bodies, debug/debugging), HTML
leaking into answers, and citation integrity."""
from __future__ import annotations

from pathlib import Path

import pytest

from docs_answer.answer import answer
from docs_answer.chunk import chunk_markdown
from docs_answer.retrieve import retrieve, term_coverage
from docs_answer.store import Store, tokenize

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "fastapi"


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    s = Store(tmp_path_factory.mktemp("db") / "t.db")
    s.ingest(CORPUS, licence="MIT", snapshot_date="2026-11-19")
    return s


# --- stemming / tokenize -----------------------------------------------------

@pytest.mark.parametrize("pair", [
    ("cookies", "cookie"), ("bodies", "body"), ("queries", "query"),
    ("debugging", "debug"), ("files", "file"), ("errors", "error"),
    ("handling", "handle"), ("parameters", "parameter"),
])
def test_stem_consistency(pair):
    """Singular and plural/derived forms must stem to the same token —
    this was the root cause of several retrieval misses."""
    assert tokenize(pair[0]) == tokenize(pair[1])


def test_stop_words_removed():
    assert tokenize("How do I use the API like this?") == ["api"]


def test_alias_expansion():
    # "endpoint" expands to the docs' own vocabulary.
    toks = set(tokenize("endpoint", expand=True))
    assert {"endpoint", "path", "operation"} <= toks
    # Without expand, just the original term.
    assert tokenize("endpoint") == ["endpoint"]


# --- chunking -----------------------------------------------------------------

def test_manifest_and_licence_not_indexed(store):
    paths = {r["source_path"] for r in store.chunks_summary()}
    assert not any("MANIFEST" in p or "LICENSE" in p for p in paths)
    assert len(paths) >= 30


def test_chunk_strips_html():
    md = "# T\n\nPara with <img src='x.png'> tag and ![alt](y.png) image.\n\nMore text here."
    chunks = chunk_markdown(md, "t.md")
    text = " ".join(c.text for c in chunks)
    assert "<img" not in text and "![" not in text and "x.png" not in text


def test_chunk_carries_heading_and_source():
    md = "# Main\n\n## Sub\n\nA reasonably long paragraph about a thing, with enough words to keep.\n"
    chunks = chunk_markdown(md, "dir/f.md")
    assert chunks[0].source_path == "dir/f.md"
    assert chunks[0].heading.startswith("Sub")


# --- store / ingest -----------------------------------------------------------

def test_reingest_resets_contentless_fts(store):
    """Contentless FTS5 tables reject DELETE; re-ingest must use the
    delete-all idiom. Regression: second ingest used to crash."""
    n = store.ingest(CORPUS, licence="MIT", snapshot_date="2026-11-19")
    assert n == store.stats()["chunks"]


def test_retrieve_returns_passages(store):
    ps = retrieve(store, "How do I add query parameters?")
    assert ps and all(p.score > 0 for p in ps)
    assert all(p.source_path.endswith(".md") for p in ps)


# --- refusal ------------------------------------------------------------------

@pytest.mark.parametrize("q", [
    "How do I bake bread?", "What is the capital of France?",
    "How do I fix a flat tire?", "Who won the world cup?",
    "What is the weather going to be tomorrow?",
])
def test_nonsense_questions_refuse(store, q):
    """Regression: 'bake bread' scored 0.341 and got a confident answer
    before the score+coverage refusal rule."""
    a = answer(store, q)
    assert a.refusal, f"{q!r} should refuse, got: {a.text[:120]}"


@pytest.mark.parametrize("q", [
    "How do I declare path parameters?", "What is dependency injection?",
    "How do I test a FastAPI app?", "How do I add CORS middleware?",
    "How do I serve static files?", "How do I run code when the app starts up?",
])
def test_corpus_questions_answer(store, q):
    a = answer(store, q)
    assert not a.refusal, f"{q!r} wrongly refused"


def test_coverage_detects_coincidental_hits(store):
    good = term_coverage("query parameters", retrieve(store, "query parameters"))
    bad = term_coverage("bake bread", retrieve(store, "bake bread"))
    assert good >= 0.6 and bad < 0.6


# --- sources / citations ------------------------------------------------------

@pytest.mark.parametrize("q,want", [
    ("How do I declare path parameters?", "path-params"),
    ("How do I enable CORS?", "cors"),
    ("How do I accept file uploads?", "request-files"),
    ("How do I use WebSockets?", "websockets"),
    ("Can a dependency use yield to clean up?", "dependencies"),
])
def test_expected_source_in_evidence(store, q, want):
    ps = retrieve(store, q)
    assert any(want in p.source_path for p in ps), [p.source_path for p in ps]


def test_answer_citations_resolve(store):
    a = answer(store, "How do I return a 201 status code?")
    assert not a.refusal
    check = a.citation_check
    assert check["unsupported"] == []
    assert check["checked"] == check["supported"] >= 1
    valid_ids = {r["chunk_id"] for r in a.retrieved}
    for c in a.citations:
        assert c["chunk_id"] in valid_ids
        assert c["source"].endswith(".md")


def test_answer_text_has_no_html(store):
    a = answer(store, "How do I serve static files?")
    assert "<" not in a.text.replace("[", "").replace("]", "")


def test_refusal_still_shows_why_evidence(store):
    """The why-panel must show the near-miss evidence even on refusal."""
    a = answer(store, "How do I bake bread?")
    assert a.refusal and a.retrieved and "coverage" in a.citation_check
