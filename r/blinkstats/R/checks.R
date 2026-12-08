# r/blinkstats/R/checks.R
#' How many rows one session saved in each table (for the pilot and session-day checks)
check_session <- function(db, session_id) {
  con <- blink_connect(db)
  on.exit(DBI::dbDisconnect(con))
  count <- function(sql) DBI::dbGetQuery(con, sql, params = list(session_id))[[1]]
  c(observations = count("SELECT COUNT(*) FROM observations WHERE session_id = ?"),
    setup_rows = count("SELECT COUNT(*) FROM observations WHERE session_id = ? AND setup_step IS NOT NULL"),
    events = count("SELECT COUNT(*) FROM events WHERE session_id = ?"),
    trials = count("SELECT COUNT(*) FROM trials WHERE session_id = ?"),
    excluded = count("SELECT COUNT(*) FROM trials WHERE session_id = ? AND excluded = 1"),
    ratings = count("SELECT COUNT(*) FROM kss WHERE session_id = ?"))
}
