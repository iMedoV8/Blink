# r/blinkstats/tests/testthat/test-analysis.R
events <- data.frame(session_id = c("S1", "S1", "S1", "S2"),
                     behavior = c("Drowsy", "Drowsy", "Using Phone", "Drowsy"),
                     start_t_ms = c(0, 10000, 20000, 0), end_t_ms = c(2000, 14000, 30000, 3000),
                     duration_ms = c(2000, 4000, 10000, 3000))

test_that("ANALYSIS: episodes are counted from events with their median duration", {
  s <- episode_summary(events)
  s1 <- s[s$session_id == "S1" & s$behavior == "Drowsy", ]
  expect_equal(s1$n, 2)
  expect_equal(s1$median_s, 3)
})

test_that("ANALYSIS: rate per valid hour with an exact Poisson interval", {
  r <- rate_per_hour(6, 2)
  expect_equal(r$rate, 3)
  expect_equal(c(r$lower, r$upper), poisson.test(6, 2)$conf.int[1:2])
})

lighting_fixture <- function(person_rate, dim_ratio, seed) {
  set.seed(seed)
  ids <- sprintf("S%02d", seq_along(person_rate))
  schema <- "../../../../python_app/storage/schema.sql"
  path <- tempfile(fileext = ".sqlite")
  con <- create_blink_db(path, schema)
  on.exit(unlink(path), add = TRUE)
  on.exit(if (DBI::dbIsValid(con)) DBI::dbDisconnect(con), add = TRUE, after = FALSE)
  origin <- "2027-01-01T09:00:00Z"
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = ids, session_type = "study", participant_code = sub("S", "P", ids),
    started_utc = origin, lighting = rep_len(c("bright", "dim"), length(ids))))
  for (i in seq_along(ids)) {
    lights <- rep(c("bright", "dim"), each = 2)
    if (i %% 2 == 0) lights <- rev(lights)
    start <- c(0, 1800000, 3600000, 5400000)
    DBI::dbAppendTable(con, "trials", data.frame(
      trial_id = paste(ids[i], seq_along(start)), session_id = ids[i], lighting = lights,
      instructed = rep(c("Normal", "Using Phone"), 2), note = rep(c("normal_block", NA), 2),
      start_t_ms = start, end_t_ms = start + c(120000, 1800000, 120000, 1800000)))
    # Keep one hour of samples in the first block and half an hour in the second.
    t <- seq(0, 9000000 - 60000, by = 60000)
    DBI::dbAppendTable(con, "observations", data.frame(
      session_id = ids[i], t_ms = t, visibility = as.integer(t < 5400000 | t >= 7200000)))
    hours <- c(1, .5)
    n <- rpois(2, person_rate[i] * hours * ifelse(lights[c(1, 3)] == "dim", dim_ratio, 1))
    # Include one onset that crosses the lighting boundary and one in the drive.
    first <- 3599000 - rev(seq_len(n[1]) - 1L) * 1500
    if (length(first) > 1L) first[1] <- 60000
    onset <- c(first, 3600000 + seq_len(n[2]) * 1500, 8000000)
    DBI::dbAppendTable(con, "events", data.frame(
      event_id = paste(ids[i], seq_along(onset)), session_id = ids[i], behavior = "Using Phone",
      start_t_ms = onset, end_t_ms = onset + ifelse(onset == 3599000, 1100, 1000),
      start_utc = origin))
  }
  DBI::dbDisconnect(con)
  load_blink(path)
}

test_that("ANALYSIS: dim light with twice the rate gives a paired rate ratio near 2", {
  d <- lighting_fixture(rep(35, 20), dim_ratio = 2, seed = 4)
  out <- compare_lighting(d$events, d$sessions, d$trials, d$observations)
  phone <- out[out$behaviour == "Using Phone", ]
  expect_equal(phone$rate_ratio, 2, tolerance = 0.2)
  expect_lte(phone$lower, 2)
  expect_gte(phone$upper, 2)
  expect_equal(phone$n_people, 20)
  eating <- out[out$behaviour == "Eating", ]
  expect_true(is.na(eating$rate_ratio))
  expect_true(nzchar(eating$note))
})

test_that("CONDITIONS: large participant effects do not create a lighting effect", {
  d <- lighting_fixture(rep(c(1, 80), 10), dim_ratio = 1, seed = 17)
  out <- compare_lighting(d$events, d$sessions, d$trials, d$observations)
  phone <- out[out$behaviour == "Using Phone", ]
  expect_lte(phone$lower, 1)
  expect_gte(phone$upper, 1)
  expect_equal(phone$n_people, 18)
})

test_that("BLACK-BOX: the event window covers 10 s either side", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 60000, by = 1000))
  w <- event_window(obs, events[2, ])                 # event from 10 s to 14 s
  expect_equal(range(w$t_ms), c(0, 24000))
})

test_that("ANALYSIS: rates use events and exposure only from sessions with valid time", {
  ss <- data.frame(session_id = c("S1", "S2"), valid_seconds = c(3600, NA_real_))
  rates <- rates_by_behaviour(events, ss)
  drowsy <- rates[rates$behavior == "Drowsy", ]
  expect_equal(drowsy$n, 2L)
  expect_equal(drowsy$rate, 2)
})

test_that("ANALYSIS: zero-exposure lighting blocks do not contribute counts and n_people matches fit", {
  d <- lighting_fixture(c(35, 35, 0), dim_ratio = 2, seed = 8)
  # S02 ends with a bright block; add a separate dim block after observations end (0 exposure, 50 events).
  extra_trial <- data.frame(trial_id = "S02 extra", session_id = "S02", lighting = "dim",
                            instructed = "Using Phone", note = NA_character_,
                            start_t_ms = 9500000, end_t_ms = 9600000, order_index = 99L, excluded = 0L)
  extra_ev <- data.frame(event_id = paste("S02-x", 1:50), session_id = "S02",
                         behavior = "Using Phone", start_t_ms = 9500000 + seq(100, 5000, length.out = 50),
                         end_t_ms = 9506000, start_utc = "2027-01-01T09:00:00Z")
  base_out <- compare_lighting(d$events, d$sessions, d$trials, d$observations)
  with_extra <- compare_lighting(rbind(d$events[, names(extra_ev)], extra_ev), d$sessions,
                                 rbind(d$trials[, names(extra_trial)], extra_trial), d$observations)
  base_phone <- base_out[base_out$behaviour == "Using Phone", ]
  extra_phone <- with_extra[with_extra$behaviour == "Using Phone", ]
  expect_equal(extra_phone$rate_ratio, base_phone$rate_ratio)
  expect_equal(base_phone$n_people, 2L)
})
