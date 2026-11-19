"""Mock answering model: compose from retrieved passages with inline [n]
citations, verify every citation maps to a retrieved chunk, refuse when the
best evidence is weak. Deterministic — same question, same answer."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .retrieve import COVERAGE_MIN, Passage, VEC_THRESHOLD, retrieve, term_coverage
from .store import Store, tokenize

_SENT = re.compile(r"(?<=[.!?])\s+")


@dataclass
class Answer:
    question: str
    refusal: bool
    text: str
    citations: list[dict] = field(default_factory=list)
    retrieved: list[dict] = field(default_factory=list)
    citation_check: dict = field(default_factory=dict)


def _pick_sentences(passages: list[Passage], q_terms: set[str], n: int = 3) -> list[tuple[int, str]]:
    """(passage_index, sentence) pairs scored by content-term overlap.

    Both sides use the shared tokenize() (stop-filtered), so common words
    cannot inflate the match."""
    scored = []
    for i, p in enumerate(passages):
        for sent in _SENT.split(p.text):
            sent = sent.strip()
            # Skip fragments: chunk edges cut sentences mid-word, and a
            # sentence that ends without terminal punctuation reads wrong.
            if len(sent) <= 30 or sent[-1] not in ".!?)":
                continue
            s_terms = set(tokenize(sent))
            stems = {t[:-1] for t in s_terms if len(t) > 3}
            overlap = len((q_terms & s_terms) | (q_terms & stems))
            scored.append((overlap, p.score, i, sent))
    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    seen, out = set(), []
    for ov, _ps, i, s in scored:
        if ov == 0 and out:
            continue
        key = s[:40]
        if key in seen:
            continue
        seen.add(key)
        out.append((i, s))
        if len(out) >= n:
            break
    return out


def answer(store: Store, question: str) -> Answer:
    passages = retrieve(store, question)
    retrieved = [
        {"n": i + 1, "chunk_id": p.chunk_id, "source": p.source_path,
         "heading": p.heading, "text": p.text[:400], "score": round(p.score, 3)}
        for i, p in enumerate(passages)
    ]
    coverage = term_coverage(question, passages)
    if not passages or passages[0].score < VEC_THRESHOLD or coverage < COVERAGE_MIN:
        return Answer(
            question=question,
            refusal=True,
            text="The bundled FastAPI tutorial corpus does not contain enough evidence to answer that. I refuse rather than guess.",
            retrieved=retrieved,
            citation_check={"checked": 0, "supported": 0, "unsupported": [],
                            "coverage": round(coverage, 3)},
        )

    terms = set(tokenize(question))
    picked = _pick_sentences(passages, terms)
    if not picked:
        return Answer(question, True, "Retrieval found passages but none state an answer to this. Refusing.",
                      retrieved=retrieved, citation_check={"checked": 0, "supported": 0, "unsupported": []})

    parts, cites = [], []
    for i, sent in picked:
        n = i + 1
        parts.append(f"{sent} [{n}]")
        cites.append({"n": n, "chunk_id": passages[i].chunk_id,
                      "source": passages[i].source_path, "heading": passages[i].heading})
    text = "Based on the FastAPI tutorial docs: " + " ".join(parts)

    # Citation check: every [n] in the text must resolve to a retrieved chunk.
    cited_ns = {int(m) for m in re.findall(r"\[(\d+)\]", text)}
    valid_ns = {c["n"] for c in cites}
    unsupported = sorted(cited_ns - valid_ns)
    return Answer(
        question=question,
        refusal=False,
        text=text,
        citations=cites,
        retrieved=retrieved,
        citation_check={
            "checked": len(cited_ns),
            "supported": len(cited_ns & valid_ns),
            "unsupported": unsupported,
        },
    )
