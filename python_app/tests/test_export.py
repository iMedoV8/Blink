import csv
import os
import subprocess
import sys
from contextlib import closing

import pytest

from python_app.storage.db import connect, init_db, start_session, write_rows


@pytest.mark.parametrize("use_make", [False, True])
def test_event_log_export_cli_has_the_brief_columns_and_optional_session(tmp_path, use_make):
    db_path = init_db(tmp_path / "export.sqlite")
    output = tmp_path / "brief.csv"
    with closing(connect(db_path)) as conn:
        for session_id in ("S01", "S02"):
            start_session(conn, session_id, "demo")
            write_rows(
                conn,
                "events",
                [
                    {
                        "session_id": session_id,
                        "event_id": f"{session_id}-E0001",
                        "start_t_ms": 0,
                        "start_utc": "2027-03-01T10:00:00Z",
                        "behavior": "Drowsy",
                        "alert_level": "WARNING",
                        "peak_prob": 0.9,
                    }
                ],
            )
    if use_make:
        command = ["make", "export", f"PY={sys.executable}", f"DB={db_path}", f"OUT={output}"]
    else:
        command = [
            sys.executable,
            "-m",
            "python_app.storage.export",
            "--db",
            str(db_path),
            "--out",
            str(output),
            "--session",
            "S02",
        ]
    run = subprocess.run(  # noqa: S603
        command, capture_output=True, text=True, env={**os.environ, "TZ": "UTC"}
    )
    assert run.returncode == 0, run.stderr
    with output.open(newline="", encoding="utf-8") as handle:
        header, *rows = csv.reader(handle)
    assert header == [
        "Session_ID",
        "Timestamp",
        "Behavior",
        "EAR",
        "Head_Pose",
        "Confidence",
        "Alert",
        "Timestamp_UTC",
    ]
    assert rows == [
        [session_id, "10:00:00", "Drowsy", "", "", "0.9", "ON", "2027-03-01T10:00:00Z"]
        for session_id in (["S01", "S02"] if use_make else ["S02"])
    ]
