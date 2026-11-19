# Evals — Docs Answer

The eval set is published in the repo at `eval/cases.jsonl`. Results are dated artifacts under `eval/results/`; the numbers below come from the committed artifact, never from memory.

## The set — 42 cases

| Category | n | What it checks |
|---|---|---|
| `answerable` | 20 | Questions the corpus answers — must not refuse |
| `refusal-required` | 12 | Out-of-scope questions — must refuse, not guess |
| `citation-sensitive` | 10 | Questions with a canonical doc — that doc must appear in the evidence set (`sources` list) |

Each case: `{id, category, expect: "answer"|"refuse", question, sources?}`.

## Scored metrics

- **correct** — expected behaviour observed (answered vs refused).
- **source_hit** — for citation-sensitive cases, an expected source appears in the retrieved set. A case can still *answer correctly* from an adjacent doc; the metric reports retrieval precision honestly.
- **citations_valid** — every `[n]` in the answer resolves to a retrieved chunk.
- **refusals** — count, for drift between runs.

## Dated runs

| Date | Model | Cases | Correct | Answerable | Refusal | Citation-sens. | Source-hit | Citations valid |
|---|---|---|---|---|---|---|---|---|
| 2026-11-19 | deterministic-mock | 42 | 42 (100%) | 20/20 | 12/12 | 10/10 | 96.7% | 100% |

Artifact: `eval/results/2026-11-19-local.json`.

### Known miss

- `c10` (*"How do I debug a FastAPI app in an editor?"*) — answers correctly but `debugging.md` does not reach the evidence set (an adjacent doc wins the slots). A real deterministic-retrieval limitation, kept in the table on purpose.

## Real-model run (not yet run — owner approval required)

A run against a real model costs money; it happens once, only when Fish approves, and lands here as another dated row: model name, date, sample size, the same metrics. Until then **no accuracy claim is made beyond the row above**.

## Reproduce

```sh
python -m docs_answer ingest   # if the store is empty
python -m docs_answer eval     # writes eval/results/<today>-local.json
```
