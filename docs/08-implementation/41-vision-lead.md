# Implementation Guide — Vision Lead

| | |
|---|---|
| Document ID | BLK-DOC-41 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Vision lead |
| Reviewers | App lead, Research & reporting lead |
| Related | [Start here](40-implementation-guide.md), [App lead guide](42-app-lead.md), [Statistical Methods §2](../04-design/23-statistical-methods-specification.md#2-level-0--measurements-python), [Software Design §2.1](../04-design/19-software-design-description.md#21-python-package-layout), [Feasibility Study](../01-initiation/03-feasibility-study.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First version |

---

## What you own

You turn **camera images into numbers**. You do not decide anything: you measure. Every frame, your code answers:

- How open is each eye? (EAR)
- How open is the mouth? (MAR)
- Which way is the head pointing? (yaw, pitch, roll)
- Where are the eyes looking? (gaze)
- Is the face clearly visible at all?
- How close are the hands to the mouth and the ear?
- Is there a phone, cup, bottle or food, and how close is it to the mouth?

You hand these numbers to the App lead as one record per frame, called `FrameFeatures` (Phase 1 Step 10).

**Your folders:** `python_app/capture.py`, `python_app/vision/`, and their tests in `python_app/tests/`.

**Read first (about 1 hour):**
1. [Start here](40-implementation-guide.md), sections 0–7.
2. [Project Plan §3](../PROJECT_PLAN.md#3-how-each-behaviour-is-detected): what each behaviour looks like.
3. [Statistical Methods §2](../04-design/23-statistical-methods-specification.md#2-level-0--measurements-python): the exact formulas you implement.
4. [Interface Control Document §5](../04-design/22-interface-control-document.md#5-units-and-coordinate-conventions): units and sign conventions (which way is "positive yaw").

> ⚠️ **Your rule.** You measure; you never decide. If you catch yourself writing `if ear < 0.2:` in Python, stop. That cut-off belongs to R (rule 1 in [Start here §7](40-implementation-guide.md#7-the-rules-you-must-never-break)). Your job ends at the number.

## Your phases at a glance

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Setup and spikes | 1–6 | 1–2 | [ ] |
| 1 Sensing MVP | 1–10 | 3–6 | [ ] |
| 3 Training data | 1–2 | 7–8 | [ ] |
| 4 Speed and robustness | 1–4 | 8–11 | [ ] |
| 6 Main study | 1 | 12–13 | [ ] |
| 8 Demo | 1–2 | 14–16 | [ ] |

You have no steps in phases 2, 5 and 7: use that time to help the App lead, review pull requests, and fix bugs.

---

## Phase 0 — Setup and spikes

### Phase 0 · Step 1 — Set up your laptop

Do [Start here §3](40-implementation-guide.md#3-phase-0-for-everyone-set-up-your-laptop) completely, including the practice pull request.

- [ ] Setup done, `make check` passes

### What is a spike?

> 💡 **New idea: a spike.** A short, throw-away experiment to answer one question before building the real thing: "Can this laptop run face tracking at 15 frames per second?" You write quick, messy code in a scratch folder, write down the answer, and delete the code. Spikes stop us building a big app on top of a wrong assumption.

Do the five spikes in a folder that Git ignores, for example `scratch/` (add the line `scratch/` to `.gitignore` in your practice PR or your first branch). Record each result in the [Feasibility Study](../01-initiation/03-feasibility-study.md) table of spikes, with the laptop model, in one pull request at the end (`task/vision-spike-results`).

> ⚠️ **Spikes use only your own face**, live from the camera. Do not save frames or video. No other person is recorded before ethics approval.

### Phase 0 · Step 2 — Spike 1: how fast is the camera?

**Question:** how many frames per second does OpenCV deliver on the demo laptop?

> 💡 **New idea: frames per second (FPS).** A video is a fast series of still pictures (frames). 30 FPS means 30 pictures per second. Our target is to *process* at least 15 per second (`SPEED-FPS`).

```python
# scratch/spike1_camera.py — run with: python scratch/spike1_camera.py
import time
import cv2

cap = cv2.VideoCapture(0)                 # 0 = the first camera on the laptop
n, start = 0, time.monotonic()
while time.monotonic() - start < 10:      # measure for 10 seconds
    ok, frame = cap.read()                # ok is False if no picture came
    if not ok:
        print("no frame"); break
    n += 1
cap.release()
print(f"{n / 10:.1f} frames per second, size {frame.shape}")
```

✅ **Done when** you have written down the FPS and the frame size (for example `30.0 frames per second, size (720, 1280, 3)`).

- [ ] Spike 1 recorded

### Phase 0 · Step 3 — Spike 2: face points with MediaPipe

**Question:** how fast does MediaPipe's Face Landmarker run on each frame?

> 💡 **New idea: landmarks.** MediaPipe finds a face and returns **478 points** on it (corners of the eyes, edges of the lips, the irises…), each with x and y between 0 and 1 (fractions of the picture's width and height). Our measurements are distances between particular points.

1. Download the model file (about 4 MB) into a folder Git ignores:
   ```bash
   mkdir -p python_app/vision/models
   ```
   ```bash
   curl -L -o python_app/vision/models/face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
   ```
   Add `python_app/vision/models/` to `.gitignore`: model files are downloaded, not committed.
2. Run this spike:

```python
# scratch/spike2_face.py
import time
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

options = vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path="python_app/vision/models/face_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,            # VIDEO = frames in order, with timestamps
    num_faces=1,
    output_facial_transformation_matrixes=True,      # gives the head rotation (Phase 1 Step 6)
)
landmarker = vision.FaceLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
n, start = 0, time.monotonic()
while time.monotonic() - start < 10:
    ok, frame = cap.read()
    if not ok:
        break
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)     # OpenCV gives BGR colours; MediaPipe wants RGB
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    t_ms = int((time.monotonic() - start) * 1000)    # timestamps must always increase
    result = landmarker.detect_for_video(image, t_ms)
    n += 1
print(f"{n / 10:.1f} processed frames per second;",
      "face found" if result.face_landmarks else "no face")
```

✅ **Done when** you have the processed FPS with your face in view.

- [ ] Spike 2 recorded

### Phase 0 · Step 4 — Spike 3: hand points

Same as Spike 2, with the Hand Landmarker (21 points per hand).

```bash
curl -L -o python_app/vision/models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

Change the spike: `vision.HandLandmarkerOptions(..., num_hands=2)` and `vision.HandLandmarker.create_from_options(...)`. Measure FPS with **both** face and hand landmarkers running on each frame.

✅ **Done when** you have the FPS for face + hands together.

- [ ] Spike 3 recorded

### Phase 0 · Step 5 — Spike 4: YOLO object detection

> 💡 **New idea: YOLO.** A neural network that finds objects in a picture and draws boxes around them, with a class name ("cell phone", "cup") and a score between 0 and 1. `yolo11n` is the smallest and fastest version. It was trained on the COCO dataset, which has 80 everyday object classes, including the ones we need.

```python
# scratch/spike4_yolo.py
import time
import cv2
from ultralytics import YOLO

model = YOLO("yolo11n.pt")            # downloads the model the first time (about 5.6 MB)
cap = cv2.VideoCapture(0)
times = []
for _ in range(50):
    ok, frame = cap.read()
    t0 = time.monotonic()
    results = model.predict(frame, verbose=False)
    times.append(time.monotonic() - t0)
cap.release()
print(f"YOLO: {1000 * sum(times) / len(times):.0f} ms per frame")
for box in results[0].boxes:          # what it saw in the last frame
    print(model.names[int(box.cls)], float(box.conf))
```

Hold a phone, a cup and a bottle in view. Note which ones it finds.

✅ **Done when** you have the milliseconds per frame. If it is over 200 ms, YOLO cannot run 5 times a second; note it, and the team decides (smaller image size, or fewer runs per second).

- [ ] Spike 4 recorded

### Phase 0 · Step 6 — Spike 5: everything together

Run face + hands on every frame and YOLO on every 6th frame (about 5 times a second at 30 FPS) in one loop. Measure the overall FPS.

✅ **Done when** the result is in the Feasibility Study and the pull request `task/vision-spike-results` is merged. If the overall FPS is under 15, raise it at the weekly meeting: it changes Phase 4.

🤝 **Hand-off:** the App lead and Statistics lead need your measured FPS: it sets how often the app saves a row (`policy.observation_hz`).

- [ ] Spike 5 recorded and merged

---

## Phase 1 — Sensing MVP

This is the core of your work: a `vision` package that turns each frame into a `FrameFeatures` record. Every measurement gets a **test with a hand-computed answer**.

> 💡 **New idea: a fixture.** Ready-made test data whose correct answer you know in advance. We cannot put real faces in tests (privacy, rule 5), so our fixtures are **made-up landmark points**: we place six fake eye points by hand so that the eye openness is exactly 0.30, then check the code says 0.30.

### Phase 1 · Step 1 — Set up the vision package and fixtures

**Branch:** `task/vision-package-setup` · **Builds:** MONITORING · **About:** half a day

**What you will build:** the empty folders and a test helper that makes fake landmarks.

```
python_app/
  __init__.py
  capture.py
  vision/
    __init__.py
    landmarks.py      # point indices and the fake-landmark helper
    measures.py       # pure maths: EAR, MAR, angles, gaze, distances
    face.py           # wraps MediaPipe Face Landmarker
    hands.py          # wraps MediaPipe Hand Landmarker
    objects.py        # YOLO on its own thread
    features.py       # FrameFeatures and the code that fills it
  tests/
    test_measures.py
```

> 💡 **New idea: a module and `__init__.py`.** A **module** is one `.py` file. A **package** is a folder of modules with an `__init__.py` file inside (it can be empty). Then other code can write `from python_app.vision.measures import ear`.

**Starter code** — the point numbers we use, from MediaPipe's face mesh:

```python
# python_app/vision/landmarks.py
"""MediaPipe face-mesh point numbers used by Blink, and a fake-face helper for tests."""
import numpy as np

# Eye points in the order p1..p6 of the EAR formula (Soukupova & Cech 2016):
# p1 and p4 are the eye corners, p2/p3 the upper lid, p6/p5 the lower lid.
RIGHT_EYE = (33, 160, 158, 133, 153, 144)
LEFT_EYE = (362, 385, 387, 263, 373, 380)
MOUTH_CORNERS = (61, 291)
MOUTH_INNER = (13, 14)            # upper and lower inner lip, centre
RIGHT_IRIS, LEFT_IRIS = 468, 473  # iris centres (only in the 478-point model)
RIGHT_EYE_CORNERS = (33, 133)     # outer, inner
LEFT_EYE_CORNERS = (263, 362)     # outer, inner
EAR_SIDES = (234, 454)            # face edge near each ear (a proxy for "the ear")
N_POINTS = 478


def blank_face() -> np.ndarray:
    """478 points all at (0, 0): tests then place only the points they need."""
    return np.zeros((N_POINTS, 2))
```

**Task description:**

```text
Create the python_app/vision package skeleton for MONITORING: the folders and
empty modules listed in docs/08-implementation/41-vision-lead.md Phase 1 Step 1, the
landmarks.py file with the point indices given there, and a pytest smoke test that imports
every module. No behaviour yet.
```

Every step then follows the same loop: spec, plan and task list, tests first, code, gate, pull request ([Start here §5](40-implementation-guide.md#5-how-every-task-is-built)).

✅ **Done when** `make check` passes with the new smoke test.

- [ ] Step 1 merged

### Phase 1 · Step 2 — The camera module

**Branch:** `task/vision-camera` · **Builds:** MONITORING · **Needs:** Step 1 · **About:** 1 day

**What you will build:** `capture.py`, a `Camera` class that gives frames with a **monotonic timestamp**, counts FPS, and notices when the camera is unplugged.

> 💡 **New idea: a monotonic clock.** The computer's normal clock can jump (daylight saving, internet time sync). A **monotonic** clock only ever moves forward, so time differences are always correct. We stamp every frame with `t_ms`, milliseconds since the session started, from `time.monotonic_ns()`.

> 💡 **New idea: dependency injection (making code testable).** Tests must never open the real camera. So the `Camera` class does not create `cv2.VideoCapture` itself; it is **given** something that behaves like one. The app gives it the real camera; tests give it a fake that returns made-up frames. Same code, testable without hardware.

**Starter code:**

```python
# python_app/capture.py
import time
from dataclasses import dataclass

import numpy as np


@dataclass
class Frame:
    image: np.ndarray   # the picture, height x width x 3 (BGR colours)
    t_ms: int           # milliseconds since the camera started, monotonic


class Camera:
    def __init__(self, source):
        """source: anything with .read() -> (ok, image) and .release(), e.g. cv2.VideoCapture(0)."""
        self._source = source
        self._t0 = time.monotonic_ns()
        self.lost = False

    def read(self) -> Frame | None:
        ok, image = self._source.read()
        if not ok:                       # no picture: camera unplugged or busy
            self.lost = True
            return None                  # None, never a black frame: missing is missing
        self.lost = False
        t_ms = (time.monotonic_ns() - self._t0) // 1_000_000
        return Frame(image=image, t_ms=t_ms)

    def close(self) -> None:
        self._source.release()
```

And a test with a fake camera:

```python
# python_app/tests/test_capture.py
import numpy as np
from python_app.capture import Camera


class FakeSource:
    def __init__(self, frames):          # frames: a list of images, or None for "no picture"
        self.frames = list(frames)
    def read(self):
        img = self.frames.pop(0)
        return (img is not None), img
    def release(self):
        pass


def test_monitoring_camera_loss_returns_none_and_sets_lost():
    cam = Camera(FakeSource([np.zeros((4, 4, 3)), None]))
    assert cam.read() is not None
    assert cam.read() is None and cam.lost
```

**Task description:**

```text
Build python_app/capture.py for MONITORING as sketched in
docs/08-implementation/41-vision-lead.md Phase 1 Step 2: a Camera class taking an injected
source, monotonic t_ms, a lost flag, automatic reconnect attempts after loss (the wait between
attempts comes from the config, not a constant in the code), and an FPS counter over the last
second. Tests use a fake source only and never open a real camera.
```

✅ **Done when** the tests pass, and running a 5-line script with `Camera(cv2.VideoCapture(0))` prints increasing `t_ms` values from your own camera.

- [ ] Step 2 merged

### Phase 1 · Step 3 — Find the face points

**Branch:** `task/vision-face-tracker` · **Builds:** DROWSINESS, DISTRACTION · **Needs:** Step 2 · **About:** 1 day

**What you will build:** `face.py`, a `FaceTracker` class that wraps the MediaPipe code from Spike 2 and returns the 478 points as a NumPy array (in pixels), plus the 4×4 head transformation matrix, **or `None` when no face is found**.

> 💡 **New idea: a NumPy array.** A grid of numbers that Python can do maths on very quickly. `points` will be an array of shape `(478, 2)`: 478 rows, one per landmark, and 2 columns (x, y). `points[33]` is the point at the outer corner of the right eye.

> 💡 **New idea: wrapping a library.** Instead of calling MediaPipe all over the app, one small class talks to MediaPipe and gives the rest of the code simple results. If MediaPipe changes, only this class changes.

Convert MediaPipe's 0–1 coordinates to pixels: `x_px = x * width`, `y_px = y * height`. Distances in pixels keep the right proportions, because width and height are scaled differently.

**Task description:**

```text
Build python_app/vision/face.py for DROWSINESS and DISTRACTION: a FaceTracker
class wrapping the MediaPipe Face Landmarker in VIDEO mode (model path from the config), method
process(image, t_ms) returning a FaceObs dataclass with points (478x2, pixels) and
transform (4x4 matrix), or None when no face is detected. Follow the spike code in
docs/08-implementation/41-vision-lead.md Phase 0 Step 3. Unit tests must not load the model or a
camera: test the conversion from MediaPipe results to FaceObs with a fake result object.
```

✅ **Done when** tests pass, and a short manual check prints "face" when you look at the camera and "None" when you cover it.

- [ ] Step 3 merged

### Phase 1 · Step 4 — Eye openness (EAR) and blinks

**Branch:** `task/vision-eye-openness` · **Builds:** DROWSINESS · **Needs:** Step 3 · **About:** 1 day

> 💡 **New idea: the Eye Aspect Ratio (EAR).** The eye's height divided by its width. Open eye: about 0.25–0.35. Closed eye: close to 0. Because it is a ratio, it stays the same when you move closer to the camera. Formula (Soukupová & Čech, 2016), with six points around the eye:
>
> EAR = ( |p2 − p6| + |p3 − p5| ) / ( 2 × |p1 − p4| )
>
> |a − b| is the straight-line distance between two points.

**Starter code:**

```python
# python_app/vision/measures.py
import numpy as np


def dist(a: np.ndarray, b: np.ndarray) -> float:
    """Straight-line (Euclidean) distance between two points."""
    return float(np.linalg.norm(a - b))


def ear(points: np.ndarray, eye: tuple[int, ...]) -> float | None:
    """Eye Aspect Ratio for one eye. `eye` holds the six point numbers p1..p6."""
    p1, p2, p3, p4, p5, p6 = (points[i] for i in eye)
    width = dist(p1, p4)
    if width == 0:                       # degenerate face: no answer rather than a wrong one
        return None
    return (dist(p2, p6) + dist(p3, p5)) / (2 * width)
```

**The test — work out the answer by hand first:**

```python
# python_app/tests/test_measures.py
from pytest import approx
from python_app.vision.landmarks import RIGHT_EYE, blank_face
from python_app.vision.measures import ear


def test_drowsiness_ear_of_a_hand_made_eye_is_0_3():
    pts = blank_face()
    p1, p2, p3, p4, p5, p6 = RIGHT_EYE
    pts[p1], pts[p4] = (0, 0), (10, 0)       # width 10
    pts[p2], pts[p6] = (3, 1.5), (3, -1.5)   # height 3
    pts[p3], pts[p5] = (7, 1.5), (7, -1.5)   # height 3
    assert ear(pts, RIGHT_EYE) == approx((3 + 3) / (2 * 10))   # = 0.3
```

**Blinks.** A blink is a short run of frames where the eye is closed. But "closed" needs a cut-off, which is R's job. So in this step you only compute and return `ear_l`, `ear_r` and `ear_avg`. The App lead's engine detects blinks later using R's cut-off and blink durations from the params file (`population.blink`).

**Task description:**

```text
Add EAR to python_app/vision/measures.py for DROWSINESS: ear(points, eye)
per docs/04-design/23-statistical-methods-specification.md section 2.1, returning None when the
eye width is zero. Return ear_l, ear_r and ear_avg (the mean of the two, or the one that exists
if only one is valid, or None). Tests use hand-made landmarks with hand-computed answers,
including an open eye, a closed eye (EAR 0) and a degenerate eye (None). No thresholds.
```

✅ **Done when** the tests pass. Then look at the camera with a tiny script printing `ear_avg`: it should drop sharply when you close your eyes.

- [ ] Step 4 merged

### Phase 1 · Step 5 — Mouth opening (MAR) for yawns

**Branch:** `task/vision-mouth-opening` · **Builds:** DROWSINESS, EATING · **Needs:** Step 4 · **About:** half a day

> 💡 **New idea: the Mouth Aspect Ratio (MAR).** The same idea as EAR, for the mouth: the gap between the inner lips divided by the mouth's width. A yawn makes it large for a few seconds; chewing makes it go up and down rhythmically.
>
> MAR = |upper inner lip − lower inner lip| / |left corner − right corner|

Write `mar(points)` using `MOUTH_INNER` and `MOUTH_CORNERS`, the same way as `ear`, with a hand-computed test (for example, a mouth 40 wide and 20 open gives 0.5).

**Task description:**

```text
Add mar(points) to python_app/vision/measures.py for DROWSINESS and EATING, per
docs/04-design/23-statistical-methods-specification.md section 2.2, using the MOUTH_INNER and
MOUTH_CORNERS indices in landmarks.py. None when the mouth width is zero. Hand-computed tests.
```

✅ **Done when** tests pass and MAR rises when you open your mouth.

- [ ] Step 5 merged

### Phase 1 · Step 6 — Head angle (head pose)

**Branch:** `task/vision-head-pose` · **Builds:** DISTRACTION · **Needs:** Step 3 · **About:** 1–2 days

> 💡 **New idea: yaw, pitch and roll.** Three angles that describe where the head points, like an aeroplane:
> - **Yaw:** turning left or right (saying "no").
> - **Pitch:** looking up or down (nodding "yes").
> - **Roll:** tilting the head towards a shoulder.

> 💡 **New idea: a rotation matrix.** MediaPipe gives a 4×4 "facial transformation matrix" describing how the face is rotated and moved compared with a face looking straight at the camera. Its top-left 3×3 block is the **rotation**. A little trigonometry turns it into the three angles.

**Starter code:**

```python
# add to python_app/vision/measures.py
import math


def head_angles(transform: np.ndarray) -> tuple[float, float, float]:
    """(yaw, pitch, roll) in degrees from MediaPipe's 4x4 facial transformation matrix."""
    r = transform[:3, :3]
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.atan2(-r[2, 0], math.hypot(r[2, 1], r[2, 2])))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll
```

> ⚠️ **Check the signs.** The [ICD §5](../04-design/22-interface-control-document.md#5-units-and-coordinate-conventions) says: yaw is positive when the driver turns to **their** left; pitch is positive looking **up**. Print the angles live, turn your head, and flip a sign in the code if needed. Then write that down in a test.

**Test idea:** build a rotation matrix for a known turn (for example 30° yaw only) with `math.cos` and `math.sin`, and check `head_angles` gives back 30, 0, 0.

**Task description:**

```text
Add head_angles(transform) to python_app/vision/measures.py for DISTRACTION,
per docs/04-design/23-statistical-methods-specification.md section 2.3 and the sign conventions
in docs/04-design/22-interface-control-document.md section 5. Tests build rotation matrices for
known yaw, pitch and roll (each alone, and one combination) and check the angles come back
within 1e-6 degrees.
```

✅ **Done when** tests pass and, live, turning to your left gives a positive yaw.

- [ ] Step 6 merged

### Phase 1 · Step 7 — Where the eyes look (gaze) and face visibility

**Branch:** `task/vision-gaze-visibility` · **Builds:** DISTRACTION, CLASSIFY · **Needs:** Step 6 · **About:** 1 day

> 💡 **New idea: the gaze ratio.** You can look away without turning your head. The iris (the coloured circle) moves inside the eye. The gaze ratio says where it sits between the two eye corners: 0 at the inner corner, 1 at the outer corner, about 0.5 looking straight ahead.
>
> gaze_x = (iris.x − inner_corner.x) / (outer_corner.x − inner_corner.x)

Compute it for both eyes with `RIGHT_IRIS`/`RIGHT_EYE_CORNERS` and `LEFT_IRIS`/`LEFT_EYE_CORNERS`, then average. Do the same for `gaze_y` using the eyelid points (top and bottom), per the [Methods Spec §2.4](../04-design/23-statistical-methods-specification.md#24-gaze-ratio).

> 💡 **New idea: visibility.** How sure we are that the face is properly seen, from 0 (not at all) to 1 (clearly). A simple, honest version: the share of the 478 points that fall inside the picture, multiplied by 0 if no face was found. When the face is missing, **every** measurement is `None`, and the app will record the state as `Unknown` (rule 2).

> ⚠️ Do not decide here when visibility is "too low". The cut-off is `policy.visibility_floor` in the params file, used by the App lead.

**Task description:**

```text
Add gaze_ratio(points) and visibility(face_obs, width, height) to
python_app/vision for DISTRACTION and CLASSIFY, per sections 2.4 of
docs/04-design/23-statistical-methods-specification.md and Phase 1 Step 7 of
docs/08-implementation/41-vision-lead.md. When no face is found, visibility is 0 and every
measurement is None (never 0). Hand-computed tests, including iris exactly in the middle (0.5).
```

✅ **Done when** tests pass; live, `gaze_x` changes when you look left and right without moving your head.

- [ ] Step 7 merged

### Phase 1 · Step 8 — Hand points and hand distances

**Branch:** `task/vision-hands` · **Builds:** PHONE, EATING, DRINKING · **Needs:** Step 3 · **About:** 1–2 days

**What you will build:** `hands.py`, a `HandTracker` that wraps the Hand Landmarker (like `FaceTracker`), and two measurements:

- `hand_mouth_d`: the smallest distance from any fingertip (points 4, 8, 12, 16, 20) of any hand to the centre of the mouth.
- `hand_ear_d`: the smallest distance from any hand point to either `EAR_SIDES` point.

> 💡 **New idea: normalising a distance.** A hand 100 pixels from the mouth is close if you sit far from the camera and far if you sit close. So we divide every distance by the distance between the two eyes (the **inter-ocular distance**). Then "1.0" means "one eye-distance away", whoever and wherever you are ([ICD §5](../04-design/22-interface-control-document.md#5-units-and-coordinate-conventions)).

Both are `None` if there is no face or no hand.

**Task description:**

```text
Build python_app/vision/hands.py (HandTracker wrapping the MediaPipe Hand
Landmarker, VIDEO mode, up to 2 hands, returning HandObs or None) and add hand_mouth_d and
hand_ear_d to measures.py for PHONE, EATING and DRINKING, per section 2.5 of
docs/04-design/23-statistical-methods-specification.md and Phase 1 Step 8 of
docs/08-implementation/41-vision-lead.md. Distances are divided by the inter-ocular distance.
None when the face or the hands are missing. Hand-computed tests with fake landmarks.
```

✅ **Done when** tests pass; live, `hand_mouth_d` falls below about 1 when you touch your lips.

- [ ] Step 8 merged

### Phase 1 · Step 9 — Objects with YOLO, on its own thread

**Branch:** `task/vision-objects` · **Builds:** PHONE, EATING, DRINKING · **Needs:** Step 8 · **About:** 2 days

> 💡 **New idea: a thread.** A second line of work that runs at the same time as the main one. YOLO is slow (Spike 4). If the main loop waited for YOLO on every frame, the video would stutter. So YOLO runs on its **own thread**, about 5 times a second, and the main loop always uses the **latest** YOLO answer.

> 💡 **New idea: a queue.** A safe hand-over point between threads, like a letterbox: one thread puts frames in, the other takes them out. A queue of size 1 that throws away the old frame when a new one arrives means YOLO always works on a recent picture.

**What you will build:** `objects.py`, an `ObjectDetector` class with:
- `submit(frame)`: called by the main loop; it drops the frame unless it is time for the next YOLO run (the rate, `policy.object_hz`, comes from the params file).
- `latest() -> ObjObs | None`: the most recent result: the best-scoring object among our classes, its score, and `obj_mouth_d`, the distance from the box centre to the mouth, normalised like Step 8.

**Our classes**, selected **by name**, not by number:

```python
TARGET_CLASSES = {"cell phone": "phone", "cup": "cup", "bottle": "bottle",
                  "banana": "food", "apple": "food", "sandwich": "food", "orange": "food",
                  "hot dog": "food", "pizza": "food", "donut": "food", "cake": "food"}
# model.names maps YOLO's class numbers to these names; read it, never type the numbers.
```

> ⚠️ **No score cut-off in Python.** Use YOLO's own default and **save the raw `obj_score`**. Whether a score of 0.4 "counts" is learned by R's model from the training data.

**Task description:**

```text
Build python_app/vision/objects.py for PHONE, EATING and DRINKING: an
ObjectDetector running Ultralytics YOLO11n on a worker thread with a size-1 queue that keeps
only the newest frame, at the rate given by the caller (from params policy.object_hz), selecting
the classes by name as listed in Phase 1 Step 9 of docs/08-implementation/41-vision-lead.md, and
returning the best object's class, raw score and normalised distance to the mouth. No score
threshold in Python. Unit tests use a fake model object and never load YOLO; one test checks
the thread stops cleanly.
```

✅ **Done when** tests pass; live, holding a phone gives `obj_class = "phone"` within a second, and the video does not slow down.

- [ ] Step 9 merged

### Phase 1 · Step 10 — The FrameFeatures hand-off

**Branch:** `task/vision-frame-features` · **Builds:** MONITORING, CLASSIFY · **Needs:** Steps 4–9 · **About:** 1 day

This is the **plug** between you and the App lead (hand-off 1 in [Start here §2.1](40-implementation-guide.md#21-the-four-hand-offs)). Agree it with the App lead **before** you write it: the field names match the `observations` columns in `schema.sql`, so the App lead can save it directly.

> 💡 **New idea: a dataclass as a contract.** A dataclass lists named fields with their types. Both of you code against it. If a field is added or renamed, both sides see it immediately, and the tests break loudly instead of silently.

```python
# python_app/vision/features.py
from dataclasses import dataclass


@dataclass(frozen=True)          # frozen: nobody can change a record after it is made
class FrameFeatures:
    t_ms: int
    face_visible: bool
    visibility: float            # 0..1
    ear_l: float | None
    ear_r: float | None
    ear_avg: float | None
    mar: float | None
    yaw_deg: float | None
    pitch_deg: float | None
    roll_deg: float | None
    gaze_x: float | None
    gaze_y: float | None
    hand_mouth_d: float | None
    hand_ear_d: float | None
    obj_class: str | None
    obj_score: float | None
    obj_mouth_d: float | None
```

Then write `FeatureExtractor.process(frame) -> FrameFeatures`, which runs the face tracker, hand tracker and object detector and fills every field (with `None` where something is missing).

**Task description:**

```text
Build python_app/vision/features.py for MONITORING and CLASSIFY: the frozen
FrameFeatures dataclass exactly as in Phase 1 Step 10 of docs/08-implementation/41-vision-lead.md
(field names match the observations columns of python_app/storage/schema.sql), and a
FeatureExtractor that combines FaceTracker, HandTracker and ObjectDetector. When the face is not
found, face_visible is False, visibility is 0 and every face-based field is None. Tests use fake
trackers; one test checks every FrameFeatures field name exists as a column in schema.sql.
```

✅ **Done when** tests pass and a small script prints one `FrameFeatures` per frame from your camera, with sensible values.

🤝 **Hand-off:** tell the App lead the record is merged. They connect it to the engine and the database (App lead P1 Step 8).

- [ ] Step 10 merged; App lead informed

---

## Phase 3 — Training data

### Phase 3 · Step 1 — Help run the Group T sessions

The Research lead runs the sessions ([Research lead guide, Phase 3](44-research-lead.md#phase-3--group-t-sessions)). Your job during sessions:

1. Before each session, set the camera at the agreed position and check FPS and visibility on the operator screen.
2. Watch the live numbers. Note any moment when a measurement looks wrong (for example, EAR stuck at `None` with glasses), with the session code and time. **Never** note names.
3. After the session, write your notes in a GitHub issue (bug template, no personal data).

- [ ] Attended sessions; issues written

### Phase 3 · Step 2 — Fix the sensing bugs the sessions reveal

For each issue, follow the rule "**no fix before a failing reproduction**" ([AGENTS.md](../../AGENTS.md)):
1. Build a fixture that shows the problem (made-up landmarks reproducing the shape, not real data).
2. Write a failing test.
3. Fix the code until it passes.

- [ ] Sensing bugs from Group T fixed

---

## Phase 4 — Speed and robustness

### Phase 4 · Step 1 — A speed benchmark (`make perf`)

**Branch:** `task/vision-benchmark` · **Builds:** SPEED-FPS, SPEED-ALERT · **About:** 1–2 days

> 💡 **New idea: a benchmark.** A repeatable measurement of speed. Instead of "it feels fast", you get "17.4 frames per second, 95% of frames processed within 62 ms". Rule: **measure before optimising** ([RULES.md §4](../../RULES.md#4-performance)).

> 💡 **New idea: a percentile.** "95th percentile delay = 62 ms" means 95% of frames were faster than 62 ms. It is a better summary of "how slow is it at its worst, usually" than the average.

**What you will build:** `python_app/tools/bench.py`, which runs the full feature pipeline on the live camera for 30 seconds and prints processed FPS and the 50th and 95th percentile time per frame. Replace the `perf` target in the `Makefile` so `make perf` runs it.

> ⚠️ Python only **measures** time here. Any summary for the paper (intervals, comparisons) is computed in R from the numbers the benchmark saves to a CSV.

**Task description:**

```text
Build python_app/tools/bench.py for SPEED-FPS and SPEED-ALERT: run
FeatureExtractor on the live camera for a duration given on the command line, record the
processing time of every frame, print processed FPS and the 50th/95th percentile frame times,
and write the raw times to a CSV under data/ (git-ignored). Replace the Makefile perf target to
run it. Tests check the timing summary on a fake extractor with known delays.
```

✅ **Done when** `make perf` prints the numbers on the demo laptop, and you record them in the pull request.

- [ ] Step 1 merged; baseline recorded

### Phase 4 · Step 2 — Make it fast enough

Only if the benchmark is below 15 FPS. Measure, change **one** thing, measure again. Ideas, in order:
1. Smaller camera resolution (640×480 is enough for landmarks).
2. Run the hand landmarker only every second frame.
3. Run YOLO on a smaller image (`imgsz` argument).
4. Use a profiler to find the slowest function: `python -m cProfile -s cumtime python_app/tools/bench.py --seconds 10`.

Record before and after numbers in each pull request.

- [ ] SPEED-FPS met (or the miss recorded as a team decision)

### Phase 4 · Step 3 — Lighting, camera angle and glasses

**Builds:** CONDITIONS · **About:** 2 days

The brief asks us to test in different conditions and say honestly where it fails. With **your own face only**:
1. Record measurement logs (numbers only, not video) in: bright light, dim light (one lamp), camera in the centre, camera to the side, with and without glasses (borrow plain glasses if you do not wear any).
2. For each, run a fixed script: look forward 20 s, close eyes 3 s, turn left, turn right, look down, hold a phone, drink.
3. Save each run as a session in the database (`session_type = 'demo'`).
4. Ask the Statistics lead to summarise them in R: share of frames with a visible face, and the EAR difference between open and closed eyes, per condition.

✅ **Done when** a short conditions note exists in the Feasibility Study, listing what fails.

- [ ] Conditions note merged

### Phase 4 · Step 4 — "A phone on the desk is not phone use"

**Builds:** PHONE · **About:** 1–2 days

The brief says **using** a phone, not "a phone is visible". So the model needs evidence that the phone is **in the hand** and **near the face**. Add two measurements to `FrameFeatures` (agree them with the App lead and the Statistics lead first; they change the database schema and the params file):
- `obj_hand_overlap`: how much the phone box overlaps a hand (0–1).
- `obj_face_d`: the distance from the phone box to the face, normalised.

✅ **Done when** a fixture test shows a phone box far from any hand gives overlap 0, and the acceptance test "phone on the desk" ([Acceptance Test Plan](../06-verification/35-acceptance-test-plan.md)) has the data it needs.

- [ ] Phone evidence merged

---

## Phase 6 — Main study

### Phase 6 · Step 1 — Set up the room for every session

1. Mark the camera position and the chair position on the desk with tape, so every session is the same.
2. Prepare the two lighting set-ups (bright, dim) and note how to switch quickly.
3. Before each session: run `make perf` for 10 seconds and check visibility on the operator screen.
4. During sessions: same as Phase 3 Step 1. **No code changes** during the main study unless the team agrees a bug fix (the params and the app version are frozen).

- [ ] Room set-up documented in the Study Protocol

---

## Phase 8 — Demo

### Phase 8 · Step 1 — Install on the demo laptop

1. On the demo laptop, follow [Start here §3](40-implementation-guide.md#3-phase-0-for-everyone-set-up-your-laptop) from scratch. Note anything that went wrong and fix the guide.
2. Run `make perf` and record the numbers in the [Release & Deployment Plan](../07-delivery/37-release-and-deployment-plan.md).
3. Check the camera at the demo room's lighting, if you can visit it.

- [ ] Demo laptop ready; numbers recorded

### Phase 8 · Step 2 — Work offline

The demo room may have no internet. Make sure the laptop has, already downloaded: the MediaPipe models, `yolo11n.pt`, every Python and R package, and the latest `params_vN.json`. Turn off Wi-Fi and run the full demo once.

- [ ] Full demo runs with Wi-Fi off

Sources: [MediaPipe Face Landmarker for Python](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker/python), [MediaPipe Hand Landmarker for Python](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python), [Ultralytics predict mode](https://docs.ultralytics.com/modes/predict/), [Soukupová & Čech 2016, real-time eye blink detection using facial landmarks](https://vision.fe.uni-lj.si/cvww2016/proceedings/papers/05.pdf), [Python threading](https://docs.python.org/3.11/library/threading.html), [Python queue](https://docs.python.org/3.11/library/queue.html).
