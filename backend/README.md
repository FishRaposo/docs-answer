# Backend

FastAPI + Python + SQLite.

## Rules

- Typed request/response schemas.
- SQLite file or in-memory; migrations and seed are automatic on first run.
- External providers are mock/deterministic adapters by default.
- Real adapters are optional, behind an explicit flag, documented in `docs/NO_INFRA.md`.
- No Docker, WSL, Postgres/Redis server or cloud dependency.
- One command starts the API with seeded data.

## Tests

- pytest for the domain, API contract and policy/approval rules.
- A failing-before/passing-after check where the piece is a rescue.
- No network calls in the default suite.
