# Build Guide — Vision Lead

You turn **camera images into numbers**. You measure; you never decide. Every frame, your code answers: how open are the eyes (EAR)? the mouth (MAR)? which way is the head turned? where are the hands? is there a phone, cup, bottle or food? You hand this to the App lead as one `FrameFeatures` record per frame. Then you build the study screens (personal set-up, trial prompts, sleepiness ratings) and the offline demo laptop.

> 💡 **You do not train a model.** MediaPipe and YOLO arrive already trained; you turn their output into measurements. The only model that is trained is the Model lead's, in R.

**Your files:** `python_app/camera.py`, `landmarks.py`, `measures.py`, `vision.py`, `bench.py`, `study.py` and their tests.

**Read first (about 45 minutes):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [PROJECT_PLAN.md §3](../PROJECT_PLAN.md#3-how-each-behaviour-is-detected); [design.md §2 and §9](../design.md#2-the-python-app) (the `FrameFeatures` record and the sign conventions).

> ⚠️ **Your rule.** If you catch yourself writing `if ear < 0.2:`, stop. That cut-off belongs to R. Your job ends at the number.

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Set-up and speed spike | 1–2 | 1 | [ ] |
| 1 Measurements | 1–9 | 2–4 | [x] |
| 3 Speed, conditions and the study screens | 1–6 | 5–6 | [ ] |
| 5 Study | 1 | 7–9 | [ ] |
| 7 Demo | 1 | 10–12 | [ ] |

In the weeks without steps, help the App lead, review pull requests, and take your turn in the shared jobs ([team-plan.md §1](../team-plan.md#1-roles)): you prepare the demo laptop and set up the camera for the pilot sessions.

> 💡 **How to read the code blocks.** The first line names the file. `# python_app/measures.py` means "create this file with this code"; `# add to python_app/measures.py` means "add this to the end of that file" (move its `import` lines up to the top, where ruff wants them); `# add inside class Vision (python_app/vision.py)` means "add these methods inside that class". Every block in this file was run and its tests pass.

---

## Phase 0 — Set-up and speed spike

### Phase 0 · Step 1 — Set up your laptop

Do [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day). Then download the three model files (about 4 MB, 8 MB and 6 MB) into a folder Git ignores:

```bash
mkdir -p python_app/models && cd python_app/models
```

```bash
curl -L -O https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```

```bash
curl -L -O https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

```bash
curl -L -O https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt
```

```bash
cd ../..
```

In your first pull request, add these lines to `.gitignore` (model files are downloaded, never committed; `scratch/` is for throw-away experiments):

```text
python_app/models/
scratch/
```

> ☕ **In Java terms.** The model files are like a big binary dependency (a `.jar` you download, never commit). `.gitignore` is the same file you know from Java projects (where `target/` or `build/` is ignored).

- [ ] Set-up done; models downloaded

### Phase 0 · Step 2 — Is the laptop fast enough? (a spike)

> 💡 **New idea: a spike.** A short throw-away experiment that answers one question before building: "Can this laptop run face tracking at 15 frames per second?" Write quick code in `scratch/`, write down the answer, delete the code. **Use only your own face; save nothing.**

> 💡 **New idea: landmarks.** MediaPipe finds a face and returns **478 points** (eye corners, lips, irises…), each with x and y between 0 and 1 (fractions of the picture's width and height). Our measurements are distances between particular points.

```python
# scratch/spike.py — run with: python scratch/spike.py
import time

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from ultralytics import YOLO

face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path="python_app/models/face_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO, num_faces=1,
    output_facial_transformation_matrixes=True))      # gives the head rotation (Phase 1 Step 6)
yolo = YOLO("python_app/models/yolo26n.pt")

cap = cv2.VideoCapture(0)                             # 0 = the laptop's first camera
n, start = 0, time.monotonic()
while time.monotonic() - start < 10:                  # measure for 10 seconds
    ok, frame = cap.read()
    if not ok:
        break
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)      # OpenCV gives BGR; MediaPipe wants RGB
    t_ms = int((time.monotonic() - start) * 1000)     # timestamps must always increase
    face.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), t_ms)
    if n % 3 == 0:                                    # YOLO on every 3rd frame only
        yolo.predict(frame, verbose=False)
    n += 1
cap.release()
print(f"{n / 10:.1f} frames per second")
```

> ☕ **In Java terms.** A spike is the throw-away `public static void main` you write to try a library before wiring it into the Spring app. Python needs no class around it: the file runs top to bottom. `while ... :` with an indented body is Java's `while (...) { ... }`; the indentation **is** the braces.

✅ **Done when** you have written the FPS and the laptop model in the team chat and in [testing.md §4](../testing.md#4-speed-checks). Under 15? Raise it at the weekly meeting (Phase 3 fixes it).

🤝 The App lead and Model lead need this number: it sets how often rows are saved and how often YOLO runs.

- [ ] Spike done; FPS recorded

---

## Phase 1 — Measurements

> 💡 **New idea: a fixture.** Test data whose correct answer you know in advance. Real faces may not be in tests (privacy), so our fixtures are **made-up landmark points**: we place six fake eye points by hand so that the eye openness is exactly 0.30, then check the code says 0.30.

### Phase 1 · Step 1 — Folders, the fake-face helper and the hand-off record

**Branch:** `task/vision-setup` · **Builds:** MONITORING, CLASSIFY · **About:** half a day

🤝 **Do this step first, in week 2.** It contains the `FrameFeatures` record (the plug between you and the App lead) and the `OBJECT_GROUPS` table; the App lead's Step 3 imports both in week 3. **Agree the fields with the App lead before you merge.**

1. Create two empty files: `python_app/__init__.py` and `python_app/storage/__init__.py`, so code and tests can write `from python_app.measures import ear`.
2. In `pyproject.toml`, under `[tool.pytest.ini_options]`, add the line `pythonpath = ["."]`.
3. Create `python_app/landmarks.py` and its smoke test:

```python
# python_app/landmarks.py
"""MediaPipe face-mesh point numbers used by Blink, and a fake-face helper for tests."""

import numpy as np

# Eye points in the order p1..p6 of the EAR formula: p1 and p4 are the corners,
# p2/p3 the upper lid, p6/p5 the lower lid.
RIGHT_EYE = (33, 160, 158, 133, 153, 144)
LEFT_EYE = (362, 385, 387, 263, 373, 380)
MOUTH_CORNERS = (61, 291)
MOUTH_INNER = (13, 14)  # upper and lower inner lip, centre
EAR_SIDES = (234, 454)  # face edge near each ear (stands in for "the ear")
EYE_OUTER = (33, 263)  # outer eye corners, for the eye-to-eye distance
N_POINTS = 478


def blank_face() -> np.ndarray:
    """478 points all at (0, 0): tests then place only the points they need."""
    return np.zeros((N_POINTS, 2))
```

```python
# python_app/tests/test_landmarks.py
from python_app.landmarks import N_POINTS, RIGHT_EYE, blank_face


def test_monitoring_blank_face_has_one_row_per_point():
    pts = blank_face()
    assert pts.shape == (N_POINTS, 2)
    assert len(RIGHT_EYE) == 6
```

4. Start `python_app/vision.py` with the **hand-off record** and the object table only (the trackers come in Steps 3, 7 and 8). The field names match the `observations` columns in `schema.sql`, so the App lead can save a record directly:

```python
# python_app/vision.py
"""Turns one camera frame into numbers. Wraps MediaPipe and YOLO so nothing else touches them."""

from dataclasses import dataclass

# YOLO class names Blink cares about, and the group each belongs to. The App and Model leads
# use the same table to turn obj_class into phone_score, cup_score and food_score.
OBJECT_GROUPS = {
    "cell phone": "phone",
    "cup": "cup",
    "bottle": "cup",
    "banana": "food",
    "apple": "food",
    "sandwich": "food",
    "orange": "food",
    "hot dog": "food",
    "pizza": "food",
    "donut": "food",
    "cake": "food",
}


@dataclass(frozen=True)  # frozen: nobody can change a record after it is made
class FrameFeatures:
    t_ms: int
    face_visible: bool
    visibility: float  # 1 when a face was found, 0 when not
    ear_l: float | None
    ear_r: float | None
    ear_avg: float | None
    mar: float | None
    yaw_deg: float | None
    pitch_deg: float | None
    roll_deg: float | None
    hand_mouth_d: float | None
    hand_ear_d: float | None
    obj_class: str | None  # YOLO class name, e.g. "cell phone"
    obj_score: float | None
```

```python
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
```

> ☕ **In Java terms.** `@dataclass(frozen=True)` is a Java `record`: immutable, with a generated constructor, `equals` and `toString`. You can build it by position (`FrameFeatures(100, False, ...)`) or with **named arguments** (`FrameFeatures(t_ms=100, ...)`), which Java does not have and which make long constructors readable. `{...} - {"face_visible"}` and `<=` are set difference and "is a subset of" (`containsAll`). A dictionary `{"cup": "cup", ...}` is a `Map.of(...)`; `name in OBJECT_GROUPS` is `containsKey`.

> ☕ **In Java terms.** A folder with `__init__.py` is a Java **package**; `from python_app.landmarks import RIGHT_EYE` is a static import. `pyproject.toml` plays the role of `pom.xml` (tool settings), `requirements.txt` is the `<dependencies>` list, and `pythonpath = ["."]` puts the project folder on the classpath for tests. A module-level `RIGHT_EYE = (...)` is a `public static final` constant; a tuple `( , )` is an unmodifiable `List.of(...)`. A NumPy array `np.zeros((478, 2))` is a `double[478][2]`, but with maths built in.

**Task description:**

```text
Create python_app/__init__.py and python_app/storage/__init__.py, add pythonpath = ["."] to the
pytest settings in pyproject.toml, and add python_app/landmarks.py with the point numbers and
blank_face() helper given in Phase 1 Step 1 of docs/guide/vision-lead.md, plus the smoke test.
Start python_app/vision.py with OBJECT_GROUPS and the frozen FrameFeatures dataclass (fields
exactly as in the guide), and a test that every field except face_visible is a column of the
observations table in python_app/storage/schema.sql. Requirements: MONITORING, CLASSIFY.
```

✅ **Done when** `make check` passes with the new tests.

🤝 **Hand-off:** tell the App lead `FrameFeatures` and `OBJECT_GROUPS` are on `main`. If either of you wants to change a field later, tell the other first.

- [x] Step 1 merged

### Phase 1 · Step 2 — The camera

**Branch:** `task/vision-camera` · **Builds:** MONITORING · **About:** 1 day

> 💡 **New idea: a monotonic clock.** The normal clock can jump (time sync, daylight saving). A **monotonic** clock only moves forward, so time differences are always right. Every frame gets `t_ms`, milliseconds since the camera started.

> 💡 **New idea: making code testable.** Tests must never open the real camera. So `Camera` does not create `cv2.VideoCapture` itself; it is **given** something that behaves like one. The app gives the real camera; tests give a fake.

```python
# python_app/camera.py
"""Frames from a camera (or anything that behaves like one), each with a monotonic t_ms."""

import time
from collections import deque
from dataclasses import dataclass

import numpy as np


@dataclass
class Frame:
    image: np.ndarray  # the picture, height x width x 3 (BGR colours)
    t_ms: int  # milliseconds since the camera started, monotonic


class Camera:
    def __init__(self, source):
        """source: anything with .read() -> (ok, image) and .release(), e.g. cv2.VideoCapture(0)."""
        self._source = source
        self._t0 = time.monotonic_ns()
        self.lost = False

    def read(self) -> Frame | None:
        ok, image = self._source.read()
        if not ok:  # no picture: camera unplugged or busy
            self.lost = True
            return None  # None, never a black frame: missing is missing
        self.lost = False
        return Frame(image=image, t_ms=(time.monotonic_ns() - self._t0) // 1_000_000)

    def close(self) -> None:
        self._source.release()


class FpsCounter:
    """Frames per second over the last second (shown in the status bar)."""

    def __init__(self):
        self._times = deque()  # t_ms of recent frames, oldest first

    def tick(self, t_ms: int) -> float:
        self._times.append(t_ms)
        while t_ms - self._times[0] >= 1000:  # keep only the last second
            self._times.popleft()
        return float(len(self._times))
```

```python
# python_app/tests/test_camera.py
import numpy as np

from python_app.camera import Camera, FpsCounter


class FakeSource:
    """Behaves like cv2.VideoCapture: hands out the images we give it."""

    def __init__(self, frames):  # a list of images, or None for "no picture"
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


def test_monitoring_fps_counts_the_frames_of_the_last_second():
    fps = FpsCounter()
    for t in range(0, 2000, 100):  # 10 frames per second for 2 seconds
        value = fps.tick(t)
    assert value == 10
```

> ☕ **In Java terms.** `Camera(source)` is **constructor injection**, exactly what Spring does for an `@Autowired` constructor, but by hand: `main.py` passes the real `cv2.VideoCapture(0)`, the test passes `FakeSource`. Python has no `interface` keyword: any object with `read()` and `release()` fits (**duck typing**: "if it reads like a camera, it is a camera"). `FakeSource` is a hand-written stub, like `when(source.read()).thenReturn(...)` in Mockito. `@dataclass` generates the constructor, `__eq__` and `__repr__`, like a Java `record`. `time.monotonic_ns()` is `System.nanoTime()`; `time.time()` is `System.currentTimeMillis()` (which can jump). `deque` is `ArrayDeque` (`append` = `addLast`, `popleft` = `pollFirst`). `Frame | None` means "a Frame or null".
>
> If you miss interfaces, `typing.Protocol` writes one down (optional; the code works without it):
>
> ```python
> from typing import Protocol
>
> class FrameSource(Protocol):          # like: interface FrameSource { ... }
>     def read(self) -> tuple[bool, np.ndarray | None]: ...
>     def release(self) -> None: ...
> ```

**Task description:**

```text
Build python_app/camera.py for MONITORING as in Phase 1 Step 2 of docs/guide/vision-lead.md: a
Camera taking an injected source, monotonic t_ms, a lost flag, and an FpsCounter over the last
second. Test TEST-MONITORING-1 with a fake source; tests never open a real camera.
```

✅ **Done when** the tests pass, and this prints increasing `t_ms` from your camera:

```python
# scratch/try_camera.py
import cv2

from python_app.camera import Camera

cam = Camera(cv2.VideoCapture(0))
for _ in range(20):
    frame = cam.read()
    print(None if frame is None else frame.t_ms)
cam.close()
```

- [x] Step 2 merged

### Phase 1 · Step 3 — Find the face points

**Branch:** `task/vision-face` · **Builds:** DROWSINESS, DISTRACTION · **About:** 1 day

Add to `python_app/vision.py` (started in Step 1) a `Vision` class that wraps the MediaPipe Face Landmarker from the spike. For each frame it returns the 478 points **in pixels** (`x × width`, `y × height`) as a NumPy array of shape (478, 2), plus the 4×4 head-rotation matrix, **or `None` when no face is found**.

> 💡 **New idea: wrapping a library.** One small class talks to MediaPipe and gives the rest of the code simple results. If MediaPipe changes, only this class changes.

```python
# add to python_app/vision.py (move these imports to the top of the file)
import cv2
import mediapipe as mp
import numpy as np


def to_mp_image(bgr: np.ndarray) -> mp.Image:
    """OpenCV gives BGR colours; MediaPipe wants an RGB mp.Image."""
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


class Vision:
    def __init__(self, face, hands=None, objects=None):
        """The trackers are given (injected), so tests pass fakes. The app uses Vision.create()."""
        self.face = face  # MediaPipe FaceLandmarker
        self.hands = hands  # MediaPipe HandLandmarker (Step 7)
        self.objects = objects  # ObjectDetector (Step 8)

    @classmethod
    def create(cls, model_dir="python_app/models"):
        """Load the local MediaPipe face model file."""
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision

        def base(file):
            return mp_python.BaseOptions(model_asset_path=f"{model_dir}/{file}")

        face = mp_vision.FaceLandmarker.create_from_options(
            mp_vision.FaceLandmarkerOptions(
                base_options=base("face_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_faces=1,
                output_facial_transformation_matrixes=True,
            )
        )
        return cls(face)  # Steps 7 and 8 add the hand tracker and YOLO here

    def face_points(self, mp_image, t_ms: int, width: int, height: int):
        """(478 x 2 points in pixels, 4 x 4 head matrix), or None when no face is found."""
        result = self.face.detect_for_video(mp_image, t_ms)
        if not result.face_landmarks:
            return None
        pts = np.array([(p.x * width, p.y * height) for p in result.face_landmarks[0]])
        return pts, np.asarray(result.facial_transformation_matrixes[0])
```

```python
# add to python_app/tests/test_vision.py (move these imports to the top of the file)
from types import SimpleNamespace

import numpy as np

from python_app.vision import Vision


class FakeLandmarker:
    """Pretends to be a MediaPipe landmarker: returns the result we give it."""

    def __init__(self, result):
        self.result = result

    def detect_for_video(self, image, t_ms):
        return self.result


def face_result(points_px, width=640, height=480):
    """A fake MediaPipe face result from points in pixels (MediaPipe uses 0..1 fractions)."""
    marks = [SimpleNamespace(x=x / width, y=y / height) for x, y in points_px]
    return SimpleNamespace(face_landmarks=[marks], facial_transformation_matrixes=[np.eye(4)])


NO_FACE = SimpleNamespace(face_landmarks=[], facial_transformation_matrixes=[])


def test_drowsiness_face_points_come_back_in_pixels():
    vision = Vision(FakeLandmarker(face_result([(320, 120)] * 478)))
    pts, matrix = vision.face_points(None, t_ms=0, width=640, height=480)
    assert pts.shape == (478, 2)
    assert tuple(pts[0]) == (320, 120)
    assert matrix.shape == (4, 4)


def test_drowsiness_no_face_gives_none():
    assert Vision(FakeLandmarker(NO_FACE)).face_points(None, 0, 640, 480) is None
```

> ☕ **In Java terms.** `Vision` is the **Adapter pattern**, like a Spring `@Service` that hides a third-party SDK client so the rest of the app never imports the SDK. `@classmethod create(cls)` is a static factory method (`Vision.create()`), much like a `@Bean` method that builds the real object; tests call the constructor with fakes instead. `SimpleNamespace(x=0.5, y=0.25)` is a throw-away object with two fields, handy for test doubles. `[... for p in marks]` is a **list comprehension**: `marks.stream().map(p -> ...).toList()`. The `self` parameter is Java's `this`, written out.

**Task description:**

```text
Add to python_app/vision.py for DROWSINESS and DISTRACTION as in Phase 1 Step 3 of
docs/guide/vision-lead.md: to_mp_image(), a Vision class taking injected trackers, Vision.create()
loading the MediaPipe Face Landmarker in VIDEO mode, and face_points() returning the points in
pixels (478 x 2) and the 4x4 transformation matrix, or None when no face is found. Unit tests use a
fake landmarker and never load the model or a camera.
```

✅ **Done when** tests pass and this prints "face" when you look at the camera and "None" when you cover it:

```python
# scratch/try_face.py
import cv2

from python_app.camera import Camera
from python_app.vision import Vision, to_mp_image

cam, vision = Camera(cv2.VideoCapture(0)), Vision.create()
for _ in range(50):
    frame = cam.read()
    h, w = frame.image.shape[:2]
    found = vision.face_points(to_mp_image(frame.image), frame.t_ms, w, h)
    print("None" if found is None else "face")
cam.close()
```

- [x] Step 3 merged

### Phase 1 · Step 4 — How open are the eyes (EAR)

**Branch:** `task/vision-eye-openness` · **Builds:** DROWSINESS · **About:** 1 day

> 💡 **New idea: the Eye Aspect Ratio.** The eye's height divided by its width: about 0.3 open, near 0 closed. Being a ratio, it doesn't change when you move closer. With six points around the eye (Soukupová & Čech, 2016):
>
> EAR = ( |p2 − p6| + |p3 − p5| ) / ( 2 × |p1 − p4| ), where |a − b| is the distance between two points.

```python
# python_app/measures.py
"""Pure maths on face and hand points. No cut-offs here: those come from R."""

import math

import numpy as np

from python_app.landmarks import MOUTH_CORNERS, MOUTH_INNER


def dist(a: np.ndarray, b: np.ndarray) -> float:
    """Straight-line distance between two points."""
    return float(np.linalg.norm(a - b))


def ear(points: np.ndarray, eye: tuple[int, ...]) -> float | None:
    """Eye Aspect Ratio for one eye. `eye` holds the six point numbers p1..p6."""
    p1, p2, p3, p4, p5, p6 = (points[i] for i in eye)
    width = dist(p1, p4)
    if width == 0:  # a broken face: no answer rather than a wrong one
        return None
    return (dist(p2, p6) + dist(p3, p5)) / (2 * width)


def ear_avg(left: float | None, right: float | None) -> float | None:
    """Mean of both eyes; the one that exists if only one is valid; None if neither."""
    valid = [e for e in (left, right) if e is not None]
    return sum(valid) / len(valid) if valid else None
```

```python
# python_app/tests/test_measures.py
from pytest import approx

from python_app.landmarks import RIGHT_EYE, blank_face
from python_app.measures import ear, ear_avg


def eye_face(height: float):
    """A face whose right eye is 10 wide and `height` tall."""
    pts = blank_face()
    p1, p2, p3, p4, p5, p6 = RIGHT_EYE
    pts[p1], pts[p4] = (0, 0), (10, 0)
    pts[p2], pts[p6] = (3, height / 2), (3, -height / 2)
    pts[p3], pts[p5] = (7, height / 2), (7, -height / 2)
    return pts


def test_drowsiness_ear_of_a_hand_made_open_eye_is_0_3():
    assert ear(eye_face(3), RIGHT_EYE) == approx(0.3)


def test_drowsiness_ear_of_a_closed_eye_is_0():
    assert ear(eye_face(0), RIGHT_EYE) == approx(0)


def test_drowsiness_ear_of_a_broken_eye_is_none():
    assert ear(blank_face(), RIGHT_EYE) is None  # every point at (0, 0): width 0


def test_drowsiness_ear_avg_uses_whatever_eyes_exist():
    assert ear_avg(0.2, 0.4) == approx(0.3)
    assert ear_avg(None, 0.4) == approx(0.4)
    assert ear_avg(None, None) is None
```

> ☕ **In Java terms.** `float | None` is a nullable `Double` (not a primitive `double`); Python's only `float` is Java's 64-bit `double`. `approx(0.3)` is JUnit's `assertEquals(0.3, value, 1e-6)`: never compare decimals with plain `==`. `p1, p2, p3, p4, p5, p6 = (...)` is **unpacking**: six variables filled in one line. `np.linalg.norm(a - b)` is `Math.hypot(ax - bx, ay - by)`. `x if cond else y` is Java's `cond ? x : y`.

**Task description:**

```text
Add ear() and ear_avg() to python_app/measures.py for DROWSINESS (TEST-DROWSINESS-1): the EAR
formula in Phase 1 Step 4 of docs/guide/vision-lead.md, None for a zero-width eye, and ear_avg
from both eyes. Hand-made landmark tests: an open eye (0.3), a closed eye (0), a broken eye (None),
and ear_avg with two, one and no valid eyes. No thresholds.
```

✅ **Done when** tests pass; live, `ear_avg` drops sharply when you close your eyes.

- [x] Step 4 merged

### Phase 1 · Step 5 — Mouth opening (MAR)

**Branch:** `task/vision-mouth` · **Builds:** EATING, DROWSINESS · **About:** half a day

MAR = |upper inner lip − lower inner lip| ÷ |left corner − right corner|.

```python
# add to python_app/measures.py
def mar(points: np.ndarray) -> float | None:
    """Mouth opening: the inner-lip gap divided by the mouth width."""
    width = dist(points[MOUTH_CORNERS[0]], points[MOUTH_CORNERS[1]])
    if width == 0:
        return None
    return dist(points[MOUTH_INNER[0]], points[MOUTH_INNER[1]]) / width
```

```python
# add to python_app/tests/test_measures.py
from python_app.landmarks import MOUTH_CORNERS, MOUTH_INNER
from python_app.measures import mar


def test_eating_mar_of_a_mouth_40_wide_and_20_open_is_0_5():
    pts = blank_face()
    pts[MOUTH_CORNERS[0]], pts[MOUTH_CORNERS[1]] = (0, 0), (40, 0)
    pts[MOUTH_INNER[0]], pts[MOUTH_INNER[1]] = (20, -10), (20, 10)
    assert mar(pts) == approx(0.5)


def test_eating_mar_without_a_mouth_is_none():
    assert mar(blank_face()) is None
```

**Task description:**

```text
Add mar(points) to python_app/measures.py for EATING and DROWSINESS, using MOUTH_INNER and
MOUTH_CORNERS from landmarks.py; None when the width is zero. Hand-computed tests.
```

- [x] Step 5 merged

### Phase 1 · Step 6 — Which way is the head turned

**Branch:** `task/vision-head-angles` · **Builds:** DISTRACTION · **About:** 1 day

> 💡 **New idea: yaw, pitch, roll.** Turning left–right ("no") is **yaw**, up–down ("yes") is **pitch**, tilting to a shoulder is **roll**. MediaPipe's 4×4 matrix describes how the face is rotated; its top-left 3×3 block is the rotation, and some trigonometry turns it into the three angles.

```python
# add to python_app/measures.py
def head_angles(transform: np.ndarray) -> tuple[float, float, float]:
    """(yaw, pitch, roll) in degrees from MediaPipe's 4x4 facial transformation matrix."""
    r = transform[:3, :3]
    # MediaPipe: x right, y up, z toward the camera; looking up is a negative turn about x,
    # and design.md section 9 wants it positive.
    pitch = -math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.atan2(-r[2, 0], math.hypot(r[2, 1], r[2, 2])))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll
```

**The test** builds a rotation matrix for a known turn and checks that `head_angles` gives it back:

```python
# add to python_app/tests/test_measures.py
import math

import numpy as np
import pytest

from python_app.measures import head_angles


def rotation(yaw=0.0, pitch=0.0, roll=0.0) -> np.ndarray:
    """A 4x4 matrix for a known head turn in degrees (roll, then yaw, then pitch axes)."""
    y, p, r = (math.radians(a) for a in (yaw, -pitch, roll))
    rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    m = np.eye(4)
    m[:3, :3] = rz @ ry @ rx  # @ multiplies matrices
    return m


@pytest.mark.parametrize("yaw, pitch, roll", [(30, 0, 0), (0, 20, 0), (0, 0, 10), (30, -15, 5)])
def test_distraction_head_angles_recover_a_known_turn(yaw, pitch, roll):
    assert head_angles(rotation(yaw, pitch, roll)) == approx((yaw, pitch, roll), abs=1e-6)


def test_distraction_looking_up_gives_positive_pitch():
    diagonal = math.sqrt(0.5)
    transform = np.eye(4)
    transform[1:3, 1:3] = [[diagonal, diagonal], [-diagonal, diagonal]]
    assert (transform[:3, :3] @ np.array([0, 0, 1]))[1] > 0
    assert head_angles(transform)[1] > 0


def test_distraction_turning_to_the_drivers_left_gives_positive_yaw():
    diagonal = math.sqrt(0.5)
    transform = np.eye(4)
    transform[:3, :3] = [[diagonal, 0, diagonal], [0, 1, 0], [-diagonal, 0, diagonal]]
    assert (transform[:3, :3] @ np.array([0, 0, 1]))[0] > 0
    assert head_angles(transform)[0] > 0
```

> **Signs** ([design.md §9](../design.md#9-units-and-conventions)): yaw positive when the driver turns to **their** left; pitch positive looking **up**. MediaPipe's own pitch is the other way round, so `head_angles()` flips it, and two tests lock both signs in. Print the angles live, turn your head, flip a sign if needed, and add a test that locks it in.

> ☕ **In Java terms.** `@pytest.mark.parametrize` is JUnit 5's `@ParameterizedTest` with `@CsvSource`: one test, run once per row. A NumPy array is a `double[][]`, but `a @ b` multiplies whole matrices and `m[:3, :3]` takes the top-left 3×3 block (rows 0–2, columns 0–2); in Java that needs loops or a library such as EJML or Apache Commons Math.

**Task description:**

```text
Add head_angles(transform) to python_app/measures.py for DISTRACTION (TEST-DISTRACTION-1), with
the sign conventions in docs/design.md section 9. Tests build rotation matrices for known yaw,
pitch and roll (each alone and one combination) and check the angles within 1e-6 degrees.
```

✅ **Done when** tests pass and, live, turning to your left gives a positive yaw:

```python
# scratch/try_angles.py
import cv2

from python_app.camera import Camera
from python_app.measures import head_angles
from python_app.vision import Vision, to_mp_image

cam, vision = Camera(cv2.VideoCapture(0)), Vision.create()
for _ in range(100):
    frame = cam.read()
    h, w = frame.image.shape[:2]
    found = vision.face_points(to_mp_image(frame.image), frame.t_ms, w, h)
    if found:
        yaw, pitch, roll = head_angles(found[1])
        print(f"yaw {yaw:6.1f}   pitch {pitch:6.1f}   roll {roll:6.1f}")
cam.close()
```

- [x] Step 6 merged

### Phase 1 · Step 7 — Hands near the mouth or the ear

**Branch:** `task/vision-hands` · **Builds:** PHONE, EATING, DRINKING · **About:** 1–2 days

Add the MediaPipe Hand Landmarker (21 points per hand, up to 2 hands). Then two distances:
- `hand_mouth_d`: the smallest distance from any hand point to the centre of the mouth;
- `hand_ear_d`: the smallest distance from any hand point to either `EAR_SIDES` point.

> 💡 **New idea: normalising a distance.** 100 pixels is close if you sit far away and far if you sit close. So every distance is divided by the distance between the outer eye corners. "1.0" then means "one eye-distance away", whoever and wherever you are.

In `Vision.create()`, make the hand tracker next to the face tracker and pass it in:

```python
        hands = mp_vision.HandLandmarker.create_from_options(
            mp_vision.HandLandmarkerOptions(
                base_options=base("hand_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=2,
            )
        )
        return cls(face, hands)
```

Then:

```python
# add inside class Vision (python_app/vision.py)
    def hand_points(self, mp_image, t_ms: int, width: int, height: int) -> list[np.ndarray]:
        """One 21 x 2 array of points in pixels per hand found; an empty list when none."""
        if self.hands is None:
            return []
        result = self.hands.detect_for_video(mp_image, t_ms)
        return [
            np.array([(p.x * width, p.y * height) for p in hand]) for hand in result.hand_landmarks
        ]
```

```python
# add EAR_SIDES and EYE_OUTER to the landmarks import at the top, then add this function
def hand_distances(face, hands) -> tuple[float | None, float | None]:
    """(hand_mouth_d, hand_ear_d) in eye-distances; (None, None) without a face or a hand."""
    if face is None or not hands:
        return None, None
    eye_dist = dist(face[EYE_OUTER[0]], face[EYE_OUTER[1]])
    if eye_dist == 0:
        return None, None
    mouth = (face[MOUTH_INNER[0]] + face[MOUTH_INNER[1]]) / 2
    mouth_d = min(dist(p, mouth) for hand in hands for p in hand)
    ear_d = min(dist(p, face[side]) for hand in hands for p in hand for side in EAR_SIDES)
    return mouth_d / eye_dist, ear_d / eye_dist
```

```python
# add to python_app/tests/test_measures.py (move these imports to the top of the file)
from python_app.landmarks import EAR_SIDES, EYE_OUTER
from python_app.measures import hand_distances


def test_phone_hand_distances_are_in_eye_distances():
    face = blank_face()
    face[EYE_OUTER[0]], face[EYE_OUTER[1]] = (0, 0), (10, 0)  # eyes 10 apart
    face[MOUTH_INNER[0]], face[MOUTH_INNER[1]] = (5, 8), (5, 12)  # mouth centre (5, 10)
    face[EAR_SIDES[0]], face[EAR_SIDES[1]] = (-2, 0), (12, 0)
    hand = np.full((21, 2), (5.0, 14.0))  # every hand point at (5, 14)
    mouth_d, ear_d = hand_distances(face, [hand])
    assert mouth_d == approx(0.4)  # 4 pixels / 10
    assert ear_d == approx(math.hypot(7, 14) / 10)


def test_phone_no_hand_or_no_face_gives_none():
    assert hand_distances(blank_face(), []) == (None, None)
    assert hand_distances(None, [np.zeros((21, 2))]) == (None, None)


def test_eating_hand_mouth_d_uses_the_closest_hand_point_not_only_fingertips():
    face = blank_face()
    face[EYE_OUTER[0]], face[EYE_OUTER[1]] = (0, 0), (10, 0)
    face[MOUTH_INNER[0]], face[MOUTH_INNER[1]] = (5, 8), (5, 12)
    hand = np.full((21, 2), (5.0, 40.0))  # 30 pixels from the mouth centre
    hand[0] = (5, 11)  # wrist is 1 pixel from the mouth centre
    mouth_d, _ = hand_distances(face, [hand])
    assert mouth_d == approx(0.1)
```

> ☕ **In Java terms.** `min(dist(p, mouth) for hand in hands for p in hand)` is a stream with two nested loops:
>
> ```java
> double mouthD = hands.stream()
>     .flatMap(Arrays::stream)
>     .mapToDouble(p -> dist(p, mouth)).min().orElseThrow();
> ```
>
> Returning `(mouth_d, ear_d)` returns a tuple; in Java you would return a small `record HandDistances(Double mouth, Double ear)`.

**Task description:**

```text
Add the MediaPipe Hand Landmarker to python_app/vision.py (hand_points) and hand_distances() to
measures.py for PHONE, EATING and DRINKING (TEST-PHONE-1), divided by the outer-eye-corner
distance; None when the face or hands are missing. Hand-computed tests with fake points.
```

✅ **Done when** tests pass; live, `hand_mouth_d` falls below about 1 when you touch your lips.

- [x] Step 7 merged

### Phase 1 · Step 8 — Objects with YOLO

**Branch:** `task/vision-objects` · **Builds:** PHONE, EATING, DRINKING · **About:** 1 day

> 💡 **New idea: YOLO.** A neural network that finds objects in a picture, with a class name ("cell phone", "cup") and a score from 0 to 1. `yolo26n` is the smallest, fastest version; it knows 80 everyday object classes.

YOLO is slow, so run it only on every Nth frame (`timing.yolo_every_n_frames` from the params file) and **reuse the last result** in between. Choose our classes **by name** (read `result.names`; never type class numbers). Keep the best phone, cup and food box separately. Use the Mac GPU when available. The example below covers only the overall winner. See [D-031](../decisions.md) and [the full record](../design.md#2-the-python-app) for the group scores and distances.

The classes Blink cares about are the `OBJECT_GROUPS` table you wrote in Step 1.

```python
# add to python_app/vision.py
class ObjectDetector:
    """YOLO on every Nth frame; the last answer is reused in between (YOLO is slow)."""

    def __init__(self, model, every_n: int):
        self.model, self.every_n = model, every_n  # every_n comes from params timing
        self.count = 0
        self.last = None  # (class name, score) or None

    def detect(self, bgr_image) -> tuple[str, float] | None:
        if self.count % self.every_n == 0:
            self.last = self.best(self.model.predict(bgr_image, verbose=False)[0])
        self.count += 1
        return self.last

    @staticmethod
    def best(result) -> tuple[str, float] | None:
        """The highest-scoring box whose class is one of ours, by name."""
        best = None
        boxes = result.boxes
        for cls_id, score in zip(boxes.cls.tolist(), boxes.conf.tolist(), strict=True):
            name = result.names[int(cls_id)]
            if name in OBJECT_GROUPS and (best is None or score > best[1]):
                best = (name, float(score))
        return best
```

Replace `Vision.create()` with the complete method below. `main.py` passes `timing.yolo_every_n_frames` from the params file as `yolo_every_n`.

```python
    @classmethod
    def create(cls, model_dir="python_app/models", yolo_every_n=1):
        """Load the local MediaPipe and YOLO model files."""
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision
        from ultralytics import YOLO

        def base(file):
            return mp_python.BaseOptions(model_asset_path=f"{model_dir}/{file}")

        face = mp_vision.FaceLandmarker.create_from_options(
            mp_vision.FaceLandmarkerOptions(
                base_options=base("face_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_faces=1,
                output_facial_transformation_matrixes=True,
            )
        )
        hands = mp_vision.HandLandmarker.create_from_options(
            mp_vision.HandLandmarkerOptions(
                base_options=base("hand_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=2,
            )
        )
        objects = ObjectDetector(YOLO(f"{model_dir}/yolo26n.pt"), yolo_every_n)
        return cls(face, hands, objects)
```

```python
# add to python_app/tests/test_vision.py (move this import to the top of the file)
from python_app.vision import ObjectDetector


class FakeYolo:
    """Behaves like an Ultralytics model: same boxes every time; counts the calls."""

    names = {0: "person", 39: "bottle", 67: "cell phone"}

    def __init__(self, classes, scores):
        self.calls = 0
        boxes = SimpleNamespace(cls=np.array(classes), conf=np.array(scores))
        self.result = SimpleNamespace(boxes=boxes, names=self.names)

    def predict(self, image, verbose=False):
        self.calls += 1
        return [self.result]


def test_phone_best_object_is_chosen_by_name_and_people_are_ignored():
    yolo = FakeYolo(classes=[0, 39, 67], scores=[0.99, 0.5, 0.8])
    assert ObjectDetector(yolo, every_n=1).detect(None) == ("cell phone", 0.8)


def test_phone_yolo_runs_on_every_nth_frame_and_reuses_the_answer():
    yolo = FakeYolo(classes=[39], scores=[0.6])
    detector = ObjectDetector(yolo, every_n=3)
    answers = [detector.detect(None) for _ in range(6)]
    assert yolo.calls == 2  # frames 0 and 3
    assert answers == [("bottle", 0.6)] * 6


def test_phone_nothing_of_ours_gives_none():
    assert ObjectDetector(FakeYolo([0], [0.9]), every_n=1).detect(None) is None
```

> ⚠️ **No score cut-off in Python.** Use `timing.yolo_conf` from params and save the raw score; R's model learns which scores matter.

> ☕ **In Java terms.** `self.last` is a one-slot cache, the same idea as a field you fill in a `@Scheduled` job and read in between. `@staticmethod` is a Java `static` method. `zip(a, b)` walks two lists side by side (like a loop over `i` reading `a.get(i)` and `b.get(i)`); `strict=True` fails if their lengths differ.

**Task description:**

```text
Add ObjectDetector (using OBJECT_GROUPS from Step 1) to python_app/vision.py for PHONE, EATING and DRINKING as in
Phase 1 Step 8 of docs/guide/vision-lead.md: YOLO26n on every Nth frame (N from params
timing.yolo_every_n_frames), the last result reused between, classes selected by name, the best
object's class name and raw score or None. No score threshold. Tests use a fake model.
```

✅ **Done when** tests pass; live, holding a phone gives `cell phone` within a second, and the video does not slow down noticeably.

- [x] Step 8 merged

### Phase 1 · Step 9 — Fill the `FrameFeatures` hand-off

**Branch:** `task/vision-frame-features` · **Builds:** MONITORING, CLASSIFY · **About:** 1 day

The `FrameFeatures` record has been on `main` since Step 1. Now `Vision.process()` fills it from one camera frame, using everything from Steps 3–8.

```python
# add to python_app/vision.py (move these imports to the top of the file)
from python_app.landmarks import LEFT_EYE, RIGHT_EYE
from python_app.measures import ear, ear_avg, hand_distances, head_angles, mar
```

```python
# add inside class Vision (python_app/vision.py)
    def process(self, frame) -> FrameFeatures:
        """Every measurement for one camera frame. Missing parts are None, never 0."""
        h, w = frame.image.shape[:2]
        image = to_mp_image(frame.image)
        face = self.face_points(image, frame.t_ms, w, h)
        hands = self.hand_points(image, frame.t_ms, w, h)
        obj = self.objects.detect(frame.image) if self.objects else None
        obj_class, obj_score = obj if obj else (None, None)
        if face is None:
            return FrameFeatures(
                t_ms=frame.t_ms,
                face_visible=False,
                visibility=0.0,
                ear_l=None,
                ear_r=None,
                ear_avg=None,
                mar=None,
                yaw_deg=None,
                pitch_deg=None,
                roll_deg=None,
                hand_mouth_d=None,
                hand_ear_d=None,
                obj_class=obj_class,
                obj_score=obj_score,
            )
        pts, matrix = face
        left, right = ear(pts, LEFT_EYE), ear(pts, RIGHT_EYE)
        yaw, pitch, roll = head_angles(matrix)
        mouth_d, ear_d = hand_distances(pts, hands)
        return FrameFeatures(
            t_ms=frame.t_ms,
            face_visible=True,
            visibility=1.0,
            ear_l=left,
            ear_r=right,
            ear_avg=ear_avg(left, right),
            mar=mar(pts),
            yaw_deg=yaw,
            pitch_deg=pitch,
            roll_deg=roll,
            hand_mouth_d=mouth_d,
            hand_ear_d=ear_d,
            obj_class=obj_class,
            obj_score=obj_score,
        )
```

```python
# add to python_app/tests/test_vision.py (move these imports to the top of the file)
from pytest import approx

from python_app.camera import Frame
from python_app.landmarks import RIGHT_EYE, blank_face

IMAGE = np.zeros((480, 640, 3), dtype=np.uint8)


def test_monitoring_no_face_gives_unknown_measurements_not_zeros():
    vision = Vision(FakeLandmarker(NO_FACE))
    f = vision.process(Frame(IMAGE, t_ms=100))
    assert f.face_visible is False and f.visibility == 0
    assert f.ear_avg is None and f.yaw_deg is None and f.hand_mouth_d is None


def test_monitoring_a_face_gives_its_eye_openness():
    pts = blank_face()
    p1, p2, p3, p4, p5, p6 = RIGHT_EYE
    pts[p1], pts[p4] = (300, 200), (310, 200)  # right eye 10 wide, 3 tall
    pts[p2], pts[p6], pts[p3], pts[p5] = (303, 198.5), (303, 201.5), (307, 198.5), (307, 201.5)
    f = Vision(FakeLandmarker(face_result(pts))).process(Frame(IMAGE, t_ms=100))
    assert f.face_visible and f.ear_r == approx(0.3)
    assert f.ear_l is None  # the fake left eye has width 0


def test_monitoring_process_keeps_the_bottle_with_or_without_a_face():
    objects = ObjectDetector(FakeYolo([39], [0.6]), every_n=1)
    for result, face_visible in ((face_result(blank_face()), True), (NO_FACE, False)):
        tracker = Vision(FakeLandmarker(result), objects=objects)
        f = tracker.process(Frame(IMAGE, t_ms=100))
        assert f.face_visible is face_visible
        assert f.obj_class == "bottle"
        assert f.obj_score == approx(0.6)
```

When there is no face: `face_visible = False`, `visibility = 0`, and every face measurement is `None` (the object can still be seen).

> ☕ **In Java terms.** `FrameFeatures(t_ms=frame.t_ms, ...)` uses **named arguments**, which Java does not have; they make a 14-field constructor readable. `obj_class, obj_score = obj if obj else (None, None)` unpacks a pair or falls back to two nulls in one line.

**Task description:**

```text
Add Vision.process(frame) to python_app/vision.py for MONITORING and CLASSIFY, filling the
FrameFeatures record from Step 1 as in Phase 1 Step 9 of docs/guide/vision-lead.md. No face:
face_visible False, visibility 0, every face field None. Tests with fake trackers.
```

✅ **Done when** tests pass and this prints one `FrameFeatures` per frame from your camera:

```python
# scratch/try_features.py
import cv2

from python_app.camera import Camera
from python_app.vision import Vision

cam, vision = Camera(cv2.VideoCapture(0)), Vision.create(yolo_every_n=3)
for _ in range(30):
    frame = cam.read()
    print(vision.process(frame))
cam.close()
```

🤝 **Hand-off:** tell the App lead; they connect it to the detector (App lead P1 Step 8).

- [x] Step 9 merged

---

## Phase 3 — Speed, conditions and the study screens

### Phase 3 · Step 1 — The speed benchmark (`make perf`)

**Branch:** `task/vision-benchmark` · **Builds:** SPEED-FPS, SPEED-ALERT · **About:** 1 day

> 💡 **New ideas: benchmark and percentile.** A benchmark is a repeatable speed measurement: "17 frames per second; 95% of frames within 62 ms". The **95th percentile** (95% of frames were faster) says "how slow at its worst, usually", better than the average. Rule: measure before optimising.

```python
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
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")

    import cv2

    from python_app.camera import Camera
    from python_app.detector import Pipeline, load_params
    from python_app.main import PARAMS_FILE
    from python_app.vision import Vision

    params, status = load_params(PARAMS_FILE)
    if params is None:
        raise SystemExit(status)

    timing = params["timing"]
    vision = Vision.create(yolo_every_n=timing["yolo_every_n_frames"])
    pipeline = Pipeline(params, session_id="BENCH", started_utc=datetime.now(UTC))
    camera = Camera(cv2.VideoCapture(0))
    try:
        times = run(camera, lambda frame: pipeline.step(vision.process(frame)), args.seconds)
    finally:
        camera.close()
    if not times:
        raise SystemExit("No camera frames captured.")

    summary = summarise(times, args.seconds)
    bound = alert_bound_ms(timing, summary["p95_ms"])
    print(
        f"fps={summary['fps']:.1f} p50_ms={summary['p50_ms']:.1f} "
        f"p95_ms={summary['p95_ms']:.1f} alert_bound_ms={bound:.1f}"
    )
    Path("data").mkdir(exist_ok=True)
    with open("data/bench.csv", "w", newline="") as f:  # git-ignored folder
        csv.writer(f).writerows([[round(t, 2)] for t in times])


if __name__ == "__main__":
    main()
```

```python
# python_app/tests/test_bench.py
import numpy as np
from pytest import approx, mark

from python_app.bench import alert_bound_ms, run, summarise
from python_app.camera import Frame


def test_speed_summary_of_known_frame_times():
    s = summarise([float(t) for t in range(1, 101)], seconds=10)  # 100 frames in 10 s
    assert s["fps"] == 10
    assert s["p50_ms"] == approx(50.5)
    assert s["p95_ms"] == approx(95.05)


@mark.parametrize("miss_first_frame", [False, True])
def test_speed_loop_on_a_fake_camera_and_clock_gives_known_numbers(miss_first_frame):
    frame = Frame(image=np.zeros((1, 1, 3), dtype=np.uint8), t_ms=0)

    class FakeCamera:
        def __init__(self):
            self.miss_next_frame = miss_first_frame

        def read(self):
            if self.miss_next_frame:
                self.miss_next_frame = False
                return None
            return frame

    class FakeClock:
        def __init__(self):
            self.now_ms = 0

        def __call__(self):
            now = self.now_ms
            self.now_ms += 1
            return now / 1000

    clock = FakeClock()
    delays_ms = iter([5, 10, 15])

    def step(read_frame):
        assert read_frame is frame
        clock.now_ms += next(delays_ms)

    times = run(FakeCamera(), step, seconds=0.04, clock=clock)

    assert times == approx([6, 11, 16])  # Includes the clock's 1 ms increment.
    summary = summarise(times, seconds=0.04)
    assert summary["fps"] == 75
    assert summary["p50_ms"] == approx(11)
    assert summary["p95_ms"] == approx(15.5)


def test_speed_alert_bound_adds_step_frame_gap_p95_and_refresh():
    timing = {"step_ms": 500, "observation_hz": 10}
    bound = alert_bound_ms(timing, p95_ms=30, refresh_ms=1000 / 60)
    assert bound == approx(646.67, abs=0.01)
```

In the `Makefile`, replace the two lines of the `perf` target with:

```text
perf:
	$(PY) -m python_app.bench --seconds 30
```

Start the recipe line with a **tab**.

**SPEED-ALERT, how it is measured** — count from the moment the event rule is met (probability at or above `enter_prob` for `min_event_ms`) to the first (INFO) banner. The configured `warning_after_ms` governs the later escalation to WARNING. The benchmark estimates the bound by adding the model step (`timing.step_ms`), the gap between saved frames (`1000 / timing.observation_hz`), the measured p95 frame time and one 60 Hz screen refresh.

> ☕ **In Java terms.** `time.perf_counter()` is `System.nanoTime()` (in seconds). `argparse` is Python's `String[] args` parser (like picocli). `if __name__ == "__main__": main()` means "run `main()` only when this file is started directly, not when a test imports it", the Python version of `public static void main`. JMH is the serious Java benchmark tool; ours is simpler on purpose. The imports inside `main()` keep the test from loading MediaPipe and YOLO.

**Task description:**

```text
Build python_app/bench.py for SPEED-FPS and SPEED-ALERT (TEST-SPEED-1, -2) as in Phase 3 Step 1
of docs/guide/vision-lead.md. Time Vision.process() and Pipeline.step() together on the camera
for the duration given on the command line. Print FPS, p50 and p95 frame times, and the alert
bound. Save frame times to data/bench.csv. Make the Makefile perf target run it. Test the
summary, the loop with a fake camera and clock, and the alert bound against known values.
```

✅ **Done when** `make perf PY=.venv/bin/python` prints the numbers on the demo laptop and you record them in [testing.md §4](../testing.md#4-speed-checks).

- [x] Step 1 merged (speed numbers still to record on the demo Mac in `testing.md` §4)

### Phase 3 · Step 2 — Make it fast enough

Only if below 15 FPS. Change **one** thing, measure again, keep it if it helped:

1. **A smaller camera picture** (640×480 is enough for landmarks). Where the camera is opened:

   ```python
   cap = cv2.VideoCapture(0)
   cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
   cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
   camera = Camera(cap)
   ```

2. **YOLO on fewer frames:** ask the Model lead to raise `yolo_every_n_frames` in `settings.yml` and re-export the params (Python holds no such number).
3. **Hands on fewer frames:** the same idea as `ObjectDetector` (run on every Nth frame, reuse the last answer), with a new `timing` entry agreed with the Model lead.
4. **Find the slowest function** (the profiler lists where the time goes):

   ```bash
   python -m cProfile -s cumtime -m python_app.bench --seconds 15 | head -30
   ```

Put the before and after numbers in each pull request.

> ☕ **In Java terms.** `cProfile` is Python's built-in profiler, like VisualVM or Java Flight Recorder: it shows which functions use the most time.

- [ ] SPEED-FPS met (or the miss recorded as a team decision)

### Phase 3 · Step 3 — Conditions check on yourself

**Builds:** CONDITIONS · **About:** 1 day

The brief asks for different lighting, camera positions and movements. With **your own face only** (team members, never volunteers; [D-021](../decisions.md)), record short `demo` sessions in: bright light, dim light, camera centred, camera to the side, with and without glasses, and **with movement** (leaning forward and back, moving the head along with music). Start each with its conditions written on the session (the App lead's `main.py` takes them as options):

```bash
python -m python_app.main --session-type demo --lighting dim --camera side
```

In each, follow the same script: look forward 20 s, close the eyes 3 s, turn left, turn right, look down, hold a phone, drink. Then ask the Analysis lead to summarise them in R (CONDITIONS is theirs); this is the starting point:

```r
d <- load_blink("data/blink.sqlite")
demo <- d$sessions[d$sessions$session_type == "demo", c("session_id", "lighting", "camera_angle")]
obs <- merge(d$observations, demo)                     # only the demo sessions' rows
groups <- split(obs, list(obs$lighting, obs$camera_angle), drop = TRUE)
do.call(rbind, lapply(names(groups), function(k) data.frame(
  condition = k,
  face_found = mean(groups[[k]]$visibility > 0),       # share of frames with a face
  median_ear = median(groups[[k]]$ear_avg, na.rm = TRUE))))
```

Write a short "what fails" note for the paper (for example "side camera: face found in 71% of frames").

- [ ] Conditions note written

### The study screens (Steps 4–6)

By week 6 your measurements are done, so you build the three screens the study needs. They live in `python_app/study.py` and plug into the App lead's window and worker: agree the hook points with them first, and ask them to review.

### Phase 3 · Step 4 — The personal set-up screen

**Branch:** `task/vision-setup-screen` · **Builds:** CALIBRATION · **Needs:** the Model lead's `calibrate.R` and the App lead's window and worker · **About:** 2 days

Key **C**: the window guides the person (look forward, blink normally, close your eyes; the durations are in `timing.setup_ms` of the params file), while `pipeline.setup_step` tags the saved observations. Then the app runs R and waits, on the worker thread ([design.md §6](../design.md#6-the-personal-set-up-call)).

```python
# python_app/study.py
"""Personal set-up, acted-trial prompts and sleepiness ratings."""

import csv
import json
import subprocess

from python_app.detector import Prompt

SETUP_PROMPTS = {
    "forward": "Look straight ahead at the road",
    "blink": "Blink normally",
    "closed": "Close your eyes",
}
PERSONAL_KEYS = [
    "ear_threshold",
    "ear_open_mu",
    "ear_open_sd",
    "yaw_mu",
    "yaw_sd",
    "pitch_mu",
    "pitch_sd",
]
CALIBRATION_TIMEOUT_S = 30  # safety limit for the R process


def setup_step_at(params: dict, elapsed_ms: int) -> tuple[str, str, int] | None:
    """(Step, instruction, ms left) since set-up began, or None when it is over."""
    for step, instruction in SETUP_PROMPTS.items():
        duration_ms = params["timing"]["setup_ms"][step]
        if elapsed_ms < duration_ms:
            return step, instruction, duration_ms - elapsed_ms
        elapsed_ms -= duration_ms
    return None


def timed_prompt(context: str, text: str, left_ms: int, duration_ms: int) -> Prompt:
    """Show whole seconds rounded up and the share of the step that has elapsed."""
    seconds_left = -(-left_ms // 1000)
    return Prompt(context, text, f"{seconds_left} s", (duration_ms - left_ms) / duration_ms)


def run_calibration(db_path, session_id: str, run=subprocess.run) -> tuple[str, int | None]:
    """Ask R to fit this person's set-up. Return the outcome and accepted calibration ID."""
    command = [
        "Rscript",
        "r/blinkstats/inst/scripts/calibrate.R",
        "--db",
        str(db_path),
        "--session",
        session_id,
    ]
    try:
        done = run(  # noqa: S603 (fixed command, separate arguments)
            command, capture_output=True, text=True, timeout=CALIBRATION_TIMEOUT_S
        )
    except subprocess.TimeoutExpired:
        return "error: R took too long; using population values", None
    except FileNotFoundError:
        return "error: Rscript not found; using population values", None
    except OSError as error:
        return f"error: {error}; using population values", None
    if done.returncode == 0:
        lines = done.stdout.strip().splitlines()
        try:
            calibration_id = json.loads(lines[-1])["calibration_id"]
        except (IndexError, KeyError, TypeError, ValueError):
            calibration_id = None
        if type(calibration_id) is int and calibration_id > 0:
            return "accepted", calibration_id
        return "error: R did not return a calibration ID; using population values", None
    if done.returncode == 2:
        return "insufficient: using population values", None
    detail = done.stderr.strip()[-200:] or f"R exited with code {done.returncode}"
    return f"error: {detail}; using population values", None


def load_personal(conn, calibration_id: int) -> dict:
    """Read accepted set-up values in the shape WindowFeatures expects."""
    sql = f"SELECT {', '.join(PERSONAL_KEYS)} FROM calibrations WHERE calibration_id = ?"  # noqa: S608
    row = conn.execute(sql + " AND quality = 'accepted'", (calibration_id,)).fetchone()
    if row is None or None in row:
        raise ValueError("Accepted calibration values are unavailable")
    return dict(zip(PERSONAL_KEYS, row, strict=True))
```

```python
# python_app/tests/test_study.py (excerpt)
import subprocess
from contextlib import closing
from types import SimpleNamespace

import pytest

from python_app.storage.db import connect, init_db
from python_app.study import (
    TrialRunner,
    kss_row,
    load_personal,
    read_order,
    run_calibration,
    setup_step_at,
)

PARAMS = {"timing": {"setup_ms": {"forward": 10_000, "blink": 10_000, "closed": 3000}}}
SESSION_ID = "S0007"
ORDER_HEADER = "order_index,instructed,lighting,duration_ms,rest_ms,note\n"


def fake_r(returncode, stdout="", stderr=""):
    """Stand in for subprocess.run without starting R."""

    def run(command, *, capture_output, text, timeout):
        assert command == [
            "Rscript",
            "r/blinkstats/inst/scripts/calibrate.R",
            "--db",
            "db",
            "--session",
            "S1",
        ]
        assert capture_output and text and timeout == 30
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    return run


def test_calibration_set_up_steps_follow_the_params_durations():
    assert setup_step_at(PARAMS, 0)[0] == "forward"
    assert setup_step_at(PARAMS, 15_000)[:1] == ("blink",)
    assert setup_step_at(PARAMS, 21_000)[2] == 2000
    assert setup_step_at(PARAMS, 23_000) is None


def test_calibration_exit_codes_0_2_1_and_timeout():
    ok = fake_r(0, stdout='{"calibration_id": 12, "quality": "accepted"}\n')
    assert run_calibration("db", "S1", run=ok) == ("accepted", 12)
    assert run_calibration("db", "S1", run=fake_r(2))[0].startswith("insufficient")
    assert run_calibration("db", "S1", run=fake_r(1, stderr="boom"))[0].startswith("error: boom")

    def too_slow(*args, **kwargs):
        raise subprocess.TimeoutExpired("Rscript", 30)

    assert run_calibration("db", "S1", run=too_slow) == (
        "error: R took too long; using population values",
        None,
    )


def test_calibration_missing_r_and_bad_output_use_population_values():
    def missing_r(*args, **kwargs):
        raise FileNotFoundError("Rscript")

    for run in (missing_r, fake_r(0, stdout="not JSON"), fake_r(0, stdout="{}")):
        outcome, calibration_id = run_calibration("db", "S1", run=run)
        assert outcome.startswith("error:")
        assert "using population values" in outcome
        assert calibration_id is None


def insert_personal(conn):
    return conn.execute(
        "INSERT INTO calibrations (created_utc, ear_threshold, ear_open_mu, ear_open_sd,"
        " yaw_mu, yaw_sd, pitch_mu, pitch_sd, quality)"
        " VALUES ('2027-03-01T10:00:00Z', 0.2, 0.3, 0.03, 1, 4, -3, 3, 'accepted')"
    ).lastrowid


def test_calibration_personal_values_are_read_back(tmp_path):
    with closing(connect(init_db(tmp_path / "t.sqlite"))) as conn:
        me = load_personal(conn, insert_personal(conn))
    assert me["ear_threshold"] == 0.2 and me["pitch_sd"] == 3
```

In the worker, run the calibration **after** the set-up rows are saved, then switch the pipeline to the new values (the window queues **C**, the worker owns the countdown, and `setup_done` sends the outcome back to the window):

```python
# python_app/main.py, inside Worker
    def on_action(self, name: str) -> None:
        """Receive a window action without changing the worker's study state."""
        if name == "acknowledge":
            self.pipeline.acknowledge()
        elif name == "mute":
            self.pipeline.sound_on = not self.pipeline.sound_on
        elif name in ("setup", "trials", "exclude"):
            self.actions.put(name)

    def _drain_actions(self, t_ms: int) -> None:
        while True:
            try:
                action = self.actions.get_nowait()
            except Empty:
                return
            if action == "setup":
                trials_running = self.trials is not None and self.trials.start_ms is not None
                if self.setup_started is None and not trials_running:
                    self.setup_started = t_ms
                    self.setup_confirmation = None
                    self.pipeline.window.me = self.pipeline.p["population"]
                    self.pipeline.last_step_ms = None
            elif action == "trials" and self.setup_started is None and self.trials is None:
                self._start_trials()
            elif action == "exclude" and self.trials is not None:
                self.trials.exclude_current()

    def _setup_prompt(self, t_ms: int, conn) -> Prompt | None:
        step_now = study.setup_step_at(self.pipeline.p, t_ms - self.setup_started)
        n_steps = len(study.SETUP_PROMPTS)
        if step_now is not None:
            step, instruction, left = step_now
            self.pipeline.setup_step = step
            number = list(study.SETUP_PROMPTS).index(step) + 1
            context = f"Personal set-up · step {number} of {n_steps}"
            if participant := self.session["participant"]:
                context += f" · {participant}"
            duration = self.pipeline.p["timing"]["setup_ms"][step]
            return study.timed_prompt(context, instruction, left, duration)

        self.setup_started = self.pipeline.setup_step = None
        self.pipeline.flush(conn)  # R reads the committed observations through its own connection
        limit = study.CALIBRATION_TIMEOUT_S
        fitting = Prompt(
            f"Personal set-up · {n_steps} of {n_steps} done · waiting for R (at most {limit} s)",
            "Fitting your personal values",
            f"≤ {limit} s",
            0.0,
        )
        self.result.emit(replace(self.pipeline.last, t_ms=t_ms, prompt=fitting))
        outcome, calibration_id = self.run_calibration(self.db_path, self.pipeline.session_id)
        if calibration_id is not None:
            try:
                personal = study.load_personal(conn, calibration_id)
            except ValueError as error:
                outcome = f"error: {error}; using population values"
            else:
                self.pipeline.window.me = personal
                self.setup_confirmation = Prompt(
                    f"Eye-open threshold {personal['ear_threshold']:.2f} · "
                    f"open EAR {personal['ear_open_mu']:.2f} (SD {personal['ear_open_sd']:.2f}) · "
                    f"yaw {personal['yaw_mu']:g}° (SD {personal['yaw_sd']:g}) · "
                    f"pitch {personal['pitch_mu']:g}° (SD {personal['pitch_sd']:g})",
                    "Personal set-up accepted",
                    "done",
                    1.0,
                )
        self.pipeline.last_step_ms = None  # re-evaluate the next frame with the chosen values
        self.setup_done.emit(outcome)
        return self.setup_confirmation

# Inside the frame loop in Worker.run()
                    t_ms = frame.t_ms
                    self._drain_actions(t_ms)
                    prompt = self._study_prompt(t_ms, conn)
                    out = self.pipeline.step(vision.process(frame))
                    self.result.emit(
                        replace(
                            out, t_ms=t_ms, image=frame.image, fps=fps.tick(t_ms), prompt=prompt
                        )
                    )
```

Exit code 0 = accepted (use the new values), 2 = insufficient (keep population values), 1 or a timeout = error (show it; keep population values).

> ☕ **In Java terms.** `subprocess.run([...], timeout=30)` is `new ProcessBuilder("Rscript", ...).start()` followed by `process.waitFor(30, SECONDS)`; `returncode` is `exitValue()`, the number R passes to `quit(status = ...)` (Java's `System.exit`). The `run=subprocess.run` parameter lets the test pass a fake, like injecting a `ProcessRunner` interface that Mockito would mock. `raise` is `throw`; `except subprocess.TimeoutExpired:` is `catch (TimeoutException e)`.

**Task description:**

```text
Build the personal set-up in python_app/study.py for CALIBRATION (TEST-CALIBRATION-3 on the Python
side) as in Phase 3 Step 4 of docs/guide/vision-lead.md: setup_step_at() from params timing.setup_ms,
run_calibration() calling calibrate.R (docs/design.md section 6) and handling exit codes 0, 2, 1
and the timeout, load_personal(), and the worker change that runs it after the set-up rows are
saved. Tests use a fake subprocess for each case and a temporary database.
```

- [x] Step 4 merged

### Phase 3 · Step 5 — The acted-trial prompts

**Branch:** `task/vision-trials` · **Builds:** EXPERIMENT, CONDITIONS · **About:** 2 days

Key **T**: read this participant's trial order from the CSV made in R (`data/orders/P07.csv`: `order_index, instructed, lighting, duration_ms, rest_ms, note`), show each prompt big with a countdown, and save a `trials` row per trial. Each lighting block starts with a 2-minute **Normal block** (`instructed = Normal`, `note = normal block`, [D-021](../decisions.md)): it is saved like a trial, with its note, so R can count it as Normal time but leave it out of the accuracy. Key **X** flags the current trial as not acted properly (`excluded = 1`). The procedure is in [study.md §2](../study.md#2-the-session-about-39-minutes-seated-no-driving).

```python
# add to python_app/study.py (imports stay at the top)
TRIAL_PROMPTS = {
    "Normal": "Look at the road",
    "Drowsy": "Act tired: let your eyes close slowly",
    "Distracted": "Look at the side marker",
    "Using Phone": "Use the phone",
    "Eating": "Take a bite of the snack",
    "Drinking": "Take a sip from the bottle",
}


def read_order(path) -> list[dict]:
    """Read this participant's trial order from the CSV written by make_orders.R."""
    with open(path, newline="", encoding="utf-8") as f:
        order = [
            {
                "order_index": int(row["order_index"]),
                "instructed": row["instructed"],
                "lighting": row["lighting"],
                "duration_ms": int(row["duration_ms"]),
                "rest_ms": int(row["rest_ms"]),
                "note": row.get("note") or None,
            }
            for row in csv.DictReader(f)
        ]
    if len({row["order_index"] for row in order}) != len(order) or any(
        row["instructed"] not in TRIAL_PROMPTS or row["duration_ms"] <= 0 or row["rest_ms"] < 0
        for row in order
    ):
        raise ValueError("Trial orders need unique indices, known behaviours and valid durations")
    return order


class TrialRunner:
    """Walk through the trial order, saving each row after its rest."""

    def __init__(self, session_id: str, order: list[dict]):
        self.session_id = session_id
        self.order = order
        self.index = 0
        self.acted_index = 0
        self.acted_total = sum(trial.get("note") != "normal block" for trial in order)
        self.start_ms: int | None = None
        self.excluded = False
        self.rows: list[dict] = []

    def prompt(self, t_ms: int) -> Prompt | None:
        """Show the current instruction or rest, or None when all trials are done."""
        if self.index >= len(self.order):
            return None
        trial = self.order[self.index]
        if self.start_ms is None:
            self.start_ms = t_ms
        elapsed = t_ms - self.start_ms
        duration, rest = trial["duration_ms"], trial["rest_ms"]
        normal_block = trial.get("note") == "normal block"
        label = (
            "Normal block"
            if normal_block
            else f"Acted trial {self.acted_index + 1} of {self.acted_total}"
        )
        context = f"{label} · {trial['lighting']} light"
        context += " · flagged with X · excluded" if self.excluded else " · X flags this trial"
        if elapsed < duration:
            return timed_prompt(
                context, TRIAL_PROMPTS[trial["instructed"]], duration - elapsed, duration
            )
        if elapsed < duration + rest:
            return timed_prompt(context, "Rest", duration + rest - elapsed, rest)
        self._finish(trial, self.start_ms)
        self.index += 1
        if not normal_block:
            self.acted_index += 1
        self.start_ms, self.excluded = None, False
        return self.prompt(t_ms)

    def exclude_current(self) -> None:
        """Key X flags the current trial, including while its rest is running."""
        if self.start_ms is not None:
            self.excluded = True

    def _finish(self, trial: dict, start_ms: int) -> None:
        self.rows.append(
            {
                "trial_id": f"{self.session_id}-T{trial['order_index']:02d}",
                "session_id": self.session_id,
                "instructed": trial["instructed"],
                "lighting": trial["lighting"],
                "start_t_ms": start_ms,
                "end_t_ms": start_ms + trial["duration_ms"],
                "order_index": trial["order_index"],
                "excluded": int(self.excluded),
                "note": trial.get("note"),
            }
        )
```

```python
# add to python_app/tests/test_study.py
def test_experiment_order_file_is_read_with_numbers(tmp_path):
    path = tmp_path / "P07.csv"
    path.write_text(
        ORDER_HEADER + "1,Normal,bright,120000,5000,normal block\n2,Drinking,bright,10000,5000,\n"
    )
    order = read_order(path)
    assert order[0]["note"] == "normal block"
    assert order[1] == {
        "order_index": 2,
        "instructed": "Drinking",
        "lighting": "bright",
        "duration_ms": 10000,
        "rest_ms": 5000,
        "note": None,
    }


def test_experiment_trials_run_in_order_and_x_flags_the_current_one():
    order = [
        {
            "order_index": 1,
            "instructed": "Drinking",
            "lighting": "bright",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
        {
            "order_index": 2,
            "instructed": "Eating",
            "lighting": "bright",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
    ]
    runner = TrialRunner(SESSION_ID, order)
    first = runner.prompt(0)
    assert first.text == "Take a sip from the bottle" and first.timer == "1 s"
    assert runner.prompt(1200).text == "Rest"
    assert runner.prompt(1600).text == "Take a bite of the snack"
    runner.exclude_current()
    rest = runner.prompt(3000)
    assert rest.text == "Rest" and "excluded" in rest.context
    assert runner.prompt(4000) is None
    assert [(r["start_t_ms"], r["end_t_ms"], r["excluded"]) for r in runner.rows] == [
        (0, 1000, 0),
        (1600, 2600, 1),
    ]


def test_experiment_x_during_the_rest_flags_the_trial_just_shown():
    order = [
        {
            "order_index": 1,
            "instructed": "Normal",
            "lighting": "dim",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
    ]
    runner = TrialRunner(SESSION_ID, order)
    runner.prompt(0)
    rest = runner.prompt(1200)
    assert rest.text == "Rest" and rest.timer == "1 s" and rest.progress == 0.4
    assert runner.rows == []
    runner.exclude_current()
    assert runner.prompt(1600) is None
    assert runner.rows[0]["excluded"] == 1
```

A trial's row is saved when its rest ends, so the operator can still press **X** during the rest. Let the last rest finish before ending the trials.

The worker calls `runner.prompt(frame.t_ms)` every frame, puts the prompt in the result for the window, and moves finished rows to the pipeline so they are saved with the next batch:

```python
# python_app/main.py, inside Worker
    def _start_trials(self) -> None:
        participant = self.session["participant"]
        self.setup_confirmation = None
        if not participant:
            self.notice.emit("Acted trials need a participant code.")
            return
        path = ORDER_DIR / f"{participant}.csv"
        try:
            order = study.read_order(path)
        except FileNotFoundError:
            self.notice.emit(f"No order file for {participant}.")
            return
        except (OSError, KeyError, ValueError) as error:
            self.notice.emit(f"Could not read the trial order for {participant}: {error}")
            return
        if order:
            self.trials = study.TrialRunner(self.pipeline.session_id, order)
        else:
            self.notice.emit(f"The order file for {participant} is empty.")

    def _study_prompt(self, t_ms: int, conn) -> Prompt | None:
        if self.setup_started is not None:
            return self._setup_prompt(t_ms, conn)
        if self.trials is not None:
            prompt = self.trials.prompt(t_ms)
            self.pipeline.rows["trials"].extend(self.trials.rows[self.saved_trials :])
            self.saved_trials = len(self.trials.rows)
            if prompt is not None:
                return prompt
        return self.setup_confirmation
```

> ☕ **In Java terms.** `csv.DictReader` gives each CSV row as a `Map<String, String>` (like OpenCSV or Jackson's CSV mapper), so every value arrives as text: convert with `int(...)`. `-(-a // b)` rounds a division **up** (Python's `//` rounds down, also for negatives, unlike Java's `/`). `self.trials.rows[self.saved_trials :]` is `rows.subList(saved, rows.size())`.

**Task description:**

```text
Build the trial prompts in python_app/study.py for EXPERIMENT and CONDITIONS as in Phase 3 Step 5 of
docs/guide/vision-lead.md: read_order() for the CSV written by R, a TrialRunner giving each prompt
with a countdown and a rest (durations from the file), trials rows saved when the rest ends, and key
X setting excluded = 1 on the current trial (also during its rest). Tests with given times and a
small order file.
```

- [x] Step 5 merged

### Phase 3 · Step 6 — Sleepiness ratings

**Branch:** `task/vision-kss` · **Builds:** FATIGUE-STUDY · **About:** half a day

> 💡 **New idea: the KSS.** A 1–9 sleepiness scale (1 = extremely alert, 9 = fighting sleep). During the boring drive the operator asks it out loud every 5 minutes.

```python
# add to python_app/study.py
def kss_row(session_id: str, t_ms: int, score) -> dict:
    """Build a sleepiness rating from a whole-number score on the KSS scale."""
    if type(score) is not int or not 1 <= score <= 9:
        raise ValueError("KSS must be a whole number from 1 to 9")
    return {"session_id": session_id, "t_min": t_ms / 60_000, "score": score}
```

```python
# add to python_app/tests/test_study.py
def test_fatigue_study_kss_row_and_refusals():
    assert kss_row(SESSION_ID, 300_000, 6) == {"session_id": SESSION_ID, "t_min": 5.0, "score": 6}
    for bad in (0, 10, 5.5, "7", True):
        with pytest.raises(ValueError):
            kss_row(SESSION_ID, 0, bad)
```

Key **K** opens the entry; the dialog itself only allows 1–9. The KSS panel follows DESIGN.md (nine boxes), not a plain number dialog. A reminder appears every `timing.kss_every_ms`:

```python
# python_app/window.py
class KssDialog(QDialog):
    """A modal Karolinska Sleepiness Scale that accepts a click or a digit."""

    def __init__(self, parent: QWidget):
        super().__init__(parent, Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("kssDialog")
        self.setWindowTitle("Karolinska Sleepiness Scale")
        self.score = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)
        title = QLabel(self.windowTitle())
        title.setFont(study_font(self, 15, bold=True))
        layout.addWidget(title)

        boxes = QHBoxLayout()
        boxes.setSpacing(6)
        for score in range(1, 10):
            button = QPushButton(str(score))
            button.setFixedSize(52, 52)
            button.setFont(study_font(self, 24, mono=True))
            button.setAutoDefault(False)
            button.clicked.connect(lambda checked=False, score=score: self.pick(score))
            boxes.addWidget(button)
        layout.addLayout(boxes)

        ends = QHBoxLayout()
        left, right = QLabel("1 extremely alert"), QLabel("9 fighting sleep")
        for label in (left, right):
            label.setObjectName("kssEnd")
            label.setFont(study_font(self, 12))
        ends.addWidget(left)
        ends.addStretch()
        ends.addWidget(right)
        layout.addLayout(ends)

    def pick(self, score: int) -> None:
        self.score = score
        self.accept()

    def keyPressEvent(self, event) -> None:
        if Qt.Key.Key_1 <= event.key() <= Qt.Key.Key_9:
            self.pick(event.key() - Qt.Key.Key_0)
        else:
            super().keyPressEvent(event)

# Inside BlinkWindow
    kss_rated = Signal(int)

    def _refresh_prompt(self) -> None:
        prompt = self.frame_prompt or self.study_notice
        if self.kss_reminder and self.frame_prompt is not None and not self.kss_dialog.isVisible():
            prompt = replace(
                self.frame_prompt, context=f"{KSS_QUESTION} (K) · {self.frame_prompt.context}"
            )
        elif self.kss_reminder:
            prompt = Prompt("Ask out loud, then enter the answer (K)", KSS_QUESTION, "K", 0.0)
        self.prompt_band.show_prompt(prompt)

    @Slot()
    def show_kss_reminder(self) -> None:
        self.kss_reminder = True
        self._refresh_prompt()

    @Slot()
    def open_kss(self) -> None:
        self.kss_dialog.open()
        self.show_kss_reminder()
        self.kss_dialog.move(
            self.prompt_band.mapToGlobal(
                QPoint(
                    (self.prompt_band.width() - self.kss_dialog.width()) // 2,
                    self.prompt_band.height() + 24,
                )
            )
        )

    @Slot()
    def _save_kss_rating(self) -> None:
        self.kss_reminder = False
        self.kss_rated.emit(self.kss_dialog.score)
        self._refresh_prompt()

# In main()
    window.kss_rated.connect(
        lambda score: pipeline.queue("kss", study.kss_row(session_id, window.last_t_ms, score))
    )
    if args.session_type == "study":
        reminder = QTimer(window)
        reminder.timeout.connect(window.show_kss_reminder)
        reminder.start(params["timing"]["kss_every_ms"])
```

> ☕ **In Java terms.** `kss_row` is the hand-written version of Bean Validation's `@Min(1) @Max(9) int score`; `raise ValueError(...)` is `throw new IllegalArgumentException(...)`. Python can chain comparisons: `1 <= score <= 9` means `1 <= score && score <= 9`. `QTimer` is a Swing `Timer`: it calls the function on the window's thread.

- [x] Step 6 merged (TEST-FATIGUE-STUDY-1)

---

## Phase 5 — Study

### Phase 5 · Step 1 — Support the sessions

Before each session, put the camera and chair on their tape marks and check speed and the face:

```bash
python -m python_app.bench --seconds 10
```

During it, watch the live numbers and note any moment that looks wrong, **by session code and time, never by name**. Bugs found are fixed only with the team's agreement (the app is frozen during the study).

- [ ] Sessions supported

---

## Phase 7 — Demo

### Phase 7 · Step 1 — The demo laptop, offline

1. Install everything on the demo laptop with [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day); fix the guide where it was wrong.
2. Run `make perf` and record the numbers.
3. Check every file the demo needs is on the laptop, then load the models with Wi-Fi **off**:

   ```bash
   ls python_app/models/face_landmarker.task python_app/models/hand_landmarker.task python_app/models/yolo26n.pt models/params_v1.json
   ```

   ```bash
   python -c "from python_app.vision import Vision; Vision.create(); print('models load offline')"
   ```

4. With Wi-Fi still off, run the whole demo once.

- [ ] Demo laptop ready and tested offline

Sources: [MediaPipe Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker/python), [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python), [Ultralytics predict](https://docs.ultralytics.com/modes/predict/), [pytest parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html), [Soukupová & Čech 2016](https://vision.fe.uni-lj.si/cvww2016/proceedings/papers/05.pdf).
