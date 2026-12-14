"""SQLite access for Blink Live. Run directly to create the database from schema.sql."""

from __future__ import annotations

import csv
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = Path(__file__).with_name("schema.sql")
DEFAULT_DB = ROOT / "data" / "blink.sqlite"

ALLOWED_TABLES = {"observations", "events", "trials", "kss", "challenge"}
EVENT_FIELDS = {
    "end_t_ms",
    "duration_ms",
    "peak_prob",
    "ear_min",
    "head_pose",
    "reason",
    "alert_level",
    "alert_acknowledged",
    "sound_played",
    "incomplete",
}
OBSERVATION_MIGRATION_COLUMNS: tuple[tuple[str, str], ...] = (
    ("gaze_down", "REAL"),
    ("gaze_side", "REAL"),
    ("jaw_open", "REAL"),
    ("mouth_pucker", "REAL"),
    ("phone_score", "REAL"),
    ("phone_face_d", "REAL"),
    ("phone_hand_d", "REAL"),
    ("cup_score", "REAL"),
    ("cup_mouth_d", "REAL"),
    ("food_score", "REAL"),
    ("food_mouth_d", "REAL"),
)


def utc_now() -> str:
    """Wall-clock time as ISO-8601 UTC text, e.g. 2027-03-01T10:00:00Z."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect(path: Path = DEFAULT_DB) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _migrate_observations(conn: sqlite3.Connection) -> None:
    """Add nullable columns introduced in D-031 to pre-existing local databases."""
    existing = {row[1] for row in conn.execute("PRAGMA table_info(observations)")}
    for name, col_type in OBSERVATION_MIGRATION_COLUMNS:
        if name not in existing:
            conn.execute(f"ALTER TABLE observations ADD COLUMN {name} {col_type}")


def init_db(path: Path = DEFAULT_DB) -> Path:
    with connect(path) as conn:
        conn.executescript(SCHEMA.read_text())
        _migrate_observations(conn)
        conn.commit()
    return path


def add_participant(conn: sqlite3.Connection, participant_code: str) -> None:
    """Save a volunteer's code (P01, P02, ...) once; a session can only name a saved code."""
    conn.execute(
        "INSERT OR IGNORE INTO participants (participant_code) VALUES (?)",
        (participant_code,),
    )
    conn.commit()


def start_session(
    conn: sqlite3.Connection,
    session_id: str,
    session_type: str,
    participant_code: str | None = None,
    lighting: str | None = None,
    camera_angle: str | None = None,
    params_version: str | None = None,
) -> None:
    """Record the start of a Blink session."""
    conn.execute(
        "INSERT INTO sessions (session_id, participant_code, session_type, lighting,"
        " camera_angle, started_utc, params_version) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            session_id,
            participant_code,
            session_type,
            lighting,
            camera_angle,
            utc_now(),
            params_version,
        ),
    )
    conn.commit()


def end_session(conn: sqlite3.Connection, session_id: str, valid_seconds: float) -> None:
    """Record the end timestamp and valid-face exposure seconds for a session."""
    conn.execute(
        "UPDATE sessions SET ended_utc = ?, valid_seconds = ? WHERE session_id = ?",
        (utc_now(), valid_seconds, session_id),
    )
    conn.commit()


def write_rows(conn: sqlite3.Connection, table: str, rows: list[dict]) -> None:
    """Write many rows to one table at once. `table` must be one of ours."""
    if table not in ALLOWED_TABLES:
        raise ValueError(f"unknown table {table}")
    if not rows:
        return
    cols = list(rows[0])
    sql = f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})"  # noqa: S608
    conn.executemany(sql, [tuple(r.get(c) for c in cols) for r in rows])
    conn.commit()


def update_event(conn: sqlite3.Connection, event_id: str, **fields) -> None:
    """Change some columns of one event: update_event(conn, 'S1-E0001', alert_level='WARNING')."""
    if not fields:
        return
    unknown = set(fields) - EVENT_FIELDS
    if unknown:
        raise ValueError(f"unknown event fields {unknown}")
    sets = ", ".join(f"{name} = ?" for name in fields)
    conn.execute(f"UPDATE events SET {sets} WHERE event_id = ?", (*fields.values(), event_id))  # noqa: S608
    conn.commit()


def export_brief_csv(
    conn: sqlite3.Connection, path: Path | str, session_id: str | None = None
) -> int:
    """Write the brief's CSV from the brief_export view; returns the number of rows."""
    if session_id is None:
        cur = conn.execute("SELECT * FROM brief_export")
    else:
        cur = conn.execute("SELECT * FROM brief_export WHERE Session_ID = ?", (session_id,))
    header = [c[0] for c in cur.description]
    rows = cur.fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(["" if v is None else v for v in r] for r in rows)
    return len(rows)


if __name__ == "__main__":
    print(f"Database ready: {init_db()}")
