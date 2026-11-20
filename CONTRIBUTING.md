# Contributing

This is a personal portfolio piece, not a maintained library. The most useful
contribution is a case the eval set should cover, especially a question the
system answers when it should refuse.

## Run it

```sh
pip install -r backend/requirements.txt
npm ci
python scripts/dev.py        # API on :8000, UI on :3000
```

## Before opening a pull request

```sh
python scripts/verify.py --e2e
```

That runs typecheck, lint, vitest, pytest (core + backend), the build, the demo
export and Playwright with axe. The eval is a separate command:

```sh
python -m docs_answer eval
```

A change to retrieval, citation checking or the refusal rule needs an eval case
that fails before it and passes after.

## Conventions

- Conventional commit subjects (`fix:`, `feat:`, `docs:`, `test:`, `chore:`).
- The refusal path is the point of this repo; do not weaken it to make an answer
  appear.
- Never add a model call to the default path — that is a separate, owner-approved,
  paid step.

## Reporting a security issue

Use [SECURITY.md](SECURITY.md), not a public issue.
