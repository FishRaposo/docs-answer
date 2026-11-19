"""Eval routes: published case set + dated result artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Request

from docs_answer.evals import load_results

from ..deps import get_request_id
from ..envelope import ok

router = APIRouter()

EVAL_DIR = Path(__file__).resolve().parents[2] / "eval"


@router.get("/evals")
def evals(request: Request) -> dict[str, object]:
    """Eval cases plus the dated result artifacts (newest first)."""
    request_id = get_request_id(request)
    cases_path = EVAL_DIR / "cases.jsonl"
    cases = [
        json.loads(line)
        for line in cases_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return ok({"cases": cases, "runs": load_results(EVAL_DIR)}, request_id)
