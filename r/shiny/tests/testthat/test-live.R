# r/shiny/tests/testthat/test-live.R
test_that("DASHBOARD: the Live tab shows the newest saved state", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  newest <- DBI::dbGetQuery(con, "SELECT primary_state FROM observations
                                  ORDER BY observation_id DESC LIMIT 1")$primary_state
  DBI::dbDisconnect(con)
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_equal(output$state, newest)
  })
})

test_that("DASHBOARD: a personal set-up does not calibrate a simulated v1 model", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  withr::defer(DBI::dbDisconnect(con))
  id <- DBI::dbGetQuery(con, "SELECT session_id FROM observations
                              ORDER BY observation_id DESC LIMIT 1")$session_id
  old <- DBI::dbGetQuery(con, "SELECT params_version FROM sessions WHERE session_id = ?", list(id))$params_version
  withr::defer(DBI::dbExecute(con, "UPDATE sessions SET params_version = ? WHERE session_id = ?", list(old, id)))
  DBI::dbExecute(con, "UPDATE sessions SET params_version = 'v1-simulated' WHERE session_id = ?", list(id))
  DBI::dbExecute(con, "INSERT INTO calibrations (session_id, created_utc, quality)
                      VALUES (?, '2027-01-01T09:00:00Z', 'accepted')", list(id))
  calibration <- DBI::dbGetQuery(con, "SELECT last_insert_rowid() AS id")$id
  withr::defer(DBI::dbExecute(con, "DELETE FROM calibrations WHERE calibration_id = ?", list(calibration)))
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$ctx_params$html, "simulated data.*UNCALIBRATED")
    DBI::dbExecute(con, "UPDATE sessions SET params_version = 'v1' WHERE session_id = ?", list(id))
    session$elapse(1100)
    expect_match(output$ctx_params$html, "personal values")
  })
})

test_that("DASHBOARD: Live notices finalization after the last observation", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  withr::defer(DBI::dbDisconnect(con))
  id <- DBI::dbGetQuery(con, "SELECT session_id FROM observations
                              ORDER BY observation_id DESC LIMIT 1")$session_id
  old <- DBI::dbGetQuery(con, "SELECT ended_utc FROM sessions WHERE session_id = ?", list(id))$ended_utc
  withr::defer(DBI::dbExecute(con, "UPDATE sessions SET ended_utc = ? WHERE session_id = ?", list(old, id)))
  DBI::dbExecute(con, "UPDATE sessions SET ended_utc = NULL WHERE session_id = ?", list(id))
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$ctx_session$html, "running")
    DBI::dbExecute(con, "UPDATE sessions SET ended_utc = ? WHERE session_id = ?",
                   list("2027-01-01T09:01:00Z", id))
    session$elapse(1100)
    expect_match(output$ctx_session$html, "lasted")
  })
})

test_that("DASHBOARD: the Lab follows the supplied dark glass reference", {
  css <- paste(readLines(file.path(root, "r/shiny/www/blink.css"), warn = FALSE), collapse = "\n")
  expect_match(css, "--ground: #060A12")
  expect_match(css, "--column: rgba\\(15, 23, 38, 0.88\\)")
  expect_match(css, "backdrop-filter: blur\\(10px\\)")
})

test_that("DASHBOARD: Live explains the real Python to R to SQLite handoff", {
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$pipeline$html, "Python measures, R decides")
    expect_match(output$pipeline$html, "R · params file")
    expect_match(output$pipeline$html, "SQLite · no video")
  })
})

test_that("DASHBOARD: the optional tour describes real pages without fake states", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(tour_start = 1)
    expect_match(output$tour_content$html, "Meet Bli")
    session$setInputs(tour_next = 1)
    expect_match(output$tour_content$html, "current state")
    session$setInputs(tour_next = 2)
    expect_match(output$tour_content$html, "six rows show the probabilities")
  })
})
