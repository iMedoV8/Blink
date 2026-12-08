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
