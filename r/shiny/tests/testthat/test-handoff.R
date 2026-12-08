test_that("ANALYSIS: the dashboard shows the remaining brief analyses and offers a session report", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(session = "SIM01-S01")
    expect_match(output$time_share, "Normal")
    expect_false(is.null(output$risk_minutes$src))
    expect_false(is.null(output$confidence_by_behaviour$src))
    expect_match(output$report_action$html, "Download session PDF")
  })
})
