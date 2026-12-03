# r/shiny/tests/testthat/test-results.R
test_that("CHALLENGE: the Results tab counts the professor's tries live", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  DBI::dbAppendTable(con, "challenge", data.frame(
    t_ms = 1:4, instructed = c("Drinking", "Eating", "Normal", "Drowsy"),
    predicted = c("Drinking", "Eating", "Normal", "Normal")))
  DBI::dbDisconnect(con)
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$challenge_text, "^3 of 4 right")
  })
})
