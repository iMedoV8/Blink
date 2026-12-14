"""Measure one outside video and append its sampled features for blinkstats."""

import argparse
import csv
import math
from dataclasses import asdict
from pathlib import Path

import cv2

from python_app.camera import Frame

PARAMS_FILE = "models/params_v0.json"


def measure_video(
    path: Path | str, participant: str, label: str, vision, observation_hz: float
) -> list[dict]:
    """Process every decoded frame in video time and keep rows at the configured rate."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Video file not found: {path}")
    if not math.isfinite(observation_hz) or observation_hz <= 0:
        raise ValueError("observation_hz must be positive and finite")

    rows = []
    interval_ms = 1000 / observation_hz
    last_kept_ms = None
    frame_index = 0
    video_id = path.stem
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise ValueError(f"Could not open video: {path}")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            raise ValueError(f"Invalid video frame rate ({fps}): {path}")

        while True:
            ok, image = capture.read()
            if not ok:
                break
            t_ms = int(frame_index * 1000 / fps)
            frame_index += 1
            features = vision.process(Frame(image=image, t_ms=t_ms))
            if last_kept_ms is None or t_ms - last_kept_ms >= interval_ms:
                rows.append(
                    dict(
                        asdict(features),
                        participant_code=participant,
                        video_id=video_id,
                        label=label,
                    )
                )
                last_kept_ms = t_ms
    finally:
        capture.release()
    return rows


def write_rows(rows: list[dict], out_path: Path | str) -> None:
    """Append measured rows and write the header if the CSV is empty."""
    if not rows:
        return
    with Path(out_path).open("a", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0]))
        if csv_file.tell() == 0:
            writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--participant", required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--params", default=PARAMS_FILE, type=Path)
    args = parser.parse_args()
    if not args.participant.startswith(("DMD-", "UTA-")):
        parser.error("--participant must start with DMD- or UTA-")

    from python_app.detector import load_params
    from python_app.vision import Vision

    params, status = load_params(args.params)
    if params is None:
        parser.error(f"{args.params}: {status}")

    timing = params["timing"]
    vision = Vision.create(
        yolo_every_n=timing["yolo_every_n_frames"],
        yolo_conf=timing["yolo_conf"],
        hand_conf=timing["hand_conf"],
    )
    rows = measure_video(args.video, args.participant, args.label, vision, timing["observation_hz"])
    write_rows(rows, args.out)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
