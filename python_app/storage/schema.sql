-- Blink: SQLite schema (Python writes, R reads). Explained table by table in docs/design.md.
-- Conventions: timestamps are ISO-8601 UTC text; t_ms is monotonic milliseconds since session start.
-- Missing measurements are NULL, never 0. No names and no video are stored.

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;   -- lets R and Shiny read while Python writes

CREATE TABLE IF NOT EXISTS participants (
  participant_code TEXT PRIMARY KEY,           -- P01, P02, ... (never a name)
  glasses          INTEGER CHECK (glasses IN (0,1)),
  consent          INTEGER NOT NULL DEFAULT 0 CHECK (consent IN (0,1)),
  notes            TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
  session_id       TEXT PRIMARY KEY,           -- S0001
  participant_code TEXT REFERENCES participants(participant_code),
  session_type     TEXT NOT NULL CHECK (session_type IN
                     ('setup','study','challenge','demo','synthetic')),
  lighting         TEXT,                       -- bright / dim
  camera_angle     TEXT,                       -- center / side
  started_utc      TEXT NOT NULL,
  ended_utc        TEXT,
  valid_seconds    REAL,                       -- time with a visible face (the exposure for rates)
  params_version   TEXT,
  app_version      TEXT
);

-- About 10 rows per second
CREATE TABLE IF NOT EXISTS observations (
  observation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  t_ms             INTEGER NOT NULL,
  setup_step       TEXT,                       -- forward / blink / closed during the set-up, else NULL
  ear_l            REAL, ear_r REAL, ear_avg REAL,
  mar              REAL,
  yaw_deg          REAL, pitch_deg REAL, roll_deg REAL,
  hand_mouth_d     REAL, hand_ear_d REAL,
  obj_class        TEXT, obj_score REAL,
  p_normal REAL, p_drowsy REAL, p_distracted REAL, p_phone REAL, p_eating REAL, p_drinking REAL,
  primary_state    TEXT CHECK (primary_state IN
                     ('Normal','Drowsy','Distracted','Using Phone','Eating','Drinking','Unknown')),
  visibility       REAL,                       -- 0..1
  alert_level      TEXT CHECK (alert_level IN ('OFF','INFO','WARNING','CRITICAL'))
);
CREATE INDEX IF NOT EXISTS idx_obs_session_t ON observations(session_id, t_ms);

-- One row per episode, counted once
CREATE TABLE IF NOT EXISTS events (
  event_id         TEXT PRIMARY KEY,           -- E000042
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  behavior         TEXT NOT NULL CHECK (behavior IN
                     ('Drowsy','Distracted','Using Phone','Eating','Drinking')),
  start_t_ms       INTEGER NOT NULL,
  end_t_ms         INTEGER,                    -- NULL while open
  start_utc        TEXT NOT NULL,
  duration_ms      INTEGER,
  peak_prob        REAL,                       -- highest model probability during the event
  ear_min          REAL,
  head_pose        TEXT,                       -- Forward / Down / Side / Down/Side (brief format)
  reason           TEXT,                       -- the features that pushed the probability up
  alert_level      TEXT NOT NULL DEFAULT 'OFF' CHECK (alert_level IN ('OFF','INFO','WARNING','CRITICAL')),
  alert_acknowledged INTEGER NOT NULL DEFAULT 0 CHECK (alert_acknowledged IN (0,1)),
  sound_played     INTEGER NOT NULL DEFAULT 0 CHECK (sound_played IN (0,1)),
  incomplete       INTEGER NOT NULL DEFAULT 0, -- 1 if the session ended mid-event
  params_version   TEXT
);

-- Ground truth: the prompted behaviour of each acted trial
CREATE TABLE IF NOT EXISTS trials (
  trial_id         TEXT PRIMARY KEY,
  session_id       TEXT NOT NULL REFERENCES sessions(session_id),
  instructed       TEXT NOT NULL CHECK (instructed IN
                     ('Normal','Drowsy','Distracted','Using Phone','Eating','Drinking')),
  lighting         TEXT,
  start_t_ms       INTEGER NOT NULL,
  end_t_ms         INTEGER NOT NULL,
  order_index      INTEGER,
  excluded         INTEGER NOT NULL DEFAULT 0 CHECK (excluded IN (0,1)),  -- operator: not acted properly
  note             TEXT
);

CREATE TABLE IF NOT EXISTS kss (
  session_id TEXT REFERENCES sessions(session_id),
  t_min      REAL NOT NULL,
  score      INTEGER CHECK (score BETWEEN 1 AND 9)
);

-- Written by R (r/blinkstats/inst/scripts/calibrate.R) after the 30-second set-up
CREATE TABLE IF NOT EXISTS calibrations (
  calibration_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  participant_code TEXT REFERENCES participants(participant_code),
  session_id       TEXT REFERENCES sessions(session_id),
  created_utc      TEXT NOT NULL,
  ear_threshold    REAL, ear_open_mu REAL, ear_open_sd REAL,
  yaw_mu           REAL, yaw_sd REAL, pitch_mu REAL, pitch_sd REAL,
  quality          TEXT NOT NULL CHECK (quality IN ('accepted','insufficient')),
  params_version   TEXT
);

-- Professor Challenge Mode: one row per try
CREATE TABLE IF NOT EXISTS challenge (
  try_id           INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id       TEXT REFERENCES sessions(session_id),
  t_ms             INTEGER NOT NULL,
  instructed       TEXT NOT NULL,
  predicted        TEXT NOT NULL
);

-- The university's 7-column format, exported directly
CREATE VIEW IF NOT EXISTS brief_export AS
SELECT e.session_id                                         AS Session_ID,
       e.start_utc                                          AS Timestamp,
       e.behavior                                           AS Behavior,
       e.ear_min                                            AS EAR,
       e.head_pose                                          AS Head_Pose,
       e.peak_prob                                          AS Confidence,
       CASE WHEN e.alert_level <> 'OFF' THEN 'ON' ELSE 'OFF' END AS Alert
FROM events e
ORDER BY e.session_id, e.start_t_ms;
