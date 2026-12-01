from datetime import datetime

import pytest

from python_app.storage.db import (
    add_participant,
    connect,
    end_session,
    export_brief_csv,
    init_db,
    start_session,
    update_event,
    write_rows,
)


def fresh_db(tmp_path):
    """A new, empty database in a temporary folder that pytest deletes afterwards."""
    return connect(init_db(tmp_path / "test.sqlite"))


def test_event_log_a_participant_code_is_saved_once_before_their_session(tmp_path):
    conn = fresh_db(tmp_path)
    add_participant(conn, "P01")
    add_participant(conn, "P01")
    start_session(conn, "S0001", "study", participant_code="P01")
    assert conn.execute("SELECT COUNT(*) FROM participants").fetchone() == (1,)


def test_event_log_1000_rows_in_one_batch_keep_their_nulls(tmp_path):
    conn = fresh_db(tmp_path)
    start_session(conn, "S0001", "demo")
    rows = [
        {"session_id": "S0001", "t_ms": i * 100, "ear_avg": None if i % 10 == 0 else 0.3}
        for i in range(1000)
    ]
    write_rows(conn, "observations", rows)
    n, nulls = conn.execute("SELECT COUNT(*), SUM(ear_avg IS NULL) FROM observations").fetchone()
    assert (n, nulls) == (1000, 100)


def test_event_log_unknown_table_is_refused(tmp_path):
    with pytest.raises(ValueError):
        write_rows(fresh_db(tmp_path), "sessions; DROP TABLE events", [{"a": 1}])


def test_event_log_brief_csv_has_an_empty_cell_for_missing_ear(tmp_path):
    conn = fresh_db(tmp_path)
    start_session(conn, "S0001", "demo")
    write_rows(
        conn,
        "events",
        [
            {
                "event_id": "S0001-E0001",
                "session_id": "S0001",
                "behavior": "Drowsy",
                "start_t_ms": 0,
                "start_utc": "2027-03-01T10:00:00Z",
            }
        ],
    )
    update_event(
        conn,
        "S0001-E0001",
        end_t_ms=3000,
        duration_ms=3000,
        peak_prob=0.9,
        alert_level="WARNING",
    )
    end_session(conn, "S0001", valid_seconds=60)
    out = tmp_path / "brief.csv"
    assert export_brief_csv(conn, out) == 1
    lines = out.read_text().splitlines()
    local_hms = (
        datetime.fromisoformat("2027-03-01T10:00:00+00:00").astimezone().strftime("%H:%M:%S")
    )
    assert lines[0] == "Session_ID,Timestamp,Behavior,EAR,Head_Pose,Confidence,Alert,Timestamp_UTC"
    assert lines[1] == f"S0001,{local_hms},Drowsy,,,0.9,ON,2027-03-01T10:00:00Z"
