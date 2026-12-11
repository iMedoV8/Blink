# Generate an independent, explicitly simulated study plus simulated outside inputs.
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(dir = "data/demo", reuse = "false"))
dir <- args$dir
dir.create(dir, recursive = TRUE, showWarnings = FALSE)
db <- file.path(dir, "study.sqlite")
if (file.exists(db)) {
  if (identical(args$reuse, "true") && all(file.exists(file.path(dir, c("dmd.csv", "uta.csv"))))) {
    con <- blink_connect(db)
    sessions <- DBI::dbReadTable(con, "sessions")
    DBI::dbDisconnect(con)
    if (nrow(sessions) > 0 && all(sessions$params_version %in% "simulated") &&
        all(sessions$session_type %in% "study")) {
      cat("Reusing simulated demo inputs in", dir, "\n")
      quit(save = "no", status = 0L)
    }
  }
  stop("A demo database already exists. Use a new --dir.", call. = FALSE)
}

settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
settings$trials$duration_ms <- 4000
settings$trials$rest_ms <- 2000
settings$trials$normal_block_ms <- 10000
write_sim_study_db(db, n_people = 6, seed = 42, settings = settings, trial_scale = .5)
write_sim_outside(file.path(dir, "dmd.csv"), "DMD",
                  c(Normal = "safe_drive", Drowsy = "eyes_closed",
                    `Using Phone` = "texting_right", Drinking = "drinking"))
write_sim_outside(file.path(dir, "uta.csv"), "UTA", c(Normal = "0", Drowsy = "10",
                                                     Normal = "0", Drowsy = "10"))

con <- DBI::dbConnect(RSQLite::SQLite(), db)
d <- load_blink(db)
model <- jsonlite::fromJSON("models/params_v0.json")
invisible(DBI::dbWithTransaction(con, {
  for (i in seq_len(nrow(d$sessions))) {
    id <- d$sessions$session_id[i]
    me <- setup_values(d$calibrations, id, model$population)
    start <- max(d$trials$end_t_ms[d$trials$session_id == id])
    interval <- settings$timing$kss_every_ms
    # Planted within-person association for checking the H2 display.
    hz <- settings$timing$observation_hz
    n_per_interval <- round(interval * hz / 1000)
    sim <- sim_params()
    sim$hz <- hz
    sim$ear_open_mu <- me$ear_open_mu
    sim$ear_open_between_sd <- 0
    sim$pose_between_sd <- 0
    drive <- simulate_session(session_id = id, duration_s = n_per_interval * 3 / hz,
                              params = sim, seed = 100L + i,
                              states = rep("Normal", 3L * n_per_interval))$observations
    drive$yaw_deg <- drive$yaw_deg + me$yaw_mu
    drive$pitch_deg <- drive$pitch_deg + me$pitch_mu
    # Plant increasingly long eye closures to give H2 a known direction.
    bouts_per_interval <- 30L
    stride <- n_per_interval / bouts_per_interval
    for (j in seq_len(3L * bouts_per_interval)) {
      onset <- as.integer((j - 1) * stride + sample.int(as.integer(stride / 2), 1))
      period <- ceiling(j / bouts_per_interval)
      length_frames <- round((c(.35, .70, 1.05)[period] + i / 100) * hz)
      bout <- seq.int(onset, onset + length_frames - 1L)
      drive[bout[drive$visibility[bout] > 0], c("ear_avg", "ear_l", "ear_r")] <- .13
    }
    drive$t_ms <- start + drive$t_ms + 1000 / hz
    write_sim_replay(con, drive, d$sessions$started_utc[i], model, me, event_tag = "-drive")
    DBI::dbAppendTable(con, "kss", data.frame(
      session_id = id, t_min = (start + (0:3) * interval) / 60000,
      score = c(2, 3, 4 + i %% 2, 6) + i %% 3))
    DBI::dbExecute(con, "UPDATE sessions SET valid_seconds = valid_seconds + ? WHERE session_id = ?",
                   params = list(sum(drive$visibility > 0) / hz, id))
  }
}))
DBI::dbDisconnect(con)
