# Interface Control Document (ICD)

| | |
|---|---|
| Document ID | BLK-DOC-22 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead (Python side) and Statistics lead (R side) |
| Reviewers | Whole team |
| Related | [params.schema.json](params.schema.json), [Database Design](20-database-design.md), [SDD](19-software-design-description.md), [Methods Spec](23-statistical-methods-specification.md), [CM Plan](../02-planning/10-configuration-management-plan.md) §5 |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft of the Python–R contract |

---

## 1. Interfaces covered

| ID | Interface | Producer → consumer | Medium |
|---|---|---|---|
| IF-1 | Params file | R → Python | `models/params_vN.json` |
| IF-2 | Database | Python ⇄ R (ownership per table) | `data/blink.sqlite` |
| IF-3 | Calibration call | Python → R → Python | `Rscript` process + database + stdout JSON |
| IF-4 | Brief CSV export | Python or R → instructor | CSV file |
| IF-5 | Python internal module interfaces | Python ↔ Python | Function signatures |
| IF-6 | R package interface | R ↔ R, Shiny, Quarto | Exported functions |

A change to any interface changes this document, both sides and their tests in **one** pull request (CM Plan §6).

## 2. IF-1 — Params file (`params_vN.json`)

### 2.1 Rules

- Written only by `blinkstats::export_params()`. It is never edited by hand.
- Validated against [params.schema.json](params.schema.json) (JSON Schema 2020-12):
  - in R before it is written
  - in Python before it is used (STAT-MODELS-2)
- **Size limit:** Python refuses files over 1 MB before parsing.
- **Fail closed:** if a file is missing, too large, invalid, or has an unknown `schema_version`, Python loads nothing from it and enters `UNCALIBRATED` mode (STAT-MODELS-3).
- **Order:** every vector and matrix follows the `states` order: Normal, Drowsy, Distracted, Using Phone, Eating, Drinking.
- **Released files are immutable.** A change makes a new `vN+1` (CM Plan §4).

### 2.2 Sections

| Section | Contents | Estimated how (Methods Spec section) | Used by |
|---|---|---|---|
| `provenance` | Code commit, export version and SHA-256, training group (must be `T`), number of participants, R version | — | Logged; shown in the UI and the trip report |
| `population.ear` | 2-component GMM on EAR and its equal-likelihood threshold | §3.1 | Closure, PERCLOS (uncalibrated participants) |
| `population.perclos` | Window length and P80 closure fraction | §3.2 | PERCLOS feature |
| `population.blink` | Min and max blink duration | §3.3 | Blink detection |
| `population.yawn` | MAR threshold, minimum duration | §3.4 | Yawn feature |
| `population.forward_pose` | Mean and covariance of (yaw, pitch, gaze_x) looking forward | §4.1 | Mahalanobis feature |
| `population.distraction` | α, χ² threshold, minimum look-away duration | §4.2 | Look-away feature |
| `population.head_pose_categories` | z-cut-offs for Side and Down | §4.3 | Event `head_pose` |
| `population.cusum` | k, h, ARL₀, sampling rate | §3.5 | CUSUM feature |
| `emission_model` | Multinomial logistic: features, scaling, intercepts, coefficients, class priors | §5 | Per-window state probabilities |
| `hmm` | Step, initial distribution, 6×6 transition matrix | §6 | Forward filter |
| `calibration_map` | Platt or isotonic per state | §7 | Calibrated confidence |
| `events` | Enter and exit probabilities, minimum event and gap durations | §8 | Event segmentation |
| `policy` | Alert timing, critical states, cooldown, sampling rates: **design choices**, not estimates | §9 | Alerts, scheduling |

### 2.3 Personal parameters

`calibrations.params_json` holds a participant's own values in the same shapes as `population.ear` and `population.forward_pose`, plus `quality`. At session start, Python takes `population` from the params file and, if an `accepted` calibration exists for the participant, **overrides** `ear` and `forward_pose` with the personal values. The session records the calibration used (schema v2, G6).

### 2.4 Example (illustrative values, not estimates)

```json
{
  "params_version": "v1",
  "schema_version": 1,
  "created_utc": "2026-12-20T10:00:00Z",
  "provenance": { "code_commit": "abc1234", "export_version": "blink_export_v3",
                  "export_sha256": "<64 hex chars>", "training_group": "T",
                  "participants_n": 6, "r_version": "4.6.1" },
  "states": ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"],
  "population": {
    "ear": { "closed_mu": 0.10, "closed_sd": 0.03, "open_mu": 0.29, "open_sd": 0.03,
             "closed_weight": 0.08, "threshold": 0.18 },
    "perclos": { "window_s": 60, "closure_fraction": 0.8 },
    "blink": { "min_ms": 80, "max_ms": 500 },
    "yawn": { "mar_threshold": 0.6, "min_ms": 1500 },
    "forward_pose": { "mean": [0, -5, 0.5],
                      "cov": [[16, 0, 0], [0, 9, 0], [0, 0, 0.004]] },
    "distraction": { "alpha": 0.01, "d2_threshold": 11.34, "min_ms": 1500 },
    "head_pose_categories": { "z_side": 2.58, "z_down": 2.58 },
    "cusum": { "k": 0.5, "h": 8.0, "arl0_samples": 54000, "sample_hz": 15 }
  },
  "emission_model": { "type": "multinomial_logistic", "window_ms": 1000, "features": ["…"],
                      "scaling": { "center": [0], "scale": [1] },
                      "intercept": [0, 0, 0, 0, 0, 0], "coefficients": [[0], [0], [0], [0], [0], [0]],
                      "class_priors": [0.5, 0.1, 0.1, 0.1, 0.1, 0.1] },
  "hmm": { "step_ms": 100, "initial": [1, 0, 0, 0, 0, 0], "transition": [["…6 rows…"]] },
  "calibration_map": { "method": "platt", "per_state": [{ "a": 1, "b": 0 }, "…"] },
  "events": { "enter_prob": 0.7, "exit_prob": 0.4, "min_event_ms": 500, "min_gap_ms": 1000 },
  "policy": { "warning_after_ms": 1500, "critical_after_ms": 4000,
              "critical_states": ["Drowsy"], "cooldown_ms": 10000,
              "observation_hz": 10, "object_hz": 5, "visibility_floor": 0.5 }
}
```

(11.34 is the 0.99 quantile of χ² with 3 degrees of freedom; every other number above is a placeholder.)

## 3. IF-2 — Database ownership contract

One writer per table, to avoid conflicts and to make clear who is responsible for each value.

| Table | Writer | Readers | Notes |
|---|---|---|---|
| participants | Py (operator form) | R | |
| sessions | Py | R, Shiny | `valid_seconds` set at close |
| observations | Py (writer thread, batched) | R, Shiny | ~10 Hz |
| micro_events (v2) | Py | R | Frame-rate blinks, yawns, nods |
| events | Py | R, Shiny | |
| alerts | Py | R, Shiny | |
| trials | Py (Study Runner; annotation form for labels) | R | Labels blind to predictions |
| predictions | R (offline replay: `fixed`, `personal`); Py (`live`) | R | Primary key (trial, detector) prevents collisions |
| kss, pvt | Py | R | |
| calibrations | R (calibration entry point) | Py | Written during IF-3 |
| meta (v2) | Py (migrations) | R, Py | `schema_version` |

**Concurrency:** SQLite in WAL mode. Python holds the only long-lived write connection. R opens read-only connections (`SQLITE_RO`), except the calibration entry point, which writes one `calibrations` row in a short transaction. Spike S3 verifies this.

## 4. IF-3 — Calibration call

```
Rscript r/blinkstats/inst/scripts/calibrate.R --db data/blink.sqlite --session S0007
```

| Item | Contract |
|---|---|
| Input | The calibration session's observations, tagged by calibration step (schema v2 `block_label` or a step column) |
| Processing | `blinkstats::fit_calibration()` (Methods Spec §3.1, §4.1); quality rating |
| Output (database) | One `calibrations` row |
| Output (stdout) | One line of JSON: `{"calibration_id": 12, "quality": "accepted"}` |
| Exit codes | `0` accepted; `2` insufficient (row still written, quality = insufficient); `1` error (no row) |
| Timeout | Python waits at most 30 s, then treats the call as an error |
| Errors | Python shows the message, keeps the population parameters, and logs the failure on the session |

## 5. Units and coordinate conventions

| Quantity | Convention |
|---|---|
| Time in a session | `t_ms`, integer milliseconds since session start, monotonic clock |
| Wall-clock time | ISO-8601 UTC with `Z`; local time only in exports and displays |
| Yaw | Degrees; positive when the driver turns their head to **their** left |
| Pitch | Degrees; positive when looking **up** |
| Roll | Degrees; positive when tilting the head towards the right shoulder |
| Gaze ratio | 0 = iris at the inner corner, 1 = at the outer corner (x); 0 = top, 1 = bottom (y) |
| Distances | Normalised by inter-ocular distance (face-size invariant) |
| Probabilities | 0–1, six states summing to 1 |

## 6. Reason codes (events.reason_codes)

| Code | Meaning |
|---|---|
| `EYE_CLOSED_SUSTAINED` | Closure past the R-estimated duration |
| `PERCLOS_HIGH` | PERCLOS contributed strongly to Drowsy |
| `YAWN` | Yawn detected in the window |
| `HEAD_NOD` | Pitch drop pattern |
| `CUSUM_SIGNAL` | EAR CUSUM crossed h |
| `LOOK_AWAY` | Mahalanobis D² above threshold for the minimum duration |
| `PHONE_INTERACTION` | Phone–hand and phone–face/ear interaction |
| `HAND_TO_MOUTH_FOOD` | Food object and hand–mouth proximity |
| `CUP_TO_MOUTH` | Cup/bottle near mouth with head-pitch change |
| `UNCALIBRATED_PERSONAL` | Population parameters used for this participant |

`trigger_json` records the measured values and the thresholds at event entry, for example `{"ear": 0.14, "ear_threshold": 0.21, "closed_ms": 2400, "closure_min_ms": 1200}`.

## 7. IF-4 — Brief CSV export

| Column | Source | Format |
|---|---|---|
| Session_ID | `session_id` | text |
| Timestamp | start time, local | `HH:MM:SS` (OQ-04) |
| Behavior | `behavior`, or `Normal` for Normal intervals (OQ-03) | text, brief labels |
| EAR | `ear_min` (mean EAR for Normal intervals) | 2 decimals |
| Head_Pose | `head_pose` | Forward / Down / Side / Down/Side |
| Confidence | `peak_posterior` | 2 decimals |
| Alert | alert exists | `ON` / `OFF` |
| Timestamp_UTC | `start_utc` | ISO-8601 |

Encoding UTF-8, comma-separated, header row, one row per event or Normal interval, ordered by session and start time.

## 8. IF-5 — Python module interfaces (summary)

Full design in the [SDD](19-software-design-description.md). The key signatures:

```python
# engine/params.py
def load_params(path: Path, personal: dict | None) -> Params | Uncalibrated: ...

# vision/face.py
class FaceTracker:
    def process(self, frame: np.ndarray, t_ms: int) -> FaceObs | None: ...  # None = face not visible

# vision/features.py
class FeatureWindow:
    def push(self, face: FaceObs | None, hands: HandObs | None, objs: ObjObs | None) -> None: ...
    def vector(self, params: Params) -> np.ndarray | None: ...  # emission features, None if invalid

# engine/detectors.py
def emission_probs(x: np.ndarray, model: EmissionModel) -> np.ndarray: ...  # 6 probabilities

# engine/hmm_filter.py
class HmmFilter:
    def step(self, probs: np.ndarray | None) -> np.ndarray: ...  # posterior; None → predict-only

# engine/events.py
class EventSegmenter:
    def update(self, t_ms: int, posterior: np.ndarray, valid: bool) -> list[EventEdge]: ...

# engine/alerts.py
class AlertPolicy:
    def update(self, t_ms: int, open_events: list[OpenEvent]) -> AlertState: ...

# storage/db.py
class Writer:  # owns the single write connection, on its own thread
    def submit(self, record: Record) -> None: ...
```

## 9. IF-6 — R package interface (exported functions, summary)

```r
load_blink(path)                         # list of data frames
brief_export(path)                       # the brief's table
simulate_session(duration_s, ..., seed)  # SIMULATOR
simulate_study(n_participants, ...)      # SIMULATOR
fit_calibration(obs)                     # CALIBRATION: GMM + forward pose + quality
train_models(data, group = "T")          # STAT-MODELS, CONFIDENCE: all population params
export_params(models, path, version)     # IF-1 writer + schema validation
replay_detector(obs, params, variant)    # offline predictions: "fixed" / "personal"
analyse_brief(data)                      # ANALYSIS: every brief analysis
evaluate_trials(trials, predictions)     # ACCURACY metrics + cluster bootstrap
analyse_fatigue(data)                    # FATIGUE-STUDY: H2, H3
power_h1(n_grid, effect, n_sim)          # SIMULATOR
challenge_update(results, prior)         # CHALLENGE
```

Each exported function has roxygen documentation and testthat tests named after the requirement IDs.
