# Generate an independent, explicitly simulated study plus simulated outside inputs.
pkgload::load_all("r/blinkstats", quiet = TRUE)
dir <- script_args(list(dir = "data/demo"))$dir
dir.create(dir, recursive = TRUE, showWarnings = FALSE)
db <- file.path(dir, "study.sqlite")
if (file.exists(db)) stop("A demo database already exists. Use a new --dir.", call. = FALSE)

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
DBI::dbWithTransaction(con, {
  for (i in seq_len(nrow(d$sessions))) {
    id <- d$sessions$session_id[i]
    s <- d$observations[d$observations$session_id == id & is.na(d$observations$setup_step), ]
    state <- ifelse(s$visibility > 0, s$primary_state, "Unknown")
    events <- episodes_from_states(state, s$t_ms, id)
    if (nrow(events)) {
      events$event_id <- sprintf("%s-E%03d", id, seq_len(nrow(events)))
      origin <- as.POSIXct(d$sessions$started_utc[i], "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
      events$start_utc <- format(origin + events$start_t_ms / 1000, "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
      events$peak_prob <- seq(.65, .95, length.out = nrow(events))
      events$params_version <- "simulated"
      events$alert_level <- "INFO"
      DBI::dbAppendTable(con, "events", events)
    }

    start <- max(d$trials$end_t_ms[d$trials$session_id == id])
    interval <- settings$timing$kss_every_ms
    set.seed(100L + i)
    # Planted within-person association for checking the H2 display.
    hz <- settings$timing$observation_hz
    n_per_interval <- round(interval * hz / 1000)
    sample_index <- seq_len(3L * n_per_interval)
    chance <- rep(c(.06, .17, .31) + i / 100, each = n_per_interval)
    closed <- stats::runif(length(sample_index)) < chance
    DBI::dbAppendTable(con, "observations", data.frame(
      session_id = id, t_ms = start + round(sample_index * 1000 / hz), visibility = 1,
      ear_avg = ifelse(closed, .13, .32), primary_state = ifelse(closed, "Drowsy", "Normal"),
      alert_level = "OFF"))
    DBI::dbAppendTable(con, "kss", data.frame(
      session_id = id, t_min = (start + (0:3) * interval) / 60000,
      score = c(2, 3, 4 + i %% 2, 6) + i %% 3))
    DBI::dbExecute(con, "UPDATE sessions SET valid_seconds = valid_seconds + ? WHERE session_id = ?",
                   params = list(length(sample_index) / hz, id))
  }
})
DBI::dbDisconnect(con)
