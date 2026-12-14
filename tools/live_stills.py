"""Render Blink Live stills from synthetic data (no camera, no face): one PNG per state and size.

    QT_QPA_PLATFORM=offscreen .venv/bin/python tools/live_stills.py --out docs/screens/live

Every number in these pictures is example data, and the face is a drawn landmark mesh.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication  # noqa: E402

from python_app.detector import Prompt, StepResult  # noqa: E402
from python_app.window import BlinkWindow  # noqa: E402

STATES = ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"]
ALERTS = {"warning_after_ms": 1500, "critical_after_ms": 4000}
SIZES = {"1920x1080": (1920, 1080), "1280x800": (1280, 800), "1024x640": (1024, 640)}
HUD_BOUNDS = {
    "source": "personal",
    "ear_threshold": 0.17,
    "ear_open_mu": 0.29,
    "ear_open_sd": 0.03,
    "yaw_mu": 0.0,
    "yaw_sd": 6.0,
    "pitch_mu": 4.0,
    "pitch_sd": 6.0,
    "head_pose_z": 2.58,
}


def face(cx=0.5, cy=0.47, w=0.17, closed=0.0):
    """A synthetic face mesh: oval, two eye contours and the lips, as normalised points."""
    oval = [
        (cx + w * math.cos(a), cy + 1.35 * w * math.sin(a))
        for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)
    ]

    def eye(x0):
        h = 0.018 * (1 - closed) + 0.002
        return [
            (x0 - 0.035, cy - 0.06),
            (x0 - 0.012, cy - 0.06 - h),
            (x0 + 0.012, cy - 0.06 - h),
            (x0 + 0.035, cy - 0.06),
            (x0 + 0.012, cy - 0.06 + h),
            (x0 - 0.012, cy - 0.06 + h),
        ]

    lips = [
        (cx + 0.06 * math.cos(a), cy + 0.13 + 0.022 * math.sin(a))
        for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)
    ]
    nose = [(cx, cy - 0.03 + 0.02 * i) for i in range(5)]
    return {
        "oval": oval,
        "right_eye": eye(cx - 0.065),
        "left_eye": eye(cx + 0.065),
        "lips": lips,
        "nose": nose,
    }


def frame():
    img = np.full((720, 1280, 3), 18, dtype=np.uint8)
    img[:, :, 0] = 26  # a dim blue-grey room, no person
    return img


def feed(
    w,
    seconds,
    state,
    probs,
    alert=None,
    level="OFF",
    alert_from=None,
    t0=0,
    closed=0.0,
    unknown_at=(),
    detail=None,
):
    t = t0
    for i in range(int(seconds * 10)):
        t = t0 + i * 100
        st = "Unknown" if any(a <= t < b for a, b in unknown_at) else state
        p = None if st == "Unknown" else probs
        ear = None if st == "Unknown" else 0.29 - 0.18 * closed + 0.02 * math.sin(i / 3)
        yaw = None if st == "Unknown" else 4 * math.sin(i / 17)
        pitch = None if st == "Unknown" else 6 + 3 * math.sin(i / 11)
        opened = [alert] if alert and t == alert_from else []
        r = StepResult(
            t,
            st,
            p,
            alert_level=level if (alert_from is None or t >= alert_from) else "OFF",
            opened=opened,
            image=frame(),
            fps=24.0,
            measurements=(ear, yaw, pitch),
            blink_rate=None if st == "Unknown" else (24.0 if closed > 0.5 else 12.0),
            hud_bounds=HUD_BOUNDS,
            detail=detail,
        )
        r.alert_state = alert if (alert and alert_from is not None and t >= alert_from) else None
        r.alert_ms = (t - alert_from) if r.alert_state else None
        r.face_points = None if st == "Unknown" else face(closed=closed)
        r.sound_on = True
        w.show_result(r)
    return t


def history(w):
    """About 60 s of example data with a few ended events and a face-lost gap."""
    p_norm = {
        "Normal": 0.91,
        "Drowsy": 0.03,
        "Distracted": 0.03,
        "Using Phone": 0.01,
        "Eating": 0.01,
        "Drinking": 0.01,
    }
    t = feed(w, 14, "Normal", p_norm)
    t = feed(
        w,
        4,
        "Drinking",
        {**p_norm, "Normal": 0.2, "Drinking": 0.74},
        alert="Drinking",
        level="INFO",
        alert_from=t + 200,
        t0=t + 100,
    )
    t = feed(w, 12, "Normal", p_norm, t0=t + 100, unknown_at=((t + 4000, t + 6500),))
    t = feed(
        w,
        5,
        "Distracted",
        {**p_norm, "Normal": 0.2, "Distracted": 0.7},
        alert="Distracted",
        level="INFO",
        alert_from=t + 200,
        t0=t + 100,
    )
    return feed(w, 20, "Normal", p_norm, t0=t + 100)


def shoot(app, w, path):
    from PySide6.QtTest import QTest

    QTest.qWait(450)  # let the fades finish
    w.grab().save(str(path))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/screens/live")
    ap.add_argument("--sizes", default=",".join(SIZES))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    for size in args.sizes.split(","):
        W, H = SIZES[size]

        def window(states=STATES, status="UNCALIBRATED: trained on simulated data", W=W, H=H):
            w = BlinkWindow(states, status, alerts=ALERTS if states else None)
            w.set_session_info(session="S20261211140207", participant="P03", params_version="v0")
            w._fitted_to_screen = True  # the offscreen screen is small; draw at the asked size
            w.setMinimumSize(W, H)
            w.resize(W, H)
            w.show()
            app.processEvents()
            return w

        w = window()
        t = history(w)
        shoot(app, w, out / f"live-normal-{size}.png")
        d = {
            "Normal": 0.09,
            "Drowsy": 0.82,
            "Distracted": 0.04,
            "Using Phone": 0.02,
            "Eating": 0.02,
            "Drinking": 0.01,
        }
        t = feed(
            w,
            2.6,
            "Drowsy",
            d,
            alert="Drowsy",
            level="WARNING",
            alert_from=t + 100,
            t0=t + 100,
            closed=0.9,
        )
        shoot(app, w, out / f"live-warning-{size}.png")
        t = feed(
            w,
            2.2,
            "Drowsy",
            d,
            alert="Drowsy",
            level="CRITICAL",
            alert_from=t - 2500,
            t0=t + 100,
            closed=1.0,
        )
        shoot(app, w, out / f"live-critical-{size}.png")
        for name, level in (("Sleeping", "CRITICAL"), ("Yawning", "WARNING")):
            t = feed(
                w,
                1.2,
                "Drowsy",
                d,
                alert="Drowsy",
                level=level,
                alert_from=t - 3200,
                t0=t + 100,
                closed=1.0 if name == "Sleeping" else 0.2,
                detail=name,
            )
            shoot(app, w, out / f"live-{name.lower()}-{size}.png")
        t = feed(w, 3, "Unknown", None, t0=t + 100)
        shoot(app, w, out / f"live-unknown-{size}.png")
        w.help.toggle()
        shoot(app, w, out / f"live-help-{size}.png")
        w.close()

        w = window()
        history(w)
        w.show_result(
            StepResult(
                70000,
                "Normal",
                d,
                prompt=Prompt(
                    "Personal set-up · step 1 of 3 · P03",
                    "Look straight ahead at the road",
                    "7 s",
                    0.3,
                ),
                image=frame(),
                fps=24.0,
                measurements=(0.28, 1.0, 5.0),
            )
        )
        shoot(app, w, out / f"live-setup-{size}.png")
        w.close()

        w = window()
        w.show_status("ready", "")
        w.show_checks(
            {
                "camera": {"ok": True, "text": "MacBook Air Camera"},
                "params": {"ok": True, "text": "v0 · simulated, not calibrated"},
                "vision": {"ok": True, "text": "face, hands and YOLO loaded"},
                "database": {"ok": True, "text": "data/blink.sqlite"},
            }
        )
        r = StepResult(0, "Unknown", None, image=frame(), fps=24.0)
        r.face_points = face()
        w.show_result(r)
        shoot(app, w, out / f"live-ready-{size}.png")
        w.close()

        w = window([], "UNCALIBRATED: no params file")
        shoot(app, w, out / f"live-no-params-{size}.png")
        w.close()
    print(f"stills written to {out}")


if __name__ == "__main__":
    main()
