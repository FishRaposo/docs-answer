"""Environment/settings seam — the only place env vars are read.

Defaults keep the no-infra promise: SQLite file under ./data, dev session
secret, mock providers. Real adapters are optional and behind explicit flags.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    title: str = "Docs Answer"
    data_dir: Path = field(
        default_factory=lambda: Path(os.environ.get("DATA_DIR", REPO_ROOT / "data"))
    )
    migrations_dir: Path = field(
        default_factory=lambda: REPO_ROOT / "backend" / "migrations"
    )
    session_secret: str = field(
        default_factory=lambda: os.environ.get("SESSION_SECRET", "")
    )
    # Provider flags: empty/None means the deterministic mock is used.
    real_model_adapter: str | None = field(
        default_factory=lambda: os.environ.get("REAL_MODEL_ADAPTER") or None
    )


settings = Settings()

if not settings.session_secret:
    from shared.auth.session import DEV_SECRET

    settings.session_secret = DEV_SECRET
