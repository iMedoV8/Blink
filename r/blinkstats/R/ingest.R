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
