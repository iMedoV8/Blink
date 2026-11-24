# Database Design: ERD & Data Dictionary

| | |
|---|---|
| Document ID | BLK-DOC-20 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Statistics lead |
| Related | [schema.sql](../../python_app/storage/schema.sql), [ICD](22-interface-control-document.md) §3, [SRS](../03-requirements/13-software-requirements-specification.md) EVENT-LOG, [DMP](../05-research/29-data-management-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | ERD and dictionary of schema v1 as committed; proposed v2 changes listed for the team (OQ-17) |

---

## 1. Purpose and scope

This document describes the database that Blink Live writes and `blinkstats` reads: one SQLite file, `data/blink.sqlite`, never committed to Git (D-005, RULES §3). It has three levels:
- **conceptual:** what is stored and how the entities relate
- **logical:** the tables and keys
- **physical:** the columns, types, units, NULL meanings and constraints

It also lists the **gaps** between schema v1 and the SRS, with proposed changes.

**Conventions (all tables):**
- Wall-clock times are ISO-8601 UTC text (`started_utc`). Durations and positions in a session use `t_ms`, monotonic milliseconds since session start.
- Missing measurements are `NULL`, never 0. `NULL` means "not observable", not "zero".
- Probabilities are calibrated (CONFIDENCE) unless the column name says `raw`.
- No names, faces or video. Participants appear only as codes (`P01`).
- WAL mode lets R and Shiny read while Python writes.

## 2. Conceptual model

```mermaid
flowchart LR
  PART[Participant] -->|takes part in| SESS[Session]
  PART -->|has| CAL[Calibration]
  SESS -->|samples| OBS[Observation]
  SESS -->|contains| EVT[Event]
  EVT -->|may raise| ALR[Alert]
  SESS -->|contains| TRI[Trial]
  TRI -->|is predicted by| PRED[Prediction]
  SESS -->|records| KSS[KSS rating]
  SESS -->|records| PVT[PVT response]
```

## 3. Logical ERD (schema v1, as committed)

```mermaid
erDiagram
    participants ||--o{ sessions : "takes part in"
    participants ||--o{ calibrations : "has"
    sessions ||--o{ observations : "samples"
    sessions ||--o{ events : "contains"
    events ||--o{ alerts : "raises"
    sessions ||--o{ trials : "contains"
    trials ||--o{ predictions : "predicted by"
    sessions ||--o{ kss : "records"
    sessions ||--o{ pvt : "records"

    participants {
        TEXT participant_code PK "P01, P02, ..."
        TEXT study_group "T, E or demo"
        INTEGER glasses "0 or 1"
        INTEGER consent "0 or 1, NOT NULL"
        TEXT notes
    }
    sessions {
        TEXT session_id PK "S0001"
        TEXT participant_code FK
        TEXT session_type "calibration, training, staged, fatigue, challenge, demo, synthetic"
        TEXT lighting "bright or dim"
        TEXT camera_angle "center or side"
        TEXT started_utc "NOT NULL"
        TEXT ended_utc
        REAL valid_seconds
        TEXT params_version
        TEXT app_version
    }
    observations {
        INTEGER observation_id PK
        TEXT session_id FK "NOT NULL"
        INTEGER t_ms "NOT NULL"
        REAL ear_l
        REAL ear_r
        REAL ear_avg
        REAL mar
        REAL yaw_deg
        REAL pitch_deg
        REAL roll_deg
        REAL gaze_x
        REAL gaze_y
        REAL hand_mouth_d
        REAL hand_ear_d
        TEXT obj_class
        REAL obj_score
        REAL obj_mouth_d
        REAL p_normal
        REAL p_drowsy
        REAL p_distracted
        REAL p_phone
        REAL p_eating
        REAL p_drinking
        TEXT primary_state "six labels or Unknown"
        REAL visibility "0..1"
        TEXT alert_level "OFF, INFO, WARNING, CRITICAL"
    }
    events {
        TEXT event_id PK "E000042"
        TEXT session_id FK "NOT NULL"
        TEXT behavior "five risky labels"
        INTEGER start_t_ms "NOT NULL"
        INTEGER end_t_ms
        TEXT start_utc "NOT NULL"
        INTEGER duration_ms
        REAL peak_posterior
        REAL ear_min
        REAL yaw_max_deg
        TEXT head_pose
        TEXT reason_codes
        TEXT trigger_json
        INTEGER incomplete "0 or 1"
        TEXT params_version
    }
    alerts {
        INTEGER alert_id PK
        TEXT event_id FK
        TEXT severity "INFO, WARNING, CRITICAL"
        INTEGER on_t_ms "NOT NULL"
        INTEGER off_t_ms
        INTEGER acknowledged_t_ms
        INTEGER sound_played "0 or 1"
    }
    trials {
        TEXT trial_id PK
        TEXT session_id FK "NOT NULL"
        TEXT instructed "NOT NULL"
        TEXT label_a
        TEXT label_b
        TEXT true_label
        INTEGER start_t_ms "NOT NULL"
        INTEGER end_t_ms "NOT NULL"
        INTEGER order_index
    }
    predictions {
        TEXT trial_id PK, FK
        TEXT detector PK "fixed, personal, ..."
        TEXT predicted_label
        REAL score
        INTEGER latency_ms
        TEXT params_version
    }
    kss {
        TEXT session_id FK
        REAL t_min "NOT NULL"
        INTEGER score "1..9"
    }
    pvt {
        TEXT session_id FK
        TEXT phase "pre or post"
        INTEGER trial
        REAL reaction_ms "NULL for false start"
        INTEGER false_start
    }
    calibrations {
        INTEGER calibration_id PK
        TEXT participant_code FK
        TEXT created_utc "NOT NULL"
        INTEGER valid_n
        TEXT params_json "NOT NULL"
        TEXT quality "accepted or insufficient"
        TEXT params_version
    }
```

**View `brief_export`:** the brief's 7 columns from `events`, with `Alert = ON` when an alert exists for the event.

## 4. Physical design: data dictionary

**Writer** says which component writes the column, as the ownership contract ([ICD](22-interface-control-document.md) §3). Py = Blink Live; R = `blinkstats`.

### 4.1 `participants`

| Column | Type | Unit / values | NULL means | Writer | Notes |
|---|---|---|---|---|---|
| participant_code | TEXT PK | `P` + 2 digits | — | Py (operator) | Pseudonym; the key linking it to a person is kept on paper, outside the database |
| study_group | TEXT | `T`, `E`, `demo` | Not yet assigned | Py | CHECK constraint |
| glasses | INTEGER | 0/1 | Not recorded | Py | Observational factor for H4 |
| consent | INTEGER NOT NULL | 0/1, default 0 | — | Py | Sessions should not start with 0 (proposed trigger, §6) |
| notes | TEXT | Free text | None | Py | Must not contain identifying information |

### 4.2 `sessions`

| Column | Type | Unit / values | NULL means | Writer | Notes |
|---|---|---|---|---|---|
| session_id | TEXT PK | `S` + 4 digits | — | Py | |
| participant_code | TEXT FK | | Demo or synthetic session | Py | |
| session_type | TEXT NOT NULL | calibration, training, staged, fatigue, challenge, demo, synthetic | — | Py | CHECK |
| lighting | TEXT | bright, dim | Not a study session | Py | CONDITIONS condition |
| camera_angle | TEXT | center, side | Not a study session | Py | CONDITIONS condition |
| started_utc | TEXT NOT NULL | ISO-8601 UTC | — | Py | |
| ended_utc | TEXT | ISO-8601 UTC | Still running or crashed | Py | Recovery sets it on restart |
| valid_seconds | REAL | s | Session not closed | Py | Exposure for rates (per valid hour) |
| params_version | TEXT | e.g. `v1`, `UNCALIBRATED` | — (should not be NULL) | Py | STAT-MODELS-3, EVENT-LOG-5 |
| app_version | TEXT | semver | — | Py | CM Plan |

### 4.3 `observations` (~10 Hz)

| Column | Type | Unit / range | NULL means | Writer | Requirement |
|---|---|---|---|---|---|
| observation_id | INTEGER PK | auto | — | Py | |
| session_id | TEXT FK NOT NULL | | — | Py | |
| t_ms | INTEGER NOT NULL | ms since session start, monotonic | — | Py | MONITORING-3 |
| ear_l, ear_r | REAL | dimensionless, ~0–0.5 | Eye not visible | Py | DROWSINESS-1 |
| ear_avg | REAL | mean of available eyes | Neither eye visible | Py | DROWSINESS-1 |
| mar | REAL | dimensionless | Mouth not visible | Py | DROWSINESS-6 |
| yaw_deg, pitch_deg, roll_deg | REAL | degrees; yaw + = left, pitch + = up (ICD §5) | Face not visible | Py | DISTRACTION-1 |
| gaze_x, gaze_y | REAL | 0–1 iris position in eye opening | Iris not visible | Py | DISTRACTION-2 |
| hand_mouth_d | REAL | distance / face width | No hand visible | Py | EATING-1 |
| hand_ear_d | REAL | distance / face width | No hand visible | Py | PHONE-2 |
| obj_class | TEXT | COCO class name of the most relevant object | No object detected | Py | PHONE, EATING, DRINKING |
| obj_score | REAL | 0–1 detector score (raw) | No object | Py | |
| obj_mouth_d | REAL | distance / face width | No object | Py | DRINKING-1 |
| p_normal … p_drinking | REAL | 0–1, sum = 1 | Face not visible (state Unknown) | Py | CLASSIFY-1, CONFIDENCE |
| primary_state | TEXT | six labels or `Unknown` | — | Py | CLASSIFY-2, CLASSIFY-3 |
| visibility | REAL | 0–1 landmark quality | — | Py | |
| alert_level | TEXT | OFF/INFO/WARNING/CRITICAL | — | Py | SCREEN-WARNING |

Index: `(session_id, t_ms)`.

### 4.4 `events`

| Column | Type | Unit / values | NULL means | Writer | Requirement |
|---|---|---|---|---|---|
| event_id | TEXT PK | `E` + 6 digits | — | Py | |
| session_id | TEXT FK NOT NULL | | — | Py | |
| behavior | TEXT NOT NULL | Drowsy, Distracted, Using Phone, Eating, Drinking | — | Py | CLASSIFY-4, EVENT-LOG-7 |
| start_t_ms | INTEGER NOT NULL | ms | — | Py | |
| end_t_ms | INTEGER | ms | Event still open | Py | |
| start_utc | TEXT NOT NULL | ISO-8601 UTC | — | Py | Brief Timestamp |
| duration_ms | INTEGER | ms = end − start | Event open | Py | ANALYSIS-2 |
| peak_posterior | REAL | 0–1 calibrated | — | Py | Brief Confidence |
| ear_min | REAL | min EAR during event | No eye data | Py | Brief EAR |
| yaw_max_deg | REAL | max abs yaw | No pose data | Py | |
| head_pose | TEXT | Forward, Down, Side, Down/Side (proposed CHECK) | No pose data | Py | Brief Head_Pose, DISTRACTION-5 |
| reason_codes | TEXT | e.g. `EYE_CLOSED_SUSTAINED` (ICD §6) | — | Py | BLACK-BOX-2 |
| trigger_json | TEXT | JSON: values vs thresholds at entry | — | Py | BLACK-BOX-2 |
| incomplete | INTEGER NOT NULL | 0/1 | — | Py | CLASSIFY-5 |
| params_version | TEXT | | — | Py | EVENT-LOG-5 |

### 4.5 `alerts`

| Column | Type | Unit / values | NULL means | Writer |
|---|---|---|---|---|
| alert_id | INTEGER PK | auto | — | Py |
| event_id | TEXT FK | | — | Py |
| severity | TEXT | INFO/WARNING/CRITICAL | — | Py |
| on_t_ms | INTEGER NOT NULL | ms | — | Py |
| off_t_ms | INTEGER | ms | Still on | Py |
| acknowledged_t_ms | INTEGER | ms | Not acknowledged | Py |
| sound_played | INTEGER | 0/1 | — | Py |

### 4.6 `trials`, `predictions`

| Table.column | Type | Values | NULL means | Writer |
|---|---|---|---|---|
| trials.trial_id | TEXT PK | `T` + session + index | — | Py |
| trials.session_id | TEXT FK NOT NULL | | — | Py |
| trials.instructed | TEXT NOT NULL | six labels | — | Py (Study Runner) |
| trials.label_a / label_b | TEXT | six labels or Unknown | Not yet annotated | Py (annotation form) |
| trials.true_label | TEXT | adjudicated label | Not adjudicated | Py (annotation form) |
| trials.start_t_ms / end_t_ms | INTEGER NOT NULL | ms | — | Py |
| trials.order_index | INTEGER | position in Latin square | — | Py |
| predictions.trial_id + detector | PK | detector = `fixed`, `personal`, `live` | — | R (offline replay) / Py (`live`) |
| predictions.predicted_label | TEXT | six labels or Unknown | — | R / Py |
| predictions.score | REAL | 0–1 | — | R / Py |
| predictions.latency_ms | INTEGER | ms from trial start to first detection | Never detected | R / Py |
| predictions.params_version | TEXT | | — | R / Py |

### 4.7 `kss`, `pvt`, `calibrations`

| Table.column | Type | Values | NULL means | Writer |
|---|---|---|---|---|
| kss.session_id | TEXT FK | | — | Py |
| kss.t_min | REAL NOT NULL | minutes since block start | — | Py |
| kss.score | INTEGER | 1–9 (CHECK) | Participant declined | Py |
| pvt.session_id | TEXT FK | | — | Py |
| pvt.phase | TEXT | pre/post | — | Py |
| pvt.trial | INTEGER | stimulus number | — | Py |
| pvt.reaction_ms | REAL | ms | False start or no response | Py |
| pvt.false_start | INTEGER | 0/1 | — | Py |
| calibrations.calibration_id | INTEGER PK | auto | — | R |
| calibrations.participant_code | TEXT FK | | — | R |
| calibrations.created_utc | TEXT NOT NULL | ISO-8601 | — | R |
| calibrations.valid_n | INTEGER | valid samples used | — | R |
| calibrations.params_json | TEXT NOT NULL | personal params (ICD §2.3) | — | R |
| calibrations.quality | TEXT | accepted/insufficient | — | R |
| calibrations.params_version | TEXT | population params version used | — | R |

## 5. Gaps between schema v1 and the SRS (proposed schema v2)

Found while writing this document; listed as **OQ-17** for the team. None is applied until agreed. Each would be a migration (CM Plan §4).

| # | Gap | Requirement | Proposed change |
|---|---|---|---|
| G1 | No record of the schema version | CM Plan | `meta(key TEXT PK, value TEXT)` with `schema_version` |
| G2 | Blinks and yawns last 100–400 ms; 10 Hz observations are too coarse to measure their duration | DROWSINESS-2, DROWSINESS-6 | `micro_events(session_id, kind CHECK IN ('blink','yawn','nod'), start_t_ms, duration_ms, magnitude)`, written at frame rate |
| G3 | "All active state flags shall be stored" has no column | CLASSIFY-3 | `observations.state_flags TEXT` (comma-separated active states) |
| G4 | PERCLOS is computed live but not stored | DROWSINESS-3, BLACK-BOX-1 | `observations.perclos REAL` |
| G5 | Phone–hand overlap and hand–face distance are not stored | PHONE-2 | `observations.hand_obj_iou REAL`, `observations.hand_face_d REAL` |
| G6 | The calibration used by a session is not recorded | CALIBRATION-3, EVENT-LOG-5 | `sessions.calibration_id INTEGER FK` |
| G7 | Video consent per session is not recorded | C-05, RULES §3 | `sessions.video_consent INTEGER NOT NULL DEFAULT 0` |
| G8 | Operator notes on deviating trials have nowhere to go | UC-03 3a | `trials.operator_note TEXT` |
| G9 | `head_pose` values are unconstrained | DISTRACTION-5 | CHECK IN ('Forward','Down','Side','Down/Side') |
| G10 | `brief_export` has no Normal intervals and uses UTC | EVENT-LOG-3, OQ-03, OQ-04 | Rebuild the view: union of events and Normal gaps; local `HH:MM:SS` + `Timestamp_UTC` |
| G11 | `kss` and `pvt` have no primary key | Integrity | `PRIMARY KEY (session_id, t_min)` and `(session_id, phase, trial)` |
| G12 | Nothing stops a session for a participant without consent | RULES §3 | Trigger: refuse `sessions` insert when the participant's `consent = 0` (except `demo`/`synthetic`) |
| G13 | Fatigue-block video segment and the KSS prompt time are implicit | FATIGUE-STUDY | `sessions.block_label TEXT` (pre-PVT, staged, fatigue, post-PVT) if one session covers several blocks |

## 6. Integrity, performance and retention

- **Foreign keys** are on (`PRAGMA foreign_keys = ON`). **CHECK** constraints enforce label vocabularies (EVENT-LOG-7).
- **Write pattern:** observations are written in batches (e.g. every 0.5 s) by a writer thread, so database work never blocks the live window (EVENT-LOG-6).
- **Read pattern:** R and Shiny read through read-only connections; WAL mode allows this during writes (spike S3).
- **Size estimate:** 10 rows/s × 3,600 s ≈ 36,000 observation rows per hour; at about 200 bytes per row ≈ 7 MB per hour. The whole study is expected to stay well under 1 GB.
- **Retention:** per the [DMP](../05-research/29-data-management-plan.md). The database is deleted at project end; an anonymised export (no free-text notes) is kept for reproducibility.

## 7. Normalisation notes

The schema is in third normal form except for deliberate denormalisations:
- `observations.ear_avg` (derivable from `ear_l`, `ear_r`), kept for query speed and to record which eyes were available.
- `events.duration_ms` (derivable from start and end), kept so the brief's analyses read one column.
- `trigger_json` and `params_json` store structured snapshots as JSON text on purpose: they are evidence ("what the thresholds were at that moment") and must not change if later tables change.
