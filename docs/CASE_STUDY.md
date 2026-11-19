# Case study — Docs Answer

**Offer:** `L4/G4`
**Live demo:** <https://fishraposo.github.io/docs-answer/> (pending owner publish)
**Source:** <https://github.com/FishRaposo/docs-answer> (pending owner publish)

## The problem

RAG demos usually demo the happy path: a question goes in, a fluent answer comes out. What's hard — and what a recruiter should probe — is the boundary: *does the system know when it doesn't know?* A doc assistant that answers "How do I bake bread?" from a FastAPI corpus is worse than no assistant.

## What was built

A deterministic, keyless answer pipeline over one committed public corpus (38 FastAPI tutorial docs, MIT licence, snapshot 2026-11-19). Retrieval merges FTS5 rank, hashed-vector cosine and heading/filename match; answers are composed only from retrieved sentences with `[n]` citations, every citation verified against the evidence set; and a two-signal rule (score + question-term coverage) decides refuse-vs-answer *before* a word is written. The why-panel shows the retrieved passages and the citation check — including on refusals.

## What it proves

- The corpus is real: `corpus/MANIFEST.md` records source, licence, snapshot date and the SHA-256 manifest hash.
- Refusal works: 12/12 out-of-scope eval cases refuse (`eval/results/2026-11-19-local.json`).
- Citations are checked, not decorative: 100% of emitted `[n]` markers resolve to retrieved chunks.
- It runs with Python + SQLite and nothing else: `python -m docs_answer eval` reproduces the dated table.

## What it does not prove

- The answerer is a deterministic sentence picker, not an LLM. It demonstrates the architecture and the refusal contract; it does not claim model-quality prose.
- The eval measures this corpus only. No accuracy claim beyond the dated table in `docs/EVALS.md`.
- The static demo replays cached answers for eight questions — the repo says so on the page.

## What went wrong

The first working retrieval answered *everything*. "How do I bake bread?" scored 0.341 and got a confident, cited answer — hashed-vector collisions plus generic-word overlap made nonsense look like evidence. The threshold alone couldn't separate it from legitimate-but-weakly-phrased questions ("How do I handle errors?" scored 0.404).

The fix is the two-signal rule: the question's content terms must actually appear in the retrieved set (coverage ≥ 0.6), which coincidental hash hits can't satisfy. Along the way three subtler defects surfaced and were fixed with regression tests: stem asymmetry (`cookies`→`cooki` vs `cookie`, `debugging`→`debugg` vs `debug`), user-vs-doc vocabulary (`endpoint` vs *path operation*, `app` vs *application* — fixed by a small alias map, not by pretending the vocabularies match), and HTML/mkdocs markup leaking into generated answer text.

Records: `docs/issues/` — all registered before or as they were fixed; the failing states predate the repo's first commit (initial bring-up), which each record states.

## What I would change

Keep code blocks in a second FTS column. Today they're stripped, so literals that live only in samples (status codes, import names) are unretrievable — the eval's one source-hit miss (`c10`, debugging) is a related symptom.

## 60-second explanation

It answers questions over the real FastAPI tutorial docs and cites its sources — and when it doesn't have the evidence, it says so instead of guessing. Retrieval is fully deterministic: SQLite FTS5 plus a hashed-vector score plus title match, no API key anywhere. Every answer shows a "why" panel with the retrieved passages and a citation check. The eval set is 42 committed cases — answerable, refusal-required and citation-sensitive — and the dated run is in the repo: 42/42 with 100% verified citations. The interesting part is the refusal path: the very first version confidently answered "how do I bake bread", and fixing that properly took a second signal — the question's own terms have to show up in the evidence, not just a good vector score.
