"""Schema tests: the database meets EVENT-LOG (event records) and the brief's export view."""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "storage"))
import db  # noqa: E402

BRIEF_COLUMNS = [
    "Session_ID",
    "Timestamp",
    "Behavior",
    "EAR",
    "Head_Pose",
    "Confidence",
    "Alert",
    "Timestamp_UTC",
]


def _fresh(tmp_path: Path) -> sqlite3.Connection:
    return db.connect(db.init_db(tmp_path / "t.sqlite"))


def _session(conn: sqlite3.Connection, sid: str = "S01") -> None:
    conn.execute(
        "INSERT INTO sessions (session_id, session_type, started_utc) VALUES (?, 'demo', ?)",
        (sid, "2026-11-23T08:15:00Z"),
    )


def _local_hms(utc_iso: str) -> str:
    return datetime.fromisoformat(utc_iso.replace("Z", "+00:00")).astimezone().strftime("%H:%M:%S")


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


def test_event_log_brief_export_adds_normal_gaps_and_local_timestamp(tmp_path):
    conn = _fresh(tmp_path)
    _session(conn)
    conn.executemany(
        "INSERT INTO events (event_id, session_id, behavior, start_t_ms, end_t_ms, start_utc,"
        " ear_min, head_pose, peak_prob, alert_level)"
        " VALUES (?, 'S01', ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("E1", "Drowsy", 1000, 3000, "2026-11-23T08:15:32Z", 0.17, "Forward", 0.92, "WARNING"),
            (
                "E2",
                "Using Phone",
                8000,
                10000,
                "2026-11-23T08:15:39Z",
                0.29,
                "Down/Side",
                0.88,
                "OFF",
            ),
            # Touches E2 (end == next start): should NOT create a Normal gap row
            ("E3", "Drinking", 10000, 12000, "2026-11-23T08:15:41Z", 0.28, "Forward", 0.84, "INFO"),
        ],
    )
    conn.execute(
        "INSERT INTO observations (session_id, t_ms, ear_avg, p_normal, primary_state)"
        " VALUES ('S01', 5000, 0.31, 0.96, 'Normal')"
    )
    rows = conn.execute(
        "SELECT Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert, Timestamp_UTC"
        " FROM brief_export"
    ).fetchall()
    assert [r[2] for r in rows] == ["Drowsy", "Normal", "Using Phone", "Drinking"]
    assert rows[1] == (
        "S01",
        _local_hms("2026-11-23T08:15:34Z"),
        "Normal",
        0.31,
        "Forward",
        0.96,
        "OFF",
        "2026-11-23T08:15:34Z",
    )
    assert rows[0][1] == _local_hms("2026-11-23T08:15:32Z")
    assert rows[0][7] == "2026-11-23T08:15:32Z"


def test_init_db_is_idempotent(tmp_path):
    path = tmp_path / "t.sqlite"
    db.init_db(path)
    db.init_db(path)
    assert db.connect(path).execute("SELECT count(*) FROM sessions").fetchone() == (0,)


NEW_OBS_COLUMNS = (
    "gaze_down",
    "gaze_side",
    "jaw_open",
    "mouth_pucker",
    "phone_score",
    "phone_face_d",
    "cup_score",
    "cup_mouth_d",
    "food_score",
    "food_mouth_d",
)


def test_monitoring_init_db_migrates_legacy_observations_table_without_data_loss(tmp_path):
    path = tmp_path / "legacy.sqlite"
    with sqlite3.connect(path) as conn:
        conn.executescript(
            """
            CREATE TABLE sessions (
              session_id TEXT PRIMARY KEY,
              participant_code TEXT,
              session_type TEXT NOT NULL,
              lighting TEXT,
              camera_angle TEXT,
              started_utc TEXT NOT NULL,
              ended_utc TEXT,
              valid_seconds REAL,
              params_version TEXT,
              app_version TEXT
            );
            CREATE TABLE observations (
              observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id TEXT NOT NULL REFERENCES sessions(session_id),
              t_ms INTEGER NOT NULL,
              setup_step TEXT,
              ear_l REAL, ear_r REAL, ear_avg REAL,
              mar REAL,
              yaw_deg REAL, pitch_deg REAL, roll_deg REAL,
              hand_mouth_d REAL, hand_ear_d REAL,
              obj_class TEXT, obj_score REAL,
              p_normal REAL, p_drowsy REAL, p_distracted REAL,
              p_phone REAL, p_eating REAL, p_drinking REAL,
              primary_state TEXT,
              visibility REAL,
              alert_level TEXT
            );
            INSERT INTO sessions (session_id, session_type, started_utc)
            VALUES ('S01', 'demo', '2026-11-23T08:15:00Z');
            INSERT INTO observations (session_id, t_ms, ear_avg, obj_class, visibility)
            VALUES ('S01', 100, 0.29, 'bottle', 1.0);
            """
        )

    db.init_db(path)
    db.init_db(path)

    with db.connect(path) as conn:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(observations)")}
        for name in NEW_OBS_COLUMNS:
            assert name in cols
        row = conn.execute(
            "SELECT ear_avg, obj_class, gaze_down, phone_face_d, cup_mouth_d"
            " FROM observations WHERE session_id = 'S01'"
        ).fetchone()
        assert row == (0.29, "bottle", None, None, None)
