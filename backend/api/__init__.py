"""API router aggregation — register the repo's routers here."""

from __future__ import annotations

from fastapi import APIRouter

from .answer import router as answer_router
from .corpus import router as corpus_router
from .evals import router as evals_router
from .health import router as health_router

router = APIRouter()
router.include_router(health_router)
router.include_router(answer_router)
router.include_router(evals_router)
router.include_router(corpus_router)
