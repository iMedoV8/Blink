# r/shiny/tests/testthat/test-analysis.R
test_that("DASHBOARD: the Analysis tab lists episodes and draws the Black Box", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(session = "SIM01-S01")
    expect_match(output$episodes, "SIM01-S01")
    session$setInputs(event = data()$events$event_id[1])
    expect_false(is.null(output$blackbox$src))       # a picture was drawn
  })
})
