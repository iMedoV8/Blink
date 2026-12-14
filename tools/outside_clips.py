# tools/outside_clips.py
"""Measure public action clips with Blink's own code, for R to train on (D-031).

    python -m tools.outside_clips --root ~/blink-outside

Reads  <root>/videos/<source>__<action>/*.mp4|avi
Writes <root>/rows/<source>__<action>.csv   one row per observation, the live app's measurements
       <root>/clips.csv                     one row per clip: how usable it is
       <root>/sheets/*.jpg                  contact sheets, to mark when the action happens

Everything stays outside the repository. This file measures; it decides nothing about behaviour.
"""

import argparse
import csv
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path

import cv2
import numpy as np

SETTINGS = Path("r/blinkstats/inst/config/settings.yml")
LIVE_FPS = 15  # SPEED-FPS: measure about as many frames per second as the live app does
THUMB_W, THUMB_H, COLUMNS = 150, 112, 10  # contact sheets: one picture per second
HMDB_TAIL = re.compile(r"_[a-z]_(cm|nm)_np\d_(ba|fr|le|ri)_(goo|med|bad)_\d+$")
MODELS: dict = {}  # one YOLO per worker process; the trackers are new for every clip


def setting(name: str) -> float:
    """One number from R's settings file (no YAML package needed for `name: number` lines)."""
    return float(re.search(rf"^\s+{name}:\s*([0-9.]+)", SETTINGS.read_text(), re.M).group(1))


def source_video(path: Path) -> str:
    """The original video a clip was cut from. Clips of one video never split across folds."""
    if path.parent.name.startswith("hmdb"):
        return "hmdb-" + HMDB_TAIL.sub("", path.stem)
    return "k600-" + path.stem[:11]  # the 11-character video id


def measure(path_text: str) -> tuple[dict, list[dict], list[np.ndarray]]:
    from python_app.camera import Frame
    from python_app.vision import Vision

    path = Path(path_text)
    interval_ms = 1000 / setting("observation_hz")
    vision = Vision.create(
        yolo_every_n=int(setting("yolo_every_n_frames")),
        yolo_conf=setting("yolo_conf"),
        hand_conf=setting("hand_conf"),
    )
    if "yolo" in MODELS:
        vision.objects.model = MODELS["yolo"]
    MODELS["yolo"] = vision.objects.model

    capture = cv2.VideoCapture(path_text)
    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    stride = max(1, round(fps / LIVE_FPS))
    rows, thumbs, faces, kept_ms, index = [], [], 0, None, -1
    while True:
        ok, image = capture.read()
        index += 1
        if not ok:
            break
        if index % stride:
            continue
        t_ms = int(index * 1000 / fps)
        features = vision.process(Frame(image=image, t_ms=t_ms))
        if kept_ms is None or t_ms - kept_ms >= interval_ms - 1:
            kept_ms = t_ms
            rows.append(asdict(features))
            faces += features.face_visible
        if t_ms >= len(thumbs) * 1000 and len(thumbs) < COLUMNS:
            h, w = image.shape[:2]
            scale = min(THUMB_W / w, THUMB_H / h)
            small = cv2.resize(image, (int(w * scale), int(h * scale)))
            tile = np.zeros((THUMB_H, THUMB_W, 3), np.uint8)
            tile[: small.shape[0], : small.shape[1]] = small
            thumbs.append(tile)
    capture.release()
    vision.face.close()
    vision.hands.close()

    clip = {
        "clip": f"{path.parent.name}/{path.stem}",
        "action": path.parent.name,
        "source": source_video(path),
        "seconds": round(index / fps, 2),
        "face_share": round(faces / len(rows), 3) if rows else 0.0,
        "n": len(rows),
    }
    for row in rows:
        del row["face_visible"]
        row.update(clip=clip["clip"], source=clip["source"])
    return clip, rows, thumbs


def write_sheet(path: Path, items: list[tuple[str, list[np.ndarray]]]) -> None:
    lines = []
    for name, thumbs in items:
        blank = np.zeros((THUMB_H, THUMB_W, 3), np.uint8)
        strip = np.hstack(thumbs + [blank] * (COLUMNS - len(thumbs)))
        cv2.putText(strip, name, (4, THUMB_H - 6), 0, 0.5, (0, 0, 0), 3)
        cv2.putText(strip, name, (4, THUMB_H - 6), 0, 0.5, (0, 255, 255), 1)
        lines.append(strip)
    cv2.imwrite(str(path), np.vstack(lines), [cv2.IMWRITE_JPEG_QUALITY, 80])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.home() / "blink-outside")
    parser.add_argument("--only", nargs="*", help="folders such as k600__texting")
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--per-sheet", type=int, default=9)
    args = parser.parse_args()
    root = args.root.expanduser()
    (root / "rows").mkdir(exist_ok=True)
    (root / "sheets").mkdir(exist_ok=True)

    for folder in sorted((root / "videos").iterdir()):
        out = root / "rows" / f"{folder.name}.csv"
        if out.exists() or (args.only and folder.name not in args.only):
            continue
        paths = sorted(str(p) for p in folder.iterdir())
        done = []
        with ProcessPoolExecutor(args.workers) as pool:
            jobs = {pool.submit(measure, p): p for p in paths}
            for job in as_completed(jobs):
                try:
                    done.append(job.result())
                except Exception as error:  # noqa: BLE001 - one broken clip must not stop the rest
                    print("skipped", Path(jobs[job]).name, repr(error)[:120])
        done.sort(key=lambda d: d[0]["clip"])
        usable = [d for d in done if d[0]["face_share"] * d[0]["n"] >= 20]  # 2 s of face
        sheet_rows = []
        for number, (clip, _, thumbs) in enumerate(usable):
            clip["tag"] = f"{folder.name.split('__')[1][:14]}#{number}"
            sheet_rows.append((clip["tag"], thumbs))
        for start in range(0, len(sheet_rows), args.per_sheet):
            page = start // args.per_sheet
            write_sheet(
                root / "sheets" / f"{folder.name}_{page}.jpg",
                sheet_rows[start : start + args.per_sheet],
            )
        rows = [r for _, clip_rows, _ in usable for r in clip_rows]
        if rows:
            with out.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        with (root / "clips.csv").open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, ["tag", "clip", "action", "source", "seconds", "face_share", "n"]
            )
            if f.tell() == 0:
                writer.writeheader()
            writer.writerows(d[0] for d in usable)
        print(folder.name, "clips", len(done), "usable", len(usable), "rows", len(rows), flush=True)


if __name__ == "__main__":
    main()
