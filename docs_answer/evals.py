"""Eval runner: score the deterministic answerer over eval/cases.jsonl.

Categories: answerable (expect "answer"), refusal-required ("refuse"),
citation-sensitive ("answer" + every citation must resolve). Results are
written as a dated JSON artifact under eval/results/ — the numbers in
docs/EVALS.md come from those files, never from memory."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .answer import answer
from .store import Store

CASES = "cases.jsonl"


@dataclass
class CaseResult:
    id: str
    category: str
    expect: str
    refused: bool
    correct: bool
    source_hit: bool | None
    citations_valid: bool
    top_source: str


def _source_hit(expected: list[str], retrieved: list[dict]) -> bool | None:
    if not expected:
        return None
    have = {r["source"] for r in retrieved}
    return any(e in h for e in expected for h in have)


def run_cases(store: Store, cases: list[dict]) -> list[CaseResult]:
    out: list[CaseResult] = []
    for c in cases:
        a = answer(store, c["question"])
        expect = c["expect"]
        cat = c.get("category", "answerable")
        correct = (a.refusal if expect == "refuse" else not a.refusal)
        cited = {x["n"] for x in a.citations}
        checked = a.citation_check.get("unsupported") == []
        citations_valid = checked and cited <= {r["n"] for r in a.retrieved}
        out.append(
            CaseResult(
                id=c["id"],
                category=cat,
                expect=expect,
                refused=a.refusal,
                correct=correct,
                source_hit=_source_hit(c.get("sources", []), a.retrieved),
                citations_valid=citations_valid,
                top_source=a.retrieved[0]["source"] if a.retrieved else "",
            )
        )
    return out


def summarise(results: list[CaseResult]) -> dict:
    def pct(ok: int, n: int) -> float:
        return round(ok / n, 3) if n else 0.0

    by_cat: dict[str, list[CaseResult]] = {}
    for r in results:
        by_cat.setdefault(r.category, []).append(r)
    cats = {
        cat: {
            "n": len(rs),
            "correct": sum(r.correct for r in rs),
            "accuracy": pct(sum(r.correct for r in rs), len(rs)),
        }
        for cat, rs in sorted(by_cat.items())
    }
    hits = [r for r in results if r.source_hit is not None]
    answered = [r for r in results if not r.refused]
    return {
        "total": len(results),
        "correct": sum(r.correct for r in results),
        "accuracy": pct(sum(r.correct for r in results), len(results)),
        "by_category": cats,
        "source_hit_rate": pct(sum(bool(r.source_hit) for r in hits), len(hits)),
        "citation_valid_rate": pct(sum(r.citations_valid for r in answered), len(answered)),
        "refusals": sum(r.refused for r in results),
    }


def run_eval(store: Store, eval_dir: Path, run_id: str) -> int:
    path = eval_dir / CASES
    cases = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    results = run_cases(store, cases)
    summary = summarise(results)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = {
        "run_id": run_id,
        "date": stamp,
        "model": "deterministic-mock",
        "n_cases": len(cases),
        "summary": summary,
        "cases": [r.__dict__ for r in results],
    }
    results_dir = eval_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    dest = results_dir / f"{stamp}-{run_id}.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"wrote": dest.name, "summary": summary}, indent=2))
    return 0


def load_results(eval_dir: Path) -> list[dict]:
    """Newest-first dated result artifacts, for the backend/UI."""
    results_dir = eval_dir / "results"
    if not results_dir.is_dir():
        return []
    files = sorted(results_dir.glob("*.json"), reverse=True)
    return [json.loads(f.read_text(encoding="utf-8")) for f in files]
