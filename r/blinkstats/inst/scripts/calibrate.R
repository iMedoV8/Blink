# r/blinkstats/inst/scripts/calibrate.R
# Run by the app: Rscript r/blinkstats/inst/scripts/calibrate.R --db data/blink.sqlite --session S0007
main <- function() {
  args <- commandArgs(trailingOnly = TRUE)
  db <- args[which(args == "--db") + 1]
  session <- args[which(args == "--session") + 1]
  pkgload::load_all("r/blinkstats", quiet = TRUE)
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  on.exit(DBI::dbDisconnect(con))
  rows <- DBI::dbGetQuery(con, "SELECT * FROM observations WHERE session_id = ? AND setup_step IS NOT NULL",
                          params = list(session))
  who <- DBI::dbGetQuery(con, "SELECT participant_code FROM sessions WHERE session_id = ?",
                         params = list(session))$participant_code
  if (length(who) != 1) stop("unknown session ", session)
  fit <- fit_setup(rows)
  DBI::dbAppendTable(con, "calibrations", data.frame(
    participant_code = who, session_id = session,
    created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"), fit))
  id <- DBI::dbGetQuery(con, "SELECT last_insert_rowid() AS id")$id
  cat(jsonlite::toJSON(list(calibration_id = id, quality = fit$quality), auto_unbox = TRUE), "\n")
  if (fit$quality == "accepted") 0L else 2L
}
status <- tryCatch(main(), error = function(e) {
  message("calibrate.R: ", conditionMessage(e))      # goes to stderr; the app shows it
  1L
})
quit(save = "no", status = status)
