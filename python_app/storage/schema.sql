-- SENTINEL AI: SQLite schema (Python writes, R reads)
-- Conventions: timestamps are ISO-8601 UTC text; t_ms is monotonic elapsed ms since session start.
-- Missing measurements are NULL, never 0. No names or raw video are stored.

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;   -- lets R/Shiny read while Python writes

CREATE TABLE IF NOT EXISTS participants (
  participant_code TEXT PRIMARY KEY,           -- P01, P02, ...
  study_group      TEXT CHECK (study_group IN ('T','E','demo')),  -- training / evaluation / demo
  glasses          INTEGER CHECK (glasses IN (0,1)),
  consent          INTEGER NOT NULL DEFAULT 0 CHECK (consent IN (0,1)),
  notes            TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
  session_id       TEXT PRIMARY KEY,           -- S0001
  participant_code TEXT REFERENCES participants(participant_code),
  session_type     TEXT NOT NULL CHECK (session_type IN
                     ('calibration','training','staged','fatigue','challenge','demo','synthetic')),
  lighting         TEXT,                       -- bright / dim
  camera_angle     TEXT,                       -- center / side
  started_utc      TEXT NOT NULL,
  ended_utc        TEXT,
  valid_seconds    REAL,                       -- time with a visible face (exposure for rates)
  params_version   TEXT,
  app_version      TEXT
);

-- Rate-limited time series (~10 Hz)
CREATE TABLE IF NOT EXISTS observations (
  observation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  t_ms             INTEGER NOT NULL,
  ear_l            REAL, ear_r REAL, ear_avg REAL,
  mar              REAL,
  yaw_deg          REAL, pitch_deg REAL, roll_deg REAL,
  gaze_x           REAL, gaze_y REAL,
  hand_mouth_d     REAL, hand_ear_d REAL,
  obj_class        TEXT, obj_score REAL, obj_mouth_d REAL,
  p_normal REAL, p_drowsy REAL, p_distracted REAL, p_phone REAL, p_eating REAL, p_drinking REAL,
  primary_state    TEXT CHECK (primary_state IN
                     ('Normal','Drowsy','Distracted','Using Phone','Eating','Drinking','Unknown')),
  visibility       REAL,                       -- 0..1 landmark quality
  alert_level      TEXT CHECK (alert_level IN ('OFF','INFO','WARNING','CRITICAL'))
);
CREATE INDEX IF NOT EXISTS idx_obs_session_t ON observations(session_id, t_ms);

-- Distinct episodes, counted once
CREATE TABLE IF NOT EXISTS events (
  event_id         TEXT PRIMARY KEY,           -- E000042
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  behavior         TEXT NOT NULL CHECK (behavior IN
                     ('Drowsy','Distracted','Using Phone','Eating','Drinking')),
  start_t_ms       INTEGER NOT NULL,
  end_t_ms         INTEGER,                    -- NULL while open
  start_utc        TEXT NOT NULL,
  duration_ms      INTEGER,
  peak_posterior   REAL,
  ear_min          REAL, yaw_max_deg REAL,
  head_pose        TEXT,                       -- Forward / Down / Side / Down/Side (brief format)
  reason_codes     TEXT,                       -- e.g. EYE_CLOSED_SUSTAINED
  trigger_json     TEXT,                       -- values vs thresholds at the trigger time
  incomplete       INTEGER NOT NULL DEFAULT 0, -- 1 if the session ended mid-event
  params_version   TEXT
);

CREATE TABLE IF NOT EXISTS alerts (
  alert_id         INTEGER PRIMARY KEY AUTOINCREMENT,
  event_id         TEXT REFERENCES events(event_id),
  severity         TEXT CHECK (severity IN ('INFO','WARNING','CRITICAL')),
  on_t_ms          INTEGER NOT NULL,
  off_t_ms         INTEGER,
  acknowledged_t_ms INTEGER,
  sound_played     INTEGER CHECK (sound_played IN (0,1))
);

-- Ground truth: human labels, kept separate from predictions
CREATE TABLE IF NOT EXISTS trials (
  trial_id         TEXT PRIMARY KEY,
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  instructed       TEXT NOT NULL,
  label_a          TEXT,                       -- annotator A
  label_b          TEXT,                       -- annotator B
  true_label       TEXT,                       -- adjudicated
  start_t_ms       INTEGER NOT NULL,
  end_t_ms         INTEGER NOT NULL,
  order_index      INTEGER                     -- position in the Latin-square order
);

CREATE TABLE IF NOT EXISTS predictions (
  trial_id         TEXT REFERENCES trials(trial_id),
  detector         TEXT NOT NULL,              -- fixed / personal / ...
  predicted_label  TEXT,
  score            REAL,
  latency_ms       INTEGER,
  params_version   TEXT,
  PRIMARY KEY (trial_id, detector)
);

CREATE TABLE IF NOT EXISTS kss (
  session_id TEXT REFERENCES sessions(session_id),
  t_min      REAL NOT NULL,
  score      INTEGER CHECK (score BETWEEN 1 AND 9)
);

CREATE TABLE IF NOT EXISTS pvt (
  session_id   TEXT REFERENCES sessions(session_id),
  phase        TEXT CHECK (phase IN ('pre','post')),
  trial        INTEGER,
  reaction_ms  REAL,                           -- NULL for a false start
  false_start  INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS calibrations (
  calibration_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  participant_code TEXT REFERENCES participants(participant_code),
  created_utc      TEXT NOT NULL,
  valid_n          INTEGER,
  params_json      TEXT NOT NULL,              -- GMM mu/sigma/pi, threshold, pose mean/cov (written by R)
  quality          TEXT,                       -- accepted / insufficient
  params_version   TEXT
);

-- The university's 7-column format, exported directly
CREATE VIEW IF NOT EXISTS brief_export AS
SELECT e.session_id                                     AS Session_ID,
       e.start_utc                                      AS Timestamp,
       e.behavior                                       AS Behavior,
       e.ear_min                                        AS EAR,
       e.head_pose                                      AS Head_Pose,
       e.peak_posterior                                 AS Confidence,
       CASE WHEN EXISTS (SELECT 1 FROM alerts a WHERE a.event_id = e.event_id)
            THEN 'ON' ELSE 'OFF' END                    AS Alert
FROM events e
ORDER BY e.session_id, e.start_t_ms;
