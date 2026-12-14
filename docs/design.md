# Design

How Blink is built: the pieces, the database, the params file, the detection steps and the screens. The plan in plain words is in [PROJECT_PLAN.md](PROJECT_PLAN.md); the maths is in [statistics.md](statistics.md).

## 1. The pieces

| Piece | What it does | Language | Owner |
|---|---|---|---|
| **Blink Live** (`python_app/`) | Camera → measurements → R's model → events and warnings → saves to the database; the window | Python 3.11 | Vision lead (measurements), App lead (the rest) |
| **Database** (`data/blink.sqlite`) | Stores everything; read by R while Python writes (WAL mode) | SQLite | App lead |
| **Params file** (`models/params_vN.json`) | Every number the live app uses, written by R | JSON | Model lead writes, App lead reads |
| **blinkstats** (`r/blinkstats/`) | Simulator, personal set-up fitting, model training, params export, every analysis | R 4.4+ | Model lead (model, set-up, accuracy), Analysis lead (analyses, fatigue, Challenge) |
| **Blink Lab** (`r/shiny/`) | The dashboard: Live, Analysis, Results | R Shiny | Analysis lead |
| **Reports** (`r/quarto/`) | The paper and a report per session | Quarto | Analysis lead |

The two languages never call each other per frame. They meet in **two files**: the database (Python → R) and the params file (R → Python). The only direct call is the personal set-up, where the app runs one R script and waits a few seconds (§6).

## 2. The Python app

A flat package: one file per job.

| File | Main contents | Owner |
|---|---|---|
| `main.py` | Starts the window, loads the params, opens the camera | App |
| `camera.py` | `Camera`: frames with a monotonic `t_ms`; notices when the camera is lost | Vision |
| `landmarks.py` | The MediaPipe point numbers Blink uses, and a fake-face helper for tests | Vision |
| `measures.py` | Pure maths: `ear()`, `mar()`, `head_angles()`, `hand_distances()` | Vision |
| `vision.py` | `FrameFeatures` and `OBJECT_GROUPS` (the hand-off); `Vision`: MediaPipe face and hand landmarkers, YOLO on every Nth frame → one `FrameFeatures` record per frame | Vision |
| `bench.py` | The speed benchmark (`make perf`) | Vision |
| `detector.py` | `load_params()`, `WindowFeatures` (the 13 features per window), `probabilities()` (softmax), `EventTracker`, `AlertPolicy` | App |
| `storage/db.py` (+ `schema.sql`), `storage/export.py` | Open the database, write rows in batches; `make export` writes the brief's CSV | App |
| `window.py` → `ui/` | The PySide6 window ([D-026](decisions.md)): `ui/theme.py` (DESIGN.md tokens, bundled fonts, icons), `ui/widgets.py` (band, panels, bars, events, keys, Ready and help screens), `ui/strip.py` (recording strip), `ui/canvas.py` (camera picture and live face points), `ui/window.py` (layout C) | App |
| `study.py` | The set-up steps, the trial prompts, the sleepiness prompt ([D-015](decisions.md)); Challenge tries | Vision (Challenge: App) |
| `replay.py` | Demo backup: a recorded session's measurements played back through the pipeline | App |
| `tests/` | One test file per module | Both |

**Threads.** The window runs on the main thread. **One worker thread** (`QThread`) loops: read a frame → measure → (every Nth frame) YOLO → features → model → events → queue rows → write a batch to the database once a second → send the result to the window with a Qt signal. Nothing slow ever runs on the main thread. The window receives only the latest frame (a one-slot hand-off); the pipeline still processes and saves every frame. The worker also sends a typed `status` (starting, ready, recording, camera_lost, vision_failed, no_params, stopped), the Ready-screen `checks`, and `key_feedback` when a key does nothing. The model's window features use only the frames that are saved (`timing.observation_hz`), the same rows R trains on.

**The `FrameFeatures` record** (the Vision → App hand-off):

| Field | Meaning | Missing |
|---|---|---|
| `t_ms` | Milliseconds since the session started | — |
| `face_visible`, `visibility` | Was a face found; 0–1 quality | — |
| `ear_l`, `ear_r`, `ear_avg` | Eye openness | `None` if no face |
| `mar` | Mouth opening | `None` if no face |
| `yaw_deg`, `pitch_deg`, `roll_deg` | Head angles | `None` if no face |
| `hand_mouth_d`, `hand_ear_d` | Closest hand point to the mouth / ear, in eye-distances | `None` if no hand or no face |
| `obj_class`, `obj_score` | YOLO class name of the best object Blink cares about (`cell phone`, `cup`, `bottle` or a food) and its score; both sides group the names with the same table | `None` if nothing seen |
| `gaze_down`, `gaze_side`, `jaw_open`, `mouth_pucker` | Face movement scores | `None` if unavailable |
| `phone_score`, `cup_score`, `food_score` | Score of the best box in each group, kept separately per frame | `None` for a missing group |
| `phone_face_d`, `phone_hand_d` | Phone box to face and hand, in eye-distances | `None` if unavailable |
| `cup_mouth_d`, `food_mouth_d` | Cup or bottle box and food box to mouth, in eye-distances | `None` if unavailable |

## 3. The database

```mermaid
erDiagram
  participants ||--o{ sessions : has
  participants ||--o{ calibrations : has
  sessions ||--o{ observations : contains
  sessions ||--o{ events : contains
  sessions ||--o{ trials : contains
  sessions ||--o{ kss : contains
  sessions ||--o{ challenge : contains
```

| Table | One row is | Key columns | Written by |
|---|---|---|---|
| `participants` | A volunteer, by code only | `participant_code` (P01), `glasses`, `consent` | Python |
| `sessions` | A recording | `session_type` (setup, study, challenge, demo, synthetic), `lighting`, `camera_angle`, `valid_seconds`, `params_version` | Python |
| `observations` | One moment (~10 per second) | measurements including the nullable gaze, mouth, score and distance columns above, the six probabilities, `primary_state`, `visibility`, `alert_level`, `setup_step` | Python |
| `events` | One episode, counted once | `behavior`, start/end, `duration_ms`, `peak_prob`, `ear_min`, `head_pose`, `reason`, `alert_level`, `alert_acknowledged`, `sound_played` | Python |
| `trials` | One acted, prompted behaviour | `instructed`, `lighting`, start/end, `order_index`, `excluded` | Python |
| `kss` | One sleepiness rating | `t_min`, `score` (1–9) | Python |
| `calibrations` | One personal set-up result | `ear_threshold`, `ear_open_mu/sd`, `yaw_mu/sd`, `pitch_mu/sd`, `quality` | R |
| `challenge` | One Challenge Mode try | `instructed`, `predicted` | Python |
| `brief_export` (view) | The brief's 7 columns, made from `events` | Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert | — |

The exact definitions are in `python_app/storage/schema.sql`. **Rules:** a missing measurement is `NULL`; no names; no video; the database file is never committed. SQLite runs in **WAL mode**, so R and Shiny can read while Python writes.

## 4. The params file (`models/params_vN.json`)

Written **only** by `blinkstats::export_params()`; never edited by hand. Each new version gets a new number (`v0`, `v1`, …) and old files are kept.

Selected fields from the pre-study file `models/params_v0_2.json` ([D-031](decisions.md)).

```json
{
  "calibrated": false,
  "states": ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"],
  "features": {
    "names": ["ear_z", "closed_frac", "blink_rate", "yaw_z", "pitch_z", "gaze_down",
              "mouth_open", "mouth_motion", "hand_mouth_near", "hand_ear_near",
              "phone_near", "cup_near", "food_near"],
    "fill": {"hand_mouth_near": 0, "hand_ear_near": 0}
  },
  "model": {
    "classes": ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking", "Yawning"],
    "class_state": ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking", "Drowsy"]
  },
  "alerts": {"sleeping_after_ms": 3000},
  "timing": {"memory_ms": 3000, "yolo_every_n_frames": 3}
}
```

R estimates `population`, feature centres and scales, model weights and event cut-offs.
It copies alerts, timing and `head_pose_z` from `settings.yml`. Each class has an intercept and a row of weights in feature order.
Both `model.classes` and `model.class_state` are optional. Classes default to the states. Without a map, each class counts as its own state.

Missing or invalid params stop detection and show **UNCALIBRATED**. A valid file with `calibrated: false` runs with the same badge.

## 5. Detection, step by step

1. Every `timing.step_ms`, check the last `timing.window_ms`. If the share of visible faces falls below `visibility_floor`, return **Unknown**.
2. Use the person's accepted set-up or fall back to `population`.
3. Compute the 13 features below. “Memory” means the last `timing.memory_ms` (3 s). Other features use the short window. Nearness is `exp(-distance)` in eye-distances. No hand gives zero nearness (`NO_HAND`). An object with no usable score and distance contributes zero. Raw missing measurements stay NULL.

| Feature | Calculation |
|---|---|
| `ear_z` | Mean EAR minus open-eye mean, divided by open-eye SD |
| `closed_frac` | Share of valid EAR readings below the eye cut-off |
| `blink_rate` | Complete open–closed–open blinks per minute over memory, using visible frames with valid EAR |
| `yaw_z` | Mean absolute deviation from personal mean yaw, divided by yaw SD |
| `pitch_z` | Mean pitch minus personal mean pitch, divided by pitch SD |
| `gaze_down` | Mean downward gaze score |
| `mouth_open` | Mean mouth opening (MAR) |
| `mouth_motion` | Mean absolute change between successive valid MAR readings over memory (chewing), zero if no pair |
| `hand_mouth_near` | Greatest hand-to-mouth nearness over memory |
| `hand_ear_near` | Greatest hand-to-ear nearness in the short window |
| `phone_near` | Highest phone score × nearness to the closer of face and hand over memory |
| `cup_near` | Highest cup or bottle score × nearness to mouth over memory |
| `food_near` | Highest food score × nearness to mouth over memory |

4. Standardise features with `center` and `scale`. For each class, add its intercept to the weighted sum. Apply softmax across the 7 classes. Add Yawning to Drowsy using `class_state`.
5. Save the six state probabilities. The highest leads. Ties favour Drowsy > Using Phone > Distracted > Drinking > Eating > Normal.
6. **Events:** for each risky state, an event **opens** when its probability stays ≥ its cut-off (`enter_by_state` if R gave the state its own, otherwise `enter_prob`; never below 0.5) for `min_event_ms` and **closes** when it drops below `exit_prob`. Each risky state has its own tracker, but the six probabilities add up to 1, so two states can never both be above `enter_prob`: a second event can open only while the first is fading out (still above `exit_prob`). Blink does not claim two behaviours at once ([D-020](decisions.md)). Stopping the session closes open events with `incomplete = 1`.
7. **Warnings:** an open event starts at **INFO**, becomes **WARNING** after `warning_after_ms`, and **CRITICAL** (with sound) after `critical_after_ms` for `critical_states`. After it clears, the same state cannot warn again for `cooldown_ms`.
   - When Drowsy leads and the Yawning class scores higher than the Drowsy class, show **Yawning**. It can reach WARNING at most. It is checked first, because people squeeze their eyes shut in a yawn.
   - Otherwise, **Sleeping** goes straight to CRITICAL, even during cooldown, when EAR has stayed below the personal cut-off without a break for `alerts.sleeping_after_ms` (3000 ms). Euro NCAP SD 202 uses 3 s as the sleep limit.
   - The screen shows Sleeping or Yawning. Both keep `events.behavior = Drowsy`. Store the name in `events.reason`, keeping Sleeping if both occur.
8. **Head pose for the export:** Forward, Down, Side or Down/Side, by comparing the yaw and pitch z-scores with `head_pose_z`.

## 6. The personal set-up call

1. The app runs the set-up (look forward 10 s, blink normally 10 s, close your eyes 3 s; the durations are `timing.setup_ms` in the params file), saving observations tagged with `setup_step`.
2. It runs `Rscript r/blinkstats/inst/scripts/calibrate.R --db data/blink.sqlite --session S0007` in the background (at most 30 seconds); the camera picture and the measurements keep running meanwhile.
3. R uses `fit_setup()` with minimum spreads from `setup.min_sd` in `settings.yml`, writes one `calibrations` row, and prints one line: `{"calibration_id": 12, "quality": "accepted"}`.
4. Exit code `0` = accepted, `2` = insufficient (the population values are used), `1` = error (shown to the operator; the population values are used).

## 7. The screens

**Blink Live (PySide6, one window).**

| Area | Shows |
|---|---|
| Video | The camera picture, letterboxed, with the face points drawn live (never saved) |
| State block | Behaviour icon and name, probability, how long, EAR, and the calibration line (`UNCALIBRATED` badge, params version) |
| Probability bars | The six probabilities; only the leading state's bar takes its colour |
| Warning band | Quiet, INFO, WARNING or CRITICAL: the open event's behaviour and how long, the level line, the sound state, Acknowledge |
| Event table | Time, behaviour, peak p, length, alert; open events first |
| Recording strip | The last 65 s: hypnogram, EAR, yaw, pitch, Unknown gaps, the open event shaded |
| Status bar | Session, participant, params version, camera fps, clock |

Blink Live opens on a **Ready** screen (camera, params, vision and database checked; nothing saved). **S** starts a session and **S** again stops it ([D-027](decisions.md)). Keyboard shortcuts: **S** start or stop, **C** personal set-up, **T** start the acted trials, **K** enter a sleepiness rating (study sessions), **X** flag the current trial, **1–6** Challenge result, **Space** acknowledge, **M** mute, **?** every key. A key that does nothing says why.

**Blink Lab (Shiny, three tabs).**

| Tab | Shows |
|---|---|
| Live | Current state, probabilities, open events and warnings; redrawn when the database changes (checked every second) |
| Analysis | Every brief analysis with filters, the event-log CSV; **Black Box** (its own session picker): pick an event to see its 20-second chart of measurements and probabilities |
| Results | Accuracy and confusion matrix, reliability chart, personal vs population, eye closure vs sleepiness, Challenge score |

**Quarto.** `r/quarto/paper.qmd` (the paper) and `r/quarto/session_report.qmd` (one report per session).

Look and feel (colours, fonts, how warnings look) are agreed with the team as still images before building (rule in [RULES.md §8](../RULES.md#8-design)). The proposed look is in [DESIGN.md](../DESIGN.md); every screen, with its still image and how to build it, is in [design/README.md](../design/README.md). Agreed in [D-026](decisions.md): Blink Live uses the full-camera layout with floating panels, Blink Lab a left navigation column (a top bar below 900 px).

## 8. Privacy and safety by design

| Risk | What we do |
|---|---|
| Faces or names leave the laptop | No video saved; codes not names; the database is git-ignored; no network use at runtime |
| Real data in the repository | Tests use the simulator or hand-made rows only; `make security` scans for secrets |
| A broken or edited params file | Fail closed into `UNCALIBRATED` (§4) |
| Someone treats it as a safety device | Start-up disclaimer; seated, stationary testing only; the paper says so |

## 9. Units and conventions

| Quantity | Convention |
|---|---|
| Time in a session | `t_ms`, integer milliseconds since the start, from a monotonic clock |
| Wall-clock time | ISO-8601 UTC with `Z` in the database |
| Yaw | Degrees, positive when the driver turns to **their** left |
| Pitch | Degrees, positive when looking **up** |
| Distances | Divided by the distance between the eyes (so they do not depend on how close you sit) |
| Probabilities | 0–1; the six add up to 1 |

## 10. The brief's CSV export

Columns `Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert` from the `brief_export` view, plus `Timestamp_UTC`; UTF-8, comma-separated, ordered by session and time. One row per event, **plus one `Normal` row for each gap between risky events** (with `Alert = OFF`), as in the brief's example ([D-022](decisions.md)). `Timestamp` is local time `HH:MM:SS` as in the brief; `Timestamp_UTC` keeps the exact UTC time; the database itself stays in UTC. Missing EAR is an empty cell, never 0. *(The view still has the old form until its own task changes it.)*

## 11. Ready-made models and outside datasets

Nothing in Blink's live detection is trained by the team except the R model. The vision models are downloaded and used as they are; YOLO is not fine-tuned. The pre-study model uses Kinetics-600 validation clips. For v1 we plan to train on our volunteers **plus DMD**, and UTA-RLDD is the planned outside test ([D-019](decisions.md), [statistics.md §4 and §11](statistics.md#11-the-outside-test-uta-rldd)). Licences below were read from search results on 2026-11-26; **read each official page before downloading.**

**Models we use as they are (already in the plan)**

| Model | Gives | Licence |
|---|---|---|
| MediaPipe Face Landmarker | 478 face points, plus 52 blendshape scores (`eyeBlinkLeft`, `jawOpen`…) | Apache 2.0 for the code; check the model card for the model files |
| MediaPipe Hand Landmarker | 21 points per hand | As above |
| [Ultralytics YOLO26n](https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt) (official COCO weights) | `python_app/models/yolo26n.pt` finds phones, cups, bottles and food every 3rd frame. Use the Mac GPU when available and reuse boxes between runs. | AGPL-3.0 |

**Outside driver datasets ([D-019](decisions.md))**

| Dataset | What is in it | Fit for Blink | Access |
|---|---|---|---|
| [UTA-RLDD](https://sites.google.com/view/utarldd/home) | 60 people, ~30 h, self-recorded on a webcam or phone indoors; alert / low vigilance / drowsy | **The planned outside test** of Drowsy (never trained on, unless DMD is refused: then 40 people train and 20 test) | Download page; cite the paper; licence not stated |
| [DMD (Vicomtech)](https://dmd.vicomtech.org/) | 37 drivers, 41 h; face, body and hand cameras; distraction (phone, drinking…), drowsiness, gaze labels | **Planned for v1 training** (clean classes only: Normal, Using Phone, Drinking, Drowsy) | CC BY-NC-ND 4.0; download form |
| [Open Images V7](https://docs.ultralytics.com/datasets/detect/open-images-v7) ("Mobile phone", "Coffee cup", "Bottle") | Labelled object photos | Not used: YOLO is not fine-tuned (D-019) | CC BY (confirm for V7) |
| [Roboflow Universe](https://universe.roboflow.com/) driver projects (for example `driver_frontal_cam`, `Specified Data Set`, `Eating-Drinking`) | Small phone / eating / drinking sets in YOLO format | Not used | Per project, often CC BY 4.0 |

**Not recommended:** State Farm Distracted Driver and AUC Distracted Driver (side view from the passenger seat, restricted use), Drive&Act (six views, infrared, heavy), NTHU-DDD (no official access found; mostly infrared).

**Rules:** every accuracy figure is still leave-one-person-out on our own volunteers (EXPERIMENT); outside rows are only ever training data there. The outside test is written into [statistics.md](statistics.md) before the `prereg-v1.0` tag, and **the tag waits for DMD** (approved, measured, mapped and tested). Outside videos are measured by the same Python code (D-002) and mapped to our labels in R. The videos **and the rows measured from them** are kept outside the repository and never committed (DMD's licence allows no redistribution of changed copies); their faces never appear in the paper; the Model lead fills in each form and follows its terms.
