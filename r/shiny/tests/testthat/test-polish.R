# Blink Lab polish (specs/029-discussion-polish): empty states, stale choices, export.

test_that("DASHBOARD: a missing database shows empty states, not errors", {
  withr::local_envvar(BLINK_DB = tempfile(fileext = ".sqlite"),
                      BLINK_RESULTS = tempfile(fileext = ".rds"))
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_equal(output$state, "No rows yet")
    expect_match(output$empty$html, "No rows saved yet")
    expect_match(output$results_body$html, "No results yet")
    expect_match(output$challenge_text, "No tries yet")
  })
})

test_that("BLACK-BOX: an event id that no longer exists or belongs to another session is ignored", {
  shiny::testServer(file.path(root, "r/shiny"), {
    d <- data()
    ev1 <- d$events[d$events$session_id == "SIM01-S01", ][1, ]
    session$setInputs(bb_session = "SIM01-S01", event = 999999L)
    expect_error(output$bb_ctx_event, class = "shiny.silent.error")
    session$setInputs(event = ev1$event_id)
    expect_match(output$bb_ctx_event$html, ev1$behavior)
    # Switching to another session must not display SIM01-S01's stale event id.
    other <- setdiff(d$sessions$session_id, "SIM01-S01")[1]
    session$setInputs(bb_session = other, event = ev1$event_id)
    expect_error(output$bb_ctx_event, class = "shiny.silent.error")
  })
})

test_that("EVENT-LOG: Blink Lab exports the brief's seven columns as CSV", {
  shiny::testServer(file.path(root, "r/shiny"), {
    path <- output$export_csv
    csv <- utils::read.csv(path, check.names = FALSE)
    expect_true(all(c("Session_ID", "Timestamp", "Behavior", "EAR", "Head_Pose", "Confidence",
                      "Alert") %in% names(csv)))
    expect_gt(nrow(csv), 0)
  })
})

test_that("DASHBOARD: the session report button says why when Quarto is missing", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(session = "SIM01-S01")
    html <- output$report_action$html
    expect_match(html, "Download session PDF")
    if (!nzchar(Sys.which("quarto"))) expect_match(html, "disabled")
  })
})

test_that("ANALYSIS: the lighting comparison waits for study sessions", {
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_error(output$compare, "Needs study sessions")
  })
})

test_that("ANALYSIS: zero-event studies still show exact Poisson rate intervals", {
  zero_db <- tempfile(fileext = ".sqlite")
  withr::defer(unlink(zero_db))
  con <- create_blink_db(zero_db, file.path(root, "python_app/storage/schema.sql"))
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = "S-ZERO", session_type = "study", participant_code = "P01",
    started_utc = "2027-01-01T09:00:00Z", ended_utc = "2027-01-01T10:00:00Z",
    valid_seconds = 3600, params_version = "v1-simulated"))
  DBI::dbDisconnect(con)
  withr::local_envvar(BLINK_DB = zero_db)
  shiny::testServer(file.path(root, "r/shiny"), {
    html <- output$rates$html
    expect_match(html, "Drowsy")
    expect_match(html, "0\\.0\\s+\\[0\\.0,")
  })
})
