"""Question answering: one route, one seam into the docs_answer package.

Answers are composed only from retrieved passages; insufficient evidence
is a refusal, never a guess. Every call is logged to the answers table
for audit — the log is what makes "the demo replays real outputs" true.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from docs_answer.answer import answer
from docs_answer.store import Store

from ..deps import get_request_id, get_store
from ..envelope import ok

router = APIRouter()


class AskBody(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@router.post("/ask")
def ask(
    body: AskBody,
    request: Request,
    store: Store = Depends(get_store),
) -> dict[str, object]:
    request_id = get_request_id(request)
    a = answer(store, body.question.strip())
    store.conn.execute(
        "INSERT INTO answers (question,answer,citations_json,refusal,retrieved_json)"
        " VALUES (?,?,?,?,?)",
        (
            body.question.strip(),
            a.text,
            json.dumps(a.citations),
            int(a.refusal),
            json.dumps(a.retrieved),
        ),
    )
    store.conn.commit()
    return ok(
        {
            "question": a.question,
            "refusal": a.refusal,
            "text": a.text,
            "citations": a.citations,
            "retrieved": a.retrieved,
            "citation_check": a.citation_check,
        },
        request_id,
    )
