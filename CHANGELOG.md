# Changelog

## [0.1.0] — 2026-11-19

First working version: cited answers and honest refusals over one committed,
MIT-licensed FastAPI documentation corpus, with a 42-case eval set.

### Added

- Deterministic retrieval (SQLite FTS5 + hashed-vector cosine + heading match),
  with no model, no key and no network on the default path.
- Answers composed only from retrieved sentences, every `[n]` verified against
  the evidence set.
- A two-signal refusal rule (score + question-term coverage) that decides
  refuse-vs-answer before a word is written.
- A why-panel showing retrieved passages and the citation check, including on
  refusals; an evals tab and a corpus browser.
- Static Pages demo replaying eight cached answers, with the demo limit stated on
  the page.
- `docs/EVALS.md` (the dated 42/42 run, source-hit 96.7%, 100% valid citations)
  and `docs/CASE_STUDY.md`.

### Fixed

- Nonsense questions were answered confidently
  ([`docs/issues/2026-11-19-nonsense-question-answered`](docs/issues/2026-11-19-nonsense-question-answered.json)).
- Stem and vocabulary asymmetry between questions and corpus
  ([`docs/issues/2026-11-19-stem-vocab-asymmetry`](docs/issues/2026-11-19-stem-vocab-asymmetry.json)).
- MkDocs/HTML markup leaked into generated answer text
  ([`docs/issues/2026-11-19-markup-leak-into-answers`](docs/issues/2026-11-19-markup-leak-into-answers.json)).
- Contentless FTS entries survived a re-ingest
  ([`docs/issues/2026-11-19-fts-contentless-delete`](docs/issues/2026-11-19-fts-contentless-delete.json)).
- Missing cosine import in retrieval
  ([`docs/issues/2026-11-19-retrieve-missing-cosine-import`](docs/issues/2026-11-19-retrieve-missing-cosine-import.json)).
- Canonical documents missed for some expected sources
  ([`docs/issues/2026-11-19-canonical-doc-retrieval-miss`](docs/issues/2026-11-19-canonical-doc-retrieval-miss.json)).
- A stale pytest count in the docs
  ([`docs/issues/2026-11-19-stale-pytest-count-doc`](docs/issues/2026-11-19-stale-pytest-count-doc.json)).
- Demo e2e shared port 3111 with the other web pieces
  ([`docs/issues/2026-11-19-demo-serve-port-collision`](docs/issues/2026-11-19-demo-serve-port-collision.json)).
