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
  tabs <- c("participants", "sessions", "observations", "events", "alerts",
            "trials", "predictions", "kss", "pvt", "calibrations")
  stats::setNames(lapply(tabs, function(t) DBI::dbReadTable(con, t)), tabs)
}

#' The university's 7-column export (Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert)
#' @export
brief_export <- function(path = "data/blink.sqlite") {
  con <- blink_connect(path)
  on.exit(DBI::dbDisconnect(con))
  DBI::dbGetQuery(con, "SELECT * FROM brief_export")
}
