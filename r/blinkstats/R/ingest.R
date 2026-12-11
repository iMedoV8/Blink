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

# Apply an exported Blink model to simulated measurements. The latent states are
# available to the simulator and trial table, while SQLite logs the model's answer.
write_sim_replay <- function(con, obs, started, model, me = model$population,
                             event_tag = "", alert_level = "INFO") {
  id <- obs$session_id[1]
  active <- if (is.null(obs$setup_step)) rep(TRUE, nrow(obs)) else is.na(obs$setup_step)
  timing <- model$timing
  times <- seq(0, max(obs$t_ms), by = timing$step_ms)
  features <- window_features(obs[active, , drop = FALSE], me, model$features$fill, timing)
  prob <- matrix(NA_real_, length(times), length(model$states),
                 dimnames = list(NULL, model$states))
  if (!is.null(features)) {
    idx <- match(features$t_end_ms, times)
    sampled <- obs$visibility[findInterval(features$t_end_ms, obs$t_ms)]
    good <- which(!is.na(sampled) & sampled > 0)
    if (length(good)) {
      prob[idx[good], ] <- t(apply(as.matrix(features[good, model$features$names]), 1, function(x)
        softmax_probs(x, model$features$center, model$features$scale,
                      model$model$intercept, model$model$coefficients)))
    }
  }

  frame_prob <- prob[findInterval(obs$t_ms, times), , drop = FALSE]
  frame_prob[!active | is.na(obs$visibility) | obs$visibility <= 0, ] <- NA_real_
  obs$primary_state <- model$states[max.col(frame_prob, ties.method = "first")]
  obs$primary_state[is.na(obs$primary_state)] <- "Unknown"
  obs[c("p_normal", "p_drowsy", "p_distracted", "p_phone", "p_eating", "p_drinking")] <-
    as.data.frame(frame_prob[, BLINK_STATES, drop = FALSE])
  obs$alert_level <- "OFF"
  obs$true_state <- NULL
  DBI::dbAppendTable(con, "observations", obs)

  settings <- model$events
  events <- do.call(rbind, lapply(setdiff(model$states, "Normal"), function(state) {
    ev <- events_from_probs(times, prob[, state], settings$enter_prob, settings$exit_prob,
                            settings$min_event_ms)
    if (!nrow(ev)) return(NULL)
    ev$behavior <- state
    ev$peak_prob <- vapply(seq_len(nrow(ev)), function(i) {
      inside <- times >= ev$start_t_ms[i] & times <= ev$end_t_ms[i]
      max(prob[inside, state], na.rm = TRUE)
    }, numeric(1))
    ev
  }))
  if (is.null(events)) return(invisible(NULL))
  events <- events[order(events$start_t_ms), ]
  events$session_id <- id
  events$event_id <- sprintf("%s%s-E%04d", id, event_tag, seq_len(nrow(events)))
  origin <- as.POSIXct(started, "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
  events$start_utc <- format(origin + events$start_t_ms / 1000, "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
  events$duration_ms <- events$end_t_ms - events$start_t_ms
  events$params_version <- model$params_version
  events$alert_level <- alert_level
  DBI::dbAppendTable(con, "events", events)
}

#' Write a simulate_study() result into a real database file (for tests and the dashboard)
#' @export
write_sim_db <- function(sim, path, schema = "python_app/storage/schema.sql",
                         model = jsonlite::fromJSON(file.path(dirname(schema), "..", "..",
                                                              "models", "params_v0.json"))) {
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
  DBI::dbWithTransaction(con, {
    for (s in split(obs, obs$session_id)) {
      write_sim_replay(con, s, "2027-01-01T09:00:00Z", model)
    }
  })
  invisible(path)
}

#' Write a simulated study with the actual set-up and trial order to a Blink database
#' @export
write_sim_study_db <- function(path, n_people = 6, seed = 1,
                               settings = yaml::read_yaml("r/blinkstats/inst/config/settings.yml"),
                               trial_scale = 1, params = sim_params(),
                               model = jsonlite::fromJSON("models/params_v0.json")) {
  stopifnot(length(trial_scale) == 1L, is.finite(trial_scale), trial_scale > 0)
  params$hz <- settings$timing$observation_hz
  frames <- function(ms) round(ms * trial_scale * params$hz / 1000)
  to_ms <- function(n) as.integer(round(n * 1000 / params$hz))
  setup_steps <- c("forward", "blink", "closed")
  setup_n <- frames(unlist(settings$timing$setup_ms[setup_steps]))
  setup <- rep(setup_steps, setup_n)
  setup_states <- rep(c("Normal", "Normal", "Drowsy"), setup_n)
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
      steps <- c(setup, rep(NA_character_, length(trials_and_rests)))
      obs <- simulate_session(participant = code, session_id = session, params = params,
                              states = c(setup_states, trials_and_rests), setup_step = steps)$observations
      obs$setup_step <- steps
      fit <- fit_setup(obs[!is.na(obs$setup_step), ])
      me <- if (fit$quality == "accepted") fit else model$population

      DBI::dbAppendTable(con, "participants", data.frame(participant_code = code, consent = 1L))
      # Sessions store one lighting value, so use the first block; trials carry both lights.
      DBI::dbAppendTable(con, "sessions", data.frame(
        session_id = session, participant_code = code, session_type = "study",
        lighting = order$lighting[1], started_utc = started,
        valid_seconds = sum(obs$visibility > 0) / params$hz, params_version = "simulated"))
      write_sim_replay(con, obs, started, model, me)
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
