# r/shiny/dev/feed_sim.R — Rscript r/shiny/dev/feed_sim.R   (stop with Ctrl + C)
pkgload::load_all("r/blinkstats", quiet = TRUE)
rows <- simulate_session(600, session_id = "SIM01-S01", seed = 3)$observations
rows$primary_state <- rows$true_state
rows$true_state <- NULL
con <- DBI::dbConnect(RSQLite::SQLite(), "data/sim.sqlite")
DBI::dbExecute(con, "PRAGMA journal_mode = WAL")   # as schema.sql: the dashboard reads while this writes
for (i in seq_len(nrow(rows))) {
  DBI::dbAppendTable(con, "observations", rows[i, ])
  Sys.sleep(0.1)
}
