"""FastAPI starter: app factory, error envelope, request-id meta, health.

The consumer adds routers under `backend/api/` and registers them in
`backend/api/__init__.py`. Storage is SQLite via the vendored `shared.db`;
external providers go through `backend/providers` (mock by default).
"""

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from .api import router
from .deps import get_db_path
from .errors import ApiException
from .settings import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.title)

    # The Next dev server calls the API cross-origin; the static demo never
    # reaches this backend. Local origins only, no credentials.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.middleware("http")
    async def request_id(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request.state.request_id = uuid.uuid4().hex[:12]
        return await call_next(request)

    @app.exception_handler(ApiException)
    async def api_errors(_request: Request, exc: ApiException) -> JSONResponse:
        body: dict[str, object] = {
            "error": {"code": exc.code, "message": exc.message}
        }
        if exc.details is not None:
            body["error"]["details"] = exc.details  # type: ignore[index]
        return JSONResponse(body, status_code=exc.status)

    @app.exception_handler(Exception)
    async def unexpected(_request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            {"error": {"code": "internal_error", "message": "Unexpected error"}},
            status_code=500,
        )

    app.include_router(router, prefix="/api")
    return app


def init_storage() -> None:
    """Migrate + seed the local database on startup (idempotent)."""
    from shared.db import connect, migrate, seed

    from .seeds import SEEDERS

    conn = connect(get_db_path())
    try:
        migrate(conn, settings.migrations_dir)
        seed(conn, SEEDERS)
    finally:
        conn.close()


app = create_app()
