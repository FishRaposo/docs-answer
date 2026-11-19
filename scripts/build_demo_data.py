"""Generate the static demo's cached data: real answers, eval results and
corpus metadata, frozen into frontend/lib/demo-data.json.

The Pages demo replays these — it never calls a model or a backend. Every
number in the file comes from the deterministic answerer on the committed
corpus at build time; re-run after corpus or engine changes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docs_answer.answer import answer
from docs_answer.evals import load_results
from docs_answer.store import Store

DB = ROOT / "data" / "docs_answer.db"
CORPUS = ROOT / "corpus" / "fastapi"
OUT = ROOT / "frontend" / "lib" / "demo-data.json"

# The demo's curated questions: cited answers plus one refusal, covering the
# corpus's breadth. Free-form questions in the demo get an honest refusal.
QUESTIONS = [
    "How do I declare path parameters in a route?",
    "How do I enable CORS so a browser frontend can call the API?",
    "How do I return a different status code like 201?",
    "How do I use WebSockets in FastAPI?",
    "What is dependency injection in FastAPI?",
    "How do I run code when the app starts up?",
    "How do I bake bread?",
    "How do I configure OAuth2 scopes in AWS Cognito?",
]


def main() -> int:
    store = Store(DB)
    if store.stats()["documents"] == 0:
        store.ingest(CORPUS, licence="MIT", snapshot_date="2026-11-19")
    answers = {}
    for q in QUESTIONS:
        a = answer(store, q)
        answers[q] = {
            "question": a.question,
            "refusal": a.refusal,
            "text": a.text,
            "citations": a.citations,
            "retrieved": a.retrieved,
            "citation_check": a.citation_check,
        }
    docs = [
        dict(r)
        for r in store.conn.execute(
            "SELECT source_path, title, licence, snapshot_date"
            " FROM documents ORDER BY source_path"
        )
    ]
    cases = [
        json.loads(line)
        for line in (ROOT / "eval" / "cases.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    payload = {
        "questions": QUESTIONS,
        "answers": answers,
        "corpus": {"stats": store.stats(), "documents": docs},
        "eval_cases": cases,
        "evals": load_results(ROOT / "eval"),
        "snapshot_date": "2026-11-19",
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(answers)} answers, "
          f"{len(docs)} docs, {len(payload['evals'])} eval runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
