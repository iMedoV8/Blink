"""SQLite access for SENTINEL LIVE. Run directly to create the database from schema.sql."""

from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = Path(__file__).with_name("schema.sql")
DEFAULT_DB = ROOT / "data" / "sentinel.sqlite"


def connect(path: Path = DEFAULT_DB) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path: Path = DEFAULT_DB) -> Path:
    with connect(path) as conn:
        conn.executescript(SCHEMA.read_text())
    return path


if __name__ == "__main__":
    print(f"Database ready: {init_db()}")
