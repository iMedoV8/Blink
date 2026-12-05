import csv
import re
from dataclasses import fields

import cv2
import numpy as np
import pytest

from python_app.outside_measure import measure_video, write_rows
from python_app.vision import FrameFeatures


class FakeVision:
    def __init__(self):
        self.timestamps = []

    def process(self, frame):
        self.timestamps.append(frame.t_ms)
        return FrameFeatures(
            t_ms=frame.t_ms,
            face_visible=True,
            visibility=1.0,
            ear_l=0.3,
            ear_r=0.3,
            ear_avg=0.3,
            mar=0.2,
            yaw_deg=0.0,
            pitch_deg=0.0,
            roll_deg=0.0,
            hand_mouth_d=None,
            hand_ear_d=None,
            obj_class=None,
            obj_score=None,
        )


def make_video(path, fps):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (64, 48))
    try:
        assert writer.isOpened(), f"OpenCV could not open an MJPG writer for {path}"
        for colour in range(20):
            writer.write(np.full((48, 64, 3), colour, dtype=np.uint8))
    finally:
        writer.release()

    capture = cv2.VideoCapture(str(path))
    try:
        assert capture.isOpened(), f"OpenCV could not read the generated MJPG video at {path}"
        frame_count = 0
        while capture.read()[0]:
            frame_count += 1
        assert frame_count == 20, f"Expected 20 MJPG frames in {path}, decoded {frame_count}"
    finally:
        capture.release()
    return path


@pytest.fixture
def video_file(tmp_path):
    return make_video(tmp_path / "drive.one.avi", fps=20)


def test_stat_models_processes_every_frame_and_keeps_rows_at_observation_hz(video_file):
    vision = FakeVision()
    rows = measure_video(video_file, "DMD-01", "safe_drive", vision, observation_hz=10)

    assert vision.timestamps == list(range(0, 1000, 50))
    assert [row["t_ms"] for row in rows] == list(range(0, 1000, 100))


def test_stat_models_csv_columns_are_frame_features_and_video_metadata(video_file, tmp_path):
    rows = measure_video(video_file, "DMD-01", "safe_drive", FakeVision(), observation_hz=10)
    out_path = tmp_path / "single.csv"
    write_rows(rows, out_path)

    with out_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        expected = [field.name for field in fields(FrameFeatures)]
        assert reader.fieldnames == [*expected, "participant_code", "video_id", "label"]
        row = next(reader)
    assert (row["participant_code"], row["video_id"], row["label"]) == (
        "DMD-01",
        "drive.one",
        "safe_drive",
    )
    assert row["hand_mouth_d"] == ""


def test_stat_models_appends_two_videos_with_one_header(video_file, tmp_path):
    second = make_video(tmp_path / "drive.two.avi", fps=25)
    out_path = tmp_path / "outside.csv"
    for path, participant in ((video_file, "DMD-01"), (second, "DMD-02")):
        rows = measure_video(path, participant, "safe_drive", FakeVision(), observation_hz=10)
        write_rows(rows, out_path)

    with out_path.open(encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))
    assert [row["video_id"] for row in rows] == ["drive.one"] * 10 + ["drive.two"] * 7
    assert [int(row["t_ms"]) for row in rows[10:]] == [0, 120, 240, 360, 480, 600, 720]


def test_stat_models_missing_video_error_identifies_path(tmp_path):
    path = tmp_path / "missing.avi"
    with pytest.raises((FileNotFoundError, ValueError), match=re.escape(str(path))):
        measure_video(path, "DMD-01", "safe_drive", FakeVision(), observation_hz=10)
