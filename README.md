# Docs Answer

**Cited answers over a real documentation corpus — and honest refusals when the docs do not say.**

A support bot that invents an API method costs more than no bot at all. Docs Answer answers only from the indexed documentation, attaches the source to every claim, and refuses when the corpus is silent.

[**Live demo**](https://fishraposo.github.io/docs-answer/)

## What you get

- Every answer carries the passage it came from
- Refusal when retrieval cannot support an answer
- Evaluated against a fixed question set, including the unanswerable ones
- FastAPI + Next.js, runnable offline

---
Cited answers — and honest refusals — over one real public documentation corpus. Ask a question the FastAPI tutorial covers and the answer comes back with `[n]` citations to retrieved passages; ask something the corpus doesn't cover and the system **refuses rather than guesses**. Retrieval is deterministic and local: SQLite FTS5 + a hashed-vector cosine + heading match, no model, no key, no network.

![Docs Answer — cited answers and honest refusals over a committed FastAPI corpus](docs/images/portfolio/cover.png)

**Honest boundary:** the default path never calls a model. Answers are composed by a deterministic picker from retrieved passages — good enough to demonstrate the architecture (retrieve → cite → verify → refuse), not a substitute for an LLM. No accuracy claim is made beyond the dated eval table in `docs/EVALS.md`.

## 30 seconds

The static demo replays cached real answers: `site/` after `python scripts/build_demo.py`, or the Pages export once published. The `/evals/` and `/corpus/` deep links boot offline. Asking anything except the eight cached questions returns an explicit demo-limit refusal.

## 2 minutes

```sh
pip install -r backend/requirements.txt
npm ci
python scripts/dev.py        # API on :8000 (auto-ingests the corpus) + UI on :3000
```

Open <http://localhost:3000>, ask a question, open **Why this answer?** to see the retrieved passages and the citation check. Try "How do I bake bread?" — it refuses.

Or use the CLI directly (no frontend needed):

```sh
python -m docs_answer ingest   # corpus -> SQLite (one time)
python -m docs_answer answer "How do I enable CORS?"
python -m docs_answer eval     # 42 cases -> eval/results/<date>-local.json
```

## 30 minutes

- `docs/ARCHITECTURE.md` — retrieval pipeline, the two-signal refusal rule, where a real model would slot in.
- `docs/EVALS.md` — the 42-case eval set, scoring categories, the dated run table.
- `docs/CASE_STUDY.md` — a real retrieval defect found while building (the "bake bread" answer leak), root cause, fix, regression.
- `corpus/MANIFEST.md` — corpus provenance: source URL, MIT licence, snapshot date, file count, hash.
- `docs_answer/` — the core package: `chunk.py`, `store.py`, `retrieve.py`, `answer.py`, `evals.py`, `cli.py`.
- `backend/` — FastAPI surface (`/api/ask`, `/api/evals`, `/api/corpus`) over the same package.
- `frontend/` — ask UI with why-panel, evals tab, corpus browser; mock adapter behind `NEXT_PUBLIC_DEMO_MODE`.

Verify everything: `python scripts/verify.py --e2e` (typecheck, lint, vitest, pytest — backend + core package — build, demo export, Playwright + axe).

## What it does not do

- No model on the default path. A real-model eval run is a separate, owner-approved, paid step — it has not been run.
- One corpus only (38 FastAPI tutorial docs, MIT, committed). Questions outside it refuse by design.
- The demo replays cached answers for eight questions; it does not answer free-form input.
- No users, no persistence of anything except the local answer log, no production deployment.

## Part of the stack

[Client Portal](https://github.com/FishRaposo/client-portal) · [Deploy Doctor](https://github.com/FishRaposo/deploy-doctor) · [Rescue Scanner](https://github.com/FishRaposo/rescue-scanner) · [Triage Agent](https://github.com/FishRaposo/triage-agent) · [Fix Bench](https://github.com/FishRaposo/fix-bench)

Two flagships and four supporting pieces. Client Portal is the other flagship; Deploy Doctor reads the failed build, Rescue Scanner audits the generated app, Triage Agent is the approval-gated workflow, and Fix Bench turns each real defect into a scored task.
---

Built by [Vinícius Raposo](https://fishraposo.github.io) — more work, and contact for fixed-price engagements.
