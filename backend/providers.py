"""Provider seam — every external service has one interface, a mock on the
default path, and an optional documented real adapter behind an explicit flag.
Rules and data decisions stay deterministic; the mock never calls out.
"""

from __future__ import annotations

from typing import Protocol


class ModelProvider(Protocol):
    """The seam for any model-assisted step (compose, classify, draft)."""

    name: str

    def complete(self, prompt: str, *, context: str = "") -> str: ...


class MockModelProvider:
    """Deterministic composer: quotes the given context, never calls out."""

    name = "mock"

    def complete(self, prompt: str, *, context: str = "") -> str:
        if not context:
            return "No evidence available."
        return context


def get_model_provider() -> ModelProvider:
    """Mock by default. A real adapter is wired here only behind an explicit
    settings flag and documented in docs/NO_INFRA.md."""
    from .settings import settings

    if settings.real_model_adapter:
        raise RuntimeError(
            "Real model adapter requested but none is implemented — "
            "add it behind settings.real_model_adapter"
        )
    return MockModelProvider()
