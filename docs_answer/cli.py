"""CLI: python -m docs_answer ingest|answer|eval|stats"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .answer import answer
from .store import Store

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "docs_answer.db"
CORPUS = ROOT / "corpus" / "fastapi"
EVAL_DIR = ROOT / "eval"


def _store() -> Store:
    return Store(DB)


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "help"
    if cmd == "ingest":
        s = _store()
        n = s.ingest(CORPUS, licence="MIT", snapshot_date="2026-11-19")
        print(json.dumps({"ingested_chunks": n, **s.stats()}))
        return 0
    if cmd == "stats":
        print(json.dumps(_store().stats()))
        return 0
    if cmd == "answer":
        q = " ".join(argv[1:]) or "How do I add query parameters?"
        a = answer(_store(), q)
        print(json.dumps({"refusal": a.refusal, "text": a.text,
                          "citations": a.citations, "retrieved": a.retrieved,
                          "citation_check": a.citation_check}, indent=2))
        return 0
    if cmd == "eval":
        from .evals import run_eval
        return run_eval(_store(), EVAL_DIR, run_id="local")
    print(__doc__)
    return 1
