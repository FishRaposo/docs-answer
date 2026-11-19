"""SQLite store: documents, chunks, FTS5 index, deterministic embeddings,
eval cases/results, answer log. One file DB at data/docs_answer.db."""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path

from .chunk import Chunk, chunk_corpus

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
  id INTEGER PRIMARY KEY, source_path TEXT UNIQUE, title TEXT,
  licence TEXT, snapshot_date TEXT);
CREATE TABLE IF NOT EXISTS chunks (
  id INTEGER PRIMARY KEY, document_id INTEGER, ordinal INTEGER,
  heading TEXT, text TEXT, token_count INTEGER,
  UNIQUE(document_id, ordinal));
CREATE TABLE IF NOT EXISTS embeddings (
  chunk_id INTEGER PRIMARY KEY, vector_json TEXT);
CREATE TABLE IF NOT EXISTS eval_cases (
  id TEXT PRIMARY KEY, question TEXT, expected_sources TEXT,
  expected_behaviour TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS eval_results (
  run_id TEXT, case_id TEXT, passed INTEGER, citation_ok INTEGER,
  refusal_ok INTEGER, detail TEXT, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS answers (
  id INTEGER PRIMARY KEY, question TEXT, answer TEXT, citations_json TEXT,
  refusal INTEGER, retrieved_json TEXT, created_at TEXT DEFAULT (datetime('now')));
"""

_DIM = 512
_TOK = re.compile(r"[a-z0-9]{2,}")
STOP = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "for", "on",
    "how", "do", "i", "you", "can", "what", "with", "are", "does", "that", "this",
    "which", "should", "would", "could", "shall", "will", "may", "might", "must",
    "my", "your", "we", "they", "them", "then", "than", "if", "be", "by", "at",
    "as", "all", "each", "about", "there", "their", "from", "up", "out", "so",
    "no", "not", "only", "just", "over", "such", "same", "other", "more", "most",
    "very", "need", "want", "use", "using", "get", "make", "way", "add", "set",
    "when", "where", "any", "some", "its", "me", "was", "were", "been", "being",
    "have", "has", "had", "did", "done", "am", "into", "like",
}


def _stem(t: str) -> str:
    # Crude suffix stem + tail normalize, applied identically on both sides
    # of every match: "handling"→"handl", "errors"→"error",
    # "bodies"/"body"→"bodi", "cookies"/"cookie"→"cooki",
    # "queries"/"query"→"queri", "debugging"→"debug", "files"/"file"→"fil".
    if t.endswith("ing") and len(t) - 3 >= 4:
        t = t[:-3]
        if len(t) > 1 and t[-1] == t[-2] and t[-1] not in "aeiou":
            t = t[:-1]
    elif t.endswith("ed") and len(t) - 2 >= 4:
        t = t[:-2]
    elif t.endswith("es") and len(t) - 2 >= 4 and t[-3] in "sxzhc":
        t = t[:-2]
    elif t.endswith("s") and not t.endswith("ss") and len(t) - 1 >= 4:
        t = t[:-1]
    if len(t) > 4 and t.endswith("e"):
        t = t[:-1]
    elif len(t) > 3 and t.endswith("y"):
        t = t[:-1] + "i"
    return t


# User vocabulary -> documentation vocabulary. Deterministic retrieval needs
# the same small synonym handling a real search analyzer would apply.
# Written in surface form; keys and values are normalized through _stem().
_ALIASES_RAW = {
    "endpoint": ["path", "operation"],
    "app": ["application"],
    "api": ["application"],
    "route": ["path", "operation"],
    "split": ["structure", "multiple", "file"],
    "startup": ["start", "lifespan", "event"],
    "start": ["startup", "lifespan", "event"],
    "auth": ["security"],
    "login": ["security"],
    "db": ["database", "sql"],
    "test": ["testing"],
    "valid": ["validate", "validation"],
}
ALIASES = {_stem(k): [_stem(a) for a in v] for k, v in _ALIASES_RAW.items()}


def tokenize(text: str, expand: bool = False) -> list[str]:
    toks = [_stem(t) for t in _TOK.findall(text.lower()) if t not in STOP]
    if not expand:
        return toks
    out = list(toks)
    for t in toks:
        out.extend(ALIASES.get(t, []))
    return out


def embed(text: str) -> list[float]:
    """Deterministic local embedding: hashed bag-of-tokens, L2-normalized.
    No model, no network — the same text always maps to the same vector."""
    v = [0.0] * _DIM
    for tok in tokenize(text):
        h = int.from_bytes(hashlib.sha256(tok.encode()).digest()[:4], "little")
        v[h % _DIM] += 1.0
        # bigram-ish signal: hash the token twice rotated for a second slot
        v[(h >> 8) % _DIM] += 0.5
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(text, content='')"
        )

    def ingest(self, corpus_root: Path, licence: str, snapshot_date: str) -> int:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM embeddings")
        # Contentless FTS5 tables reject DELETE; the delete-all idiom is
        # INSERT INTO t(t) VALUES('delete-all').
        cur.execute("INSERT INTO chunks_fts (chunks_fts) VALUES ('delete-all')")
        cur.execute("DELETE FROM chunks")
        cur.execute("DELETE FROM documents")
        n = 0
        by_doc: dict[str, list[Chunk]] = {}
        for ch in chunk_corpus(corpus_root):
            by_doc.setdefault(ch.source_path, []).append(ch)
        for path, chunks in sorted(by_doc.items()):
            title = chunks[0].heading if chunks else path
            cur.execute(
                "INSERT INTO documents (source_path,title,licence,snapshot_date) VALUES (?,?,?,?)",
                (path, title, licence, snapshot_date),
            )
            doc_id = cur.lastrowid
            for ch in chunks:
                cur.execute(
                    "INSERT INTO chunks (document_id,ordinal,heading,text,token_count) VALUES (?,?,?,?,?)",
                    (doc_id, ch.ordinal, ch.heading, ch.text, ch.token_count),
                )
                cid = cur.lastrowid
                cur.execute("INSERT INTO chunks_fts (rowid, text) VALUES (?,?)", (cid, ch.text))
                cur.execute(
                    "INSERT INTO embeddings (chunk_id,vector_json) VALUES (?,?)",
                    (cid, json.dumps(embed(ch.text))),
                )
                n += 1
        self.conn.commit()
        return n

    def fts(self, match: str, limit: int = 8) -> list[sqlite3.Row]:
        terms = " OR ".join(tokenize(match, expand=True)[:12]) or match
        return list(
            self.conn.execute(
                """SELECT c.id, c.text, c.heading, d.source_path,
                          bm25(chunks_fts) AS rank
                     FROM chunks_fts f JOIN chunks c ON c.id = f.rowid
                     JOIN documents d ON d.id = c.document_id
                    WHERE chunks_fts MATCH ? ORDER BY rank LIMIT ?""",
                (terms, limit),
            )
        )

    def chunk(self, chunk_id: int) -> sqlite3.Row | None:
        return self.conn.execute(
            """SELECT c.id, c.text, c.heading, d.source_path
                 FROM chunks c JOIN documents d ON d.id = c.document_id
                WHERE c.id = ?""",
            (chunk_id,),
        ).fetchone()

    def chunks_summary(self) -> list[sqlite3.Row]:
        """(id, heading, source_path) for every chunk — cheap candidate scan."""
        return list(
            self.conn.execute(
                """SELECT c.id, c.heading, d.source_path
                     FROM chunks c JOIN documents d ON d.id = c.document_id"""
            )
        )

    def all_embeddings(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT chunk_id, vector_json FROM embeddings"))

    def vector_top(self, vec: list[float], limit: int = 8) -> list[tuple[int, float]]:
        scored = [
            (r["chunk_id"], cosine(vec, json.loads(r["vector_json"])))
            for r in self.all_embeddings()
        ]
        scored.sort(key=lambda t: t[1], reverse=True)
        return scored[:limit]

    def stats(self) -> dict[str, int]:
        return {
            "documents": self.conn.execute("SELECT count(*) FROM documents").fetchone()[0],
            "chunks": self.conn.execute("SELECT count(*) FROM chunks").fetchone()[0],
        }
