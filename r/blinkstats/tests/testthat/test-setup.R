# r/blinkstats/tests/testthat/test-setup.R
fake_setup <- function(n_closed = 30, seed = 1) {
  set.seed(seed)
  step <- c(rep("forward", 100), rep("blink", 100), rep("closed", n_closed))
  closed <- step == "closed"
  data.frame(setup_step = step,
             ear_avg = ifelse(closed, rnorm(length(step), 0.10, 0.02), rnorm(length(step), 0.30, 0.02)),
             yaw_deg = rnorm(length(step), 2, 3), pitch_deg = rnorm(length(step), -4, 3))
}

test_that("CALIBRATION: a good set-up is accepted with values near the truth", {
  fit <- fit_setup(fake_setup())
  expect_equal(fit$quality, "accepted")
  expect_equal(fit$ear_open_mu, 0.30, tolerance = 0.1)
  expect_true(fit$ear_threshold > 0.10 && fit$ear_threshold < 0.30)
  expect_equal(fit$yaw_mu, 2, tolerance = 0.5)
})

test_that("CALIBRATION: too few closed frames is insufficient", {
  expect_equal(fit_setup(fake_setup(n_closed = 3))$quality, "insufficient")
})

test_that("CALIBRATION: a set-up without usable look-forward frames is insufficient", {
  s <- fake_setup()
  s$yaw_deg[s$setup_step == "forward"] <- NA
  fit <- fit_setup(s)
  expect_equal(fit$quality, "insufficient")
})

test_that("CALIBRATION: a session uses its accepted set-up, otherwise the population values", {
  pop <- list(ear_threshold = 0.2, ear_open_mu = 0.3)
  cal <- data.frame(session_id = c("S1", "S2"), quality = c("accepted", "insufficient"),
                    ear_threshold = c(0.15, 0.1), ear_open_mu = c(0.28, 0.25))
  expect_equal(setup_values(cal, "S1", pop), list(ear_threshold = 0.15, ear_open_mu = 0.28))
  expect_equal(setup_values(cal, "S2", pop), pop)      # insufficient: population values
  expect_equal(setup_values(cal, "S3", pop), pop)      # no set-up at all
})

test_that("CALIBRATION: calibrate.R exits 0, 2 and 1 as promised", {
  root <- normalizePath("../../../..")
  skip_if_not(file.exists(file.path(root, "r/blinkstats/inst/scripts/calibrate.R")))
  db <- tempfile(fileext = ".sqlite")
  con <- create_blink_db(db, file.path(root, "python_app/storage/schema.sql"))
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = c("GOOD", "POOR"), participant_code = NA, session_type = "setup",
    started_utc = "2027-01-01T09:00:00Z"))
  DBI::dbAppendTable(con, "observations", cbind(session_id = "GOOD", t_ms = 1:230, fake_setup()))
  DBI::dbAppendTable(con, "observations", cbind(session_id = "POOR", t_ms = 1:203, fake_setup(3)))
  DBI::dbDisconnect(con)
  run <- function(session) {
    old <- setwd(root)
    on.exit(setwd(old))
    out <- suppressWarnings(system2("Rscript", c("r/blinkstats/inst/scripts/calibrate.R",
                                                 "--db", db, "--session", session),
                                    stdout = TRUE, stderr = FALSE))
    status <- attr(out, "status")
    if (is.null(status)) 0L else status
  }
  expect_equal(run("GOOD"), 0L)
  expect_equal(run("POOR"), 2L)
  expect_equal(run("MISSING"), 1L)
})

test_that("CALIBRATION: a very still set-up keeps the smallest allowed spreads", {
  set.seed(8)
  still <- data.frame(
    setup_step = rep(c("forward", "blink", "closed"), c(100, 100, 30)),
    ear_avg = c(rnorm(200, 0.28, 0.008), rnorm(30, 0.08, 0.008)),
    yaw_deg = rnorm(230, 2, 0.5), pitch_deg = rnorm(230, -6, 0.5))
  fit <- fit_setup(still)
  floors <- setup_min_sd()
  expect_equal(fit$quality, "accepted")
  expect_equal(fit$yaw_sd, floors$yaw_sd)
  expect_equal(fit$pitch_sd, floors$pitch_sd)
  expect_equal(fit$ear_open_sd, floors$ear_open_sd)
  expect_equal(fit$yaw_mu, 2, tolerance = 0.2)          # the person's own centre is kept
})

test_that("CALIBRATION: half-closed lids during blinks do not push the cut-off up to eyes looking down", {
  set.seed(9)
  # like a real set-up: open eyes, closed eyes, and frames caught while the lids move
  ear <- c(rnorm(150, 0.29, 0.02), rnorm(22, 0.02, 0.005), runif(20, 0.05, 0.25))
  cut <- fit_ear_mixture(ear)$ear_threshold
  expect_gt(cut, 0.06)                 # closed eyes stay below it
  expect_lt(cut, 0.18)                 # eyes lowered to food or a phone (0.15 to 0.22) mostly stay above
})
