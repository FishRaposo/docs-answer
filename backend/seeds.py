"""Seed registry — the consumer fills this dict with named seed callables.

Each seeder takes a connection and inserts deterministic fixture data. Names
are stable; re-running is a no-op (shared.db.seed tracks seed_runs).
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable

# Consumer example:
#   def seed_users(conn): ...
#   SEEDERS = {"users": seed_users}
SEEDERS: dict[str, Callable[[sqlite3.Connection], None]] = {}
