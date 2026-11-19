"""Retrieval: merge FTS rank + deterministic vector score into one evidence
set. Thresholded — below the cutoff the caller gets a refusal, not an answer."""
from __future__ import annotations

from dataclasses import dataclass

from .store import ALIASES, Store, cosine, embed, tokenize

TOP_K = 5
# Cosine over hashed bag-of-words vectors plus a title bonus; calibrated on
# the eval set (answerable questions >= 0.37, out-of-scope <= 0.38).
VEC_THRESHOLD = 0.35
# Fraction of the question's content terms that must appear in the retrieved
# set; below it the best vector hit is coincidental, not evidence.
COVERAGE_MIN = 0.6


@dataclass
class Passage:
    chunk_id: int
    source_path: str
    heading: str
    text: str
    score: float


def retrieve(store: Store, question: str, k: int = TOP_K) -> list[Passage]:
    """Best-evidence set: union of vector top-k and FTS top-k, re-scored by
    cosine over the question embedding, descending. A small bonus rewards
    chunks whose heading or filename contains question terms — the doc that
    is *about* the topic ranks above one that merely mentions it."""
    vec = embed(question)
    q_terms = set(tokenize(question, expand=True))
    by_id: dict[int, float] = {cid: s for cid, s in store.vector_top(vec, limit=k * 4)}
    for row in store.fts(question, limit=k * 4):
        by_id.setdefault(row["id"], cosine(vec, embed(row["text"])))
    # Heading/filename match: the doc *about* the topic may rank poorly on
    # chunk text alone (docs use "path operation", users say "endpoint").
    for row in store.chunks_summary():
        where = set(tokenize(f"{row['heading']} {row['source_path']}"))
        if q_terms & where and row["id"] not in by_id:
            ch = store.chunk(row["id"])
            if ch:
                by_id[row["id"]] = cosine(vec, embed(ch["text"]))
    out = []
    for cid, score in by_id.items():
        row = store.chunk(cid)
        if not row:
            continue
        where = set(tokenize(f"{row['heading']} {row['source_path']}"))
        if q_terms and where:
            # Heading-side coverage: a doc titled *about* the terms gets a
            # real boost; one that merely mentions them gets almost none.
            score += 0.25 * (len(q_terms & where) / len(where))
        out.append(Passage(cid, row["source_path"], row["heading"], row["text"], score))
    out.sort(key=lambda p: p.score, reverse=True)
    # At most 2 chunks per source file — diversity in the evidence set, and
    # one verbose doc cannot crowd out the canonical source.
    per_src: dict[str, int] = {}
    dedup = []
    for p in out:
        if per_src.get(p.source_path, 0) >= 2:
            continue
        per_src[p.source_path] = per_src.get(p.source_path, 0) + 1
        dedup.append(p)
        if len(dedup) >= k:
            break
    return dedup


def term_coverage(question: str, passages: list[Passage]) -> float:
    """Share of the question's original content terms present in the
    retrieved set — a term counts when it or one of its ALIASES entries
    appears, so user vocabulary ("endpoint") counts when the docs use their
    own term ("path operation")."""
    # Pure digits stay searchable but don't gate coverage: literals like
    # "201" often live only in code samples, which chunks strip.
    terms = {t for t in tokenize(question) if not t.isdigit()}
    if not terms:
        return 0.0
    have = set(tokenize(" ".join(p.text for p in passages)))
    present = sum(
        1 for t in terms if t in have or any(a in have for a in ALIASES.get(t, []))
    )
    return present / len(terms)
