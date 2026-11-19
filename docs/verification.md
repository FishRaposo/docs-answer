# Verification record — Docs Answer

## Local, no infrastructure

| Check | Command | Expected | Date | Result |
|---|---|---|---|---|
| Install (backend) | `pip install -r backend/requirements.txt` | fastapi/uvicorn/httpx/pytest | 2026-11-19 | PASS |
| Install (frontend) | `npm ci` | 440 packages, 0 vulns | 2026-11-19 | PASS |
| Ingest | `python -m docs_answer ingest` | 38 documents, 1371 chunks | 2026-11-19 | PASS |
| Typecheck | `npm run typecheck` | clean | 2026-11-19 | PASS |
| Lint | `npm run lint` | 0 errors | 2026-11-19 | PASS (2 vendored warnings) |
| Unit | `npm run unit` | vitest green | 2026-11-19 | PASS |
| pytest | `python -m pytest` | core 35 + backend 9 tests | 2026-11-19 | PASS (44) |
| Eval | `python -m docs_answer eval` | 42/42, source-hit 96.7%, citations 100% | 2026-11-19 | PASS |
| Build | `npm run build` | static export | 2026-11-19 | PASS |
| Demo build | `python scripts/build_demo.py` | `site/` under `/docs-answer/` | 2026-11-19 | PASS |
| e2e + axe | `npx playwright test` | 6/6 — journey, deep links, axe ×3 | 2026-11-19 | PASS |
| Demo contract | `python scripts/check_live.py --dir site --base-path docs-answer --deep-link /evals/` | 4/4 | 2026-11-19 | PASS |
| Verify all | `python scripts/verify.py --e2e` | every step green | 2026-11-19 | PASS |
| Cards | `python scripts/cards.py` | 3× PNG at 1000×750 | 2026-11-19 | PASS |

Environment: Windows 11, Node 26.13.1, Python 3.15, no Docker/WSL, no keys or accounts.

## Live demo

| Check | URL | Expected | Date | Result |
|---|---|---|---|---|
| Sample data label | `/docs-answer/` | "static demo, cached answers" badge | 2026-11-19 | PASS (check_live, local serve) |
| Deep link | `/docs-answer/evals/`, `/docs-answer/corpus/` | boots | 2026-11-19 | PASS |
| Off-origin requests | all pages | zero | 2026-11-19 | PASS (check_live + e2e) |
| Console | all pages | clean | 2026-11-19 | PASS |

The published-URL row stays open until Fish publishes Pages — the checks above ran against the same `site/` served locally under the Pages base path.

## Notes

- `npm run build` always produces the demo export (`scripts/build.mjs` pins `NEXT_PUBLIC_DEMO_MODE`); local development is `npm run dev` + `python scripts/dev.py` — a build is the Pages artifact, not a server bundle.
- One known eval miss is documented in `docs/EVALS.md` (`c10`, source-hit) — kept in the table, not fixed away.
