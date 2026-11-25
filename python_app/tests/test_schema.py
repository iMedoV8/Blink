"""Schema tests: the database meets EVENT-LOG (event records) and the brief's 7-column table."""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "storage"))
import db  # noqa: E402

BRIEF_COLUMNS = ["Session_ID", "Timestamp", "Behavior", "EAR", "Head_Pose", "Confidence", "Alert"]


def _fresh(tmp_path: Path) -> sqlite3.Connection:
    return db.connect(db.init_db(tmp_path / "t.sqlite"))


def _session(conn: sqlite3.Connection, sid: str = "S01") -> None:
    conn.execute(
        "INSERT INTO sessions (session_id, session_type, started_utc) VALUES (?, 'demo', ?)",
        (sid, "2026-11-23T08:15:00Z"),
    )


def test_event_log_brief_export_has_the_seven_brief_columns(tmp_path):
    conn = _fresh(tmp_path)
    cols = [r[1] for r in conn.execute("PRAGMA table_info(brief_export)")]
    assert cols == BRIEF_COLUMNS


def test_event_log_event_with_alert_exports_as_on_and_without_as_off(tmp_path):
    conn = _fresh(tmp_path)
    _session(conn)
    conn.executemany(
        "INSERT INTO events (event_id, session_id, behavior, start_t_ms, start_utc, ear_min,"
        " head_pose, peak_prob, alert_level) VALUES (?, 'S01', ?, ?, ?, ?, ?, ?, ?)",
        [
            ("E1", "Drowsy", 1000, "2026-11-23T08:15:32Z", 0.17, "Forward", 0.92, "WARNING"),
            ("E2", "Using Phone", 2000, "2026-11-23T08:16:05Z", 0.29, "Down/Side", 0.88, "OFF"),
        ],
    )
    rows = conn.execute("SELECT Behavior, Alert FROM brief_export").fetchall()
    assert rows == [("Drowsy", "ON"), ("Using Phone", "OFF")]


def test_event_log_unknown_label_is_rejected_for_events(tmp_path):
    conn = _fresh(tmp_path)
    _session(conn)
    try:
        conn.execute(
            "INSERT INTO events (event_id, session_id, behavior, start_t_ms, start_utc)"
            " VALUES ('E9', 'S01', 'Sleeping', 0, '2026-11-23T08:15:00Z')"
        )
    except sqlite3.IntegrityError:
        return
    raise AssertionError("an event label outside the brief's categories was accepted")


def test_event_log_missing_ear_stays_null_in_the_export(tmp_path):
    conn = _fresh(tmp_path)
    _session(conn)
    conn.execute(
        "INSERT INTO events (event_id, session_id, behavior, start_t_ms, start_utc)"
        " VALUES ('E3', 'S01', 'Distracted', 0, '2026-11-23T08:15:00Z')"
    )
    assert conn.execute("SELECT EAR, Alert FROM brief_export").fetchone() == (None, "OFF")


def test_init_db_is_idempotent(tmp_path):
    path = tmp_path / "t.sqlite"
    db.init_db(path)
    db.init_db(path)
    assert db.connect(path).execute("SELECT count(*) FROM sessions").fetchone() == (0,)
