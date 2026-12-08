test_that("ANALYSIS: time and counts use their own records", {
  obs <- data.frame(session_id = "S01", t_ms = c(59800, 59900, 60000, 60100, 60200),
                    visibility = c(1, 1, 1, 1, 0),
                    primary_state = c("Normal", "Drowsy", "Drowsy", "Normal", "Unknown"))
  ev <- data.frame(session_id = "S01", behavior = "Drowsy", peak_prob = .9)
  sessions <- data.frame(session_id = "S01", participant_code = "P01")
  out <- brief_time_summary(obs, ev, sessions)
  expect_equal(out$shares$share[out$shares$behavior == "Drowsy"], .5)
  expect_equal(out$shares$left[out$shares$behavior == "Drowsy"], .5)
  expect_equal(out$risky_minutes$risky_seconds, c(.1, .1))
  expect_equal(out$confidence$peak_prob, .9)
})
