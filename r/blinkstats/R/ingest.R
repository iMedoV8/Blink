# Read Blink data from the SQLite database written by the Python app.

#' Open the Blink database (read-only)
#' @export
blink_connect <- function(path = "data/blink.sqlite") {
  stopifnot(requireNamespace("DBI", quietly = TRUE), requireNamespace("RSQLite", quietly = TRUE))
  DBI::dbConnect(RSQLite::SQLite(), path, flags = RSQLite::SQLITE_RO)
}

#' Load the core tables into a named list of data frames
#' @export
load_blink <- function(path = "data/blink.sqlite") {
  con <- blink_connect(path)
  on.exit(DBI::dbDisconnect(con))
  tabs <- c("participants", "sessions", "observations", "events",
            "trials", "kss", "calibrations", "challenge")
  stats::setNames(lapply(tabs, function(t) DBI::dbReadTable(con, t)), tabs)
}

#' The university's 7-column export (Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert)
#' @export
brief_export <- function(path = "data/blink.sqlite") {
  con <- blink_connect(path)
  on.exit(DBI::dbDisconnect(con))
  DBI::dbGetQuery(con, "SELECT * FROM brief_export")
}

#' Hours with a visible face per session: the exposure for every rate
#' @export
valid_hours <- function(sessions) {
  stats::setNames(sessions$valid_seconds / 3600, sessions$session_id)
}

#' An empty Blink database from the same schema.sql the Python app uses (returns a connection)
create_blink_db <- function(path, schema = "python_app/storage/schema.sql") {
  if (file.exists(path)) file.remove(path)
  con <- DBI::dbConnect(RSQLite::SQLite(), path)
  sql <- gsub("--[^\n]*", "", paste(readLines(schema), collapse = "\n"))   # drop the comments
  for (statement in strsplit(sql, ";")[[1]]) {
    if (nzchar(trimws(statement)) && !grepl("^\\s*PRAGMA", statement)) {
      DBI::dbExecute(con, statement)
    }
  }
  con
}

#' Write a simulate_study() result into a real database file (for tests and the dashboard)
#' @export
write_sim_db <- function(sim, path, schema = "python_app/storage/schema.sql") {
  con <- create_blink_db(path, schema)
  on.exit(DBI::dbDisconnect(con))
  obs <- sim$observations
  ids <- unique(obs$session_id)
  codes <- sub("-S01$", "", ids)
  step_s <- (obs$t_ms[2] - obs$t_ms[1]) / 1000
  DBI::dbAppendTable(con, "participants", data.frame(participant_code = codes, consent = 1L))
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = ids, participant_code = codes, session_type = "synthetic",
    lighting = rep_len(c("bright", "dim"), length(ids)), started_utc = "2027-01-01T09:00:00Z",
    valid_seconds = vapply(ids, function(s) sum(obs$visibility[obs$session_id == s] > 0) * step_s,
                           numeric(1), USE.NAMES = FALSE),
    params_version = "simulated"))
  obs$primary_state <- obs$true_state      # stand-in: the simulator's truth plays the model's answer
  obs$alert_level <- "OFF"
  obs$true_state <- NULL
  DBI::dbAppendTable(con, "observations", obs)
  ev <- sim$events
  ev$event_id <- sprintf("%s-E%04d", ev$session_id,
                         stats::ave(seq_len(nrow(ev)), ev$session_id, FUN = seq_along))
  ev$start_utc <- format(as.POSIXct("2027-01-01 09:00:00", tz = "UTC") + ev$start_t_ms / 1000,
                         "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
  ev$peak_prob <- stats::runif(nrow(ev), 0.6, 1)   # stand-in until a model runs on these data
  ev$params_version <- rep("simulated", nrow(ev))
  DBI::dbAppendTable(con, "events", ev)
  invisible(path)
}

#' Write a simulated study with the actual set-up and trial order to a Blink database
#' @export
write_sim_study_db <- function(path, n_people = 6, seed = 1,
                               settings = yaml::read_yaml("r/blinkstats/inst/config/settings.yml"),
                               trial_scale = 1) {
  stopifnot(length(trial_scale) == 1L, is.finite(trial_scale), trial_scale > 0)
  params <- sim_params()
  params$hz <- settings$timing$observation_hz
  closed_params <- params
  closed_params$drowsy_closure_prob <- 1
  frames <- function(ms) round(ms * trial_scale * params$hz / 1000)
  to_ms <- function(n) as.integer(round(n * 1000 / params$hz))
  setup_steps <- c("forward", "blink", "closed")
  setup_n <- frames(unlist(settings$timing$setup_ms[setup_steps]))
  setup <- rep(setup_steps, setup_n)
  setup_states <- rep(c("Normal", "Normal", "Drowsy"), setup_n)
  closed <- setup == "closed"
  ear_columns <- c("ear_l", "ear_r", "ear_avg")
  started <- "2027-01-01T09:00:00Z"
  people <- seq_len(n_people)
  orders <- lapply(people, make_order, settings = settings, seed = seed)
  set.seed(seed)

  con <- create_blink_db(path)
  on.exit(DBI::dbDisconnect(con))
  DBI::dbWithTransaction(con, {
    for (k in people) {
      code <- sprintf("P%02d", k)
      session <- paste0("S-", code)
      order <- orders[[k]]
      trial_n <- frames(order$duration_ms)
      rest_n <- frames(order$rest_ms)
      rest_n[length(rest_n)] <- 0L
      start <- sum(setup_n) + c(0, head(cumsum(trial_n + rest_n), -1))
      end <- start + trial_n
      trials_and_rests <- rep(as.vector(rbind(order$instructed, "Normal")),
                             as.vector(rbind(trial_n, rest_n)))
      obs <- simulate_session(participant = code, session_id = session, params = params,
                              states = c(setup_states, trials_and_rests))$observations
      # Use the simulator's closed-eye emissions for every frame of the closed step.
      if (any(closed)) {
        closed_obs <- simulate_session(params = closed_params,
                                       states = rep("Drowsy", sum(closed)))$observations
        obs[which(closed), ear_columns] <- closed_obs[ear_columns]
      }
      obs$setup_step <- c(setup, rep(NA_character_, length(trials_and_rests)))
      fit <- fit_setup(obs[!is.na(obs$setup_step), ])
      obs$primary_state <- obs$true_state
      obs$true_state <- NULL
      obs$alert_level <- "OFF"

      DBI::dbAppendTable(con, "participants", data.frame(participant_code = code, consent = 1L))
      # Sessions store one lighting value, so use the first block; trials carry both lights.
      DBI::dbAppendTable(con, "sessions", data.frame(
        session_id = session, participant_code = code, session_type = "study",
        lighting = order$lighting[1], started_utc = started,
        valid_seconds = sum(obs$visibility > 0) / params$hz, params_version = "simulated"))
      DBI::dbAppendTable(con, "observations", obs)
      DBI::dbAppendTable(con, "calibrations", data.frame(
        participant_code = code, session_id = session, created_utc = started, fit))
      DBI::dbAppendTable(con, "trials", data.frame(
        trial_id = sprintf("%s-T%02d", session, order$order_index), session_id = session,
        instructed = order$instructed, lighting = order$lighting, note = order$note,
        start_t_ms = to_ms(start), end_t_ms = to_ms(end), order_index = order$order_index,
        excluded = 0L))
    }
  })
  invisible(path)
}
