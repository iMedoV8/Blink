# python_app/tests/test_vision.py
import dataclasses
import sqlite3

from python_app.storage.db import SCHEMA
from python_app.vision import FrameFeatures


def test_monitoring_frame_features_match_the_observations_table():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA.read_text())
    columns = {row[1] for row in conn.execute("PRAGMA table_info(observations)")}
    fields = {f.name for f in dataclasses.fields(FrameFeatures)} - {"face_visible"}
    assert fields <= columns  # every field has a column
