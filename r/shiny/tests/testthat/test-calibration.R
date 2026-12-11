# Personal Calibration Lab tests in Blink Lab (specs/030-calibration-lab-and-hud).

test_that("DASHBOARD: Calibration tab shows curves and counterfactual replay for a calibrated session", {
  cal_db <- tempfile(fileext = ".sqlite")
  withr::defer(unlink(cal_db))
  old_wd <- getwd()
  withr::defer(setwd(old_wd))
  setwd(root)
  write_sim_study_db(cal_db, n_people = 1L, seed = 7L, trial_scale = 0.5)
  withr::local_envvar(BLINK_DB = cal_db)
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(cal_session = "S-P01")
    expect_match(output$cal_ctx_quality$html, "Accepted")
    expect_match(output$cal_ctx_ear$html, "vs")
    expect_match(output$cal_counterfactual$html, "Population rule")
    expect_match(output$cal_counterfactual$html, "Personal curves")
  })
})

test_that("DASHBOARD: Calibration tab shows an honest empty state when a session has no set-up", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(cal_session = "SIM01-S01")
    expect_match(output$cal_ctx_quality$html, "Not run")
    expect_match(output$cal_empty$html, "No set-up recorded in this session")
  })
})

test_that("DASHBOARD: Calibration tab shows an honest empty state when DB is missing", {
  withr::local_envvar(BLINK_DB = tempfile(fileext = ".sqlite"),
                      BLINK_RESULTS = tempfile(fileext = ".rds"))
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$cal_empty$html, "No calibrated sessions yet")
  })
})
