# python_app/bench.py
"""Speed check for SPEED-FPS and SPEED-ALERT. Run: python -m python_app.bench --seconds 30"""

import argparse
import csv
import math
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def summarise(frame_ms: list[float], seconds: float) -> dict:
    """Frames per second and the 50th / 95th percentile processing time per frame."""
    p50, p95 = np.percentile(frame_ms, [50, 95])
    return {"fps": len(frame_ms) / seconds, "p50_ms": float(p50), "p95_ms": float(p95)}


def run(camera, step, seconds: float, clock=time.perf_counter) -> list[float]:
    """Time the processing of each captured frame, in milliseconds."""
    times = []
    start = clock()
    while clock() - start < seconds:
        frame = camera.read()
        if frame is None:
            continue
        frame_start = clock()
        step(frame)
        times.append((clock() - frame_start) * 1000)
    return times


def alert_bound_ms(timing: dict, p95_ms: float, refresh_ms: float = 1000 / 60) -> float:
    """Estimate the latency from meeting the event rule to the first INFO banner."""
    return timing["step_ms"] + 1000 / timing["observation_hz"] + p95_ms + refresh_ms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--params", type=Path)
    parser.add_argument(
        "--camera-device",
        default="auto",
        metavar="NAME_OR_INDEX",
        help="camera name, capture index, or 'auto' (prefers built-in laptop camera)",
    )
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")

    from python_app.camera import Camera
    from python_app.detector import Pipeline, load_params
    from python_app.main import PARAMS_FILE
    from python_app.vision import Vision

    params, status = load_params(args.params or PARAMS_FILE)
    if params is None:
        raise SystemExit(status)

    timing = params["timing"]
    vision = Vision.create(
        yolo_every_n=timing["yolo_every_n_frames"],
        yolo_conf=timing["yolo_conf"],
        hand_conf=timing["hand_conf"],
    )
    pipeline = Pipeline(params, session_id="BENCH", started_utc=datetime.now(UTC))
    camera = Camera.open(args.camera_device)
    try:
        times = run(camera, lambda frame: pipeline.step(vision.process(frame)), args.seconds)
    finally:
        camera.close()
    if not times:
        raise SystemExit("No camera frames captured.")

    summary = summarise(times, args.seconds)
    bound = alert_bound_ms(timing, summary["p95_ms"])
    print(
        f"camera={camera.device_name or args.camera_device} "
        f"fps={summary['fps']:.1f} p50_ms={summary['p50_ms']:.1f} "
        f"p95_ms={summary['p95_ms']:.1f} alert_bound_ms={bound:.1f}"
    )
    Path("data").mkdir(exist_ok=True)
    with open("data/bench.csv", "w", newline="") as f:  # git-ignored folder
        csv.writer(f).writerows([[round(t, 2)] for t in times])


if __name__ == "__main__":
    main()
