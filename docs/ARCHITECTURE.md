# Architecture — Docs Answer

## Runtimes

| Mode | Frontend | Backend | Data |
|---|---|---|---|
| Local | Next.js dev server (:3000) | FastAPI (:8000) | SQLite `data/docs_answer.db` |
| Demo (Pages) | Static export, mock adapter | none — cached answers replayed | bundled `demo-data.json` |
| CLI | — | `python -m docs_answer` | same SQLite store |

The **core package** (`docs_answer/`) is the product; the backend is a thin HTTP shell over it and the frontend renders its payloads. A recruiter can exercise everything through the CLI with no frontend at all.

## Pipeline

```
corpus/*.md ──chunk──> documents + chunks ──embed──> embeddings
                     └─FTS5──> chunks_fts

question ──┬─ tokenize (stop-filter, stem, alias-expand)
           ├─ FTS5 top-20 ─┐
           ├─ vector top-20 ├─ union
           └─ heading/filename match (all chunks) ─┘
                          │
                   cosine re-score + title bonus
                          │
                   top-5 (≤2 per source) = evidence set
                          │
        ┌─────────────────┴──────────────────┐
   score < 0.35  OR  coverage < 0.6      else
        │                                  │
     refusal                      pick ≤3 complete sentences
                                  compose + [n] citations
                                  verify every [n] ∈ retrieved
```

## The refusal rule (two signals, both required to answer)

- **Score** — top evidence chunk's cosine+title-bonus must reach `VEC_THRESHOLD` (0.35). Nonsense questions still score 0.23–0.38 through hash collisions and generic words, so score alone leaks.
- **Coverage** — `term_coverage`: the fraction of the question's content terms (stop-filtered, stemmed, alias-expanded; pure digits excluded) present in the retrieved set must reach `COVERAGE_MIN` (0.6). "Who won the world cup?" scores 0.379 — above the score line — but only half its terms appear in FastAPI docs, so it refuses.

Either signal failing ⇒ refusal with the evidence set still returned, so the why-panel shows *why* it nearly answered.

## Deterministic pieces, and where a model would go

- `chunk.py` — markdown → heading-delimited ~220-token chunks with source path, heading trail, ordinal. Strips code blocks, HTML, images, mkdocs anchors/admonitions, emphasis. (`MANIFEST.md`, `LICENSE*`, `README.md` excluded.)
- `store.py` — SQLite: documents, chunks, contentless FTS5 index, `embeddings` (hashed bag-of-tokens, 512-dim, L2-normalized — same text → same vector, forever), plus `eval_*` and `answers` audit tables. `tokenize` = stop-filter → `_stem` (suffix + tail normalize so `cookie`/`cookies`, `body`/`bodies`, `debug`/`debugging` coincide) → optional `ALIASES` expansion (user vocab → doc vocab: `endpoint`→`path operation`, `app`→`application`, `start`→`startup/lifespan/event`, …).
- `retrieve.py` — union of FTS top-20 ∪ vector top-20 ∪ heading/filename matches, re-scored by cosine, +0.25·(question terms covered by the chunk's heading/path), top-5 with ≤2 per source file.
- `answer.py` — the *deterministic mock answerer*: picks up to 3 complete sentences (≥30 chars, terminal punctuation) ranked by question-term overlap and passage score, wraps them with `[n]` citations, then **verifies every citation resolves to a retrieved chunk** (`citation_check`). A real LLM would slot in here — same input (evidence set), same output contract (text + citations + check), and the eval runner would score it identically.
- `evals.py` — runs `eval/cases.jsonl`, writes dated artifacts to `eval/results/`. The real-model run reuses this runner with a different answerer; until Fish approves that spend, `deterministic-mock` is the only row in the table.

## Honest limits

- Code blocks are stripped from chunks, so literals that only exist in code samples (`201`, `uvicorn.run(...)`) are unretrievable — a documented trade-off, and why digits don't gate coverage.
- Hashed bag-of-words vectors collide; the coverage signal exists partly because of that.
- The corpus is one 38-file tutorial tree — FastAPI deployment, security and middleware-authoring docs are out of scope and refuse accordingly.
