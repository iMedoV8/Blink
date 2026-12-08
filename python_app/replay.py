"""Play recorded measurements through Blink without touching the source database."""

import sqlite3
from contextlib import closing
from dataclasses import fields
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from python_app.vision import FrameFeatures

COLUMNS = tuple(f.name for f in fields(FrameFeatures) if f.name != "face_visible")


def replay_frames(db_path: Path, session_id: str):
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        sql = f"SELECT {', '.join(COLUMNS)} FROM observations WHERE session_id = ? ORDER BY t_ms"  # noqa: S608
        for row in conn.execute(sql, (session_id,)):
            values = dict(zip(COLUMNS, row, strict=True))
            values["visibility"] = values["visibility"] or 0
            yield FrameFeatures(face_visible=values["visibility"] > 0, **values)


class ReplayWorker(QThread):
    result = Signal(object)
    notice = Signal(str)

    def __init__(self, db_path, session_id, pipeline):
        super().__init__()
        self.db_path = db_path
        self.session_id = session_id
        self.pipeline = pipeline

    def run(self) -> None:
        previous = None
        try:
            with closing(replay_frames(self.db_path, self.session_id)) as frames:
                for frame in frames:
                    remaining = 0 if previous is None else frame.t_ms - previous
                    while remaining > 0 and not self.isInterruptionRequested():
                        wait_ms = min(remaining, 50)
                        self.msleep(wait_ms)
                        remaining -= wait_ms
                    if self.isInterruptionRequested():
                        return
                    self.result.emit(self.pipeline.step(frame))
                    previous = frame.t_ms
        except sqlite3.Error as error:
            self.notice.emit(f"Could not read the replay: {error}")
            return
        self.notice.emit(
            "Replay complete" if previous is not None else "No measurements for this session."
        )
