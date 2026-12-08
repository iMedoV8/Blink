# The shared Blink Lab charts (DESIGN.md: recording strip, behaviour colours).

strip_rows <- function() {
  t <- seq(0, 99000, by = 1000)                       # 100 s at one row per second
  state <- rep("Normal", 100)
  state[90:94] <- "Unknown"                           # face lost for 5 s
  state[95:100] <- "Drowsy"
  data.frame(session_id = "S1", t_ms = t, primary_state = state,
             ear_avg = ifelse(state == "Unknown", NA, 0.3), yaw_deg = 0, pitch_deg = 0)
}

test_that("DASHBOARD: the recording strip shows only the last 65 seconds", {
  skip_if_not_installed("ggplot2")
  p <- plot_recording_strip(strip_rows())
  expect_s3_class(p, "ggplot")
  expect_true(all(p$data$t_s > -65 & p$data$t_s <= 0))
})

test_that("DASHBOARD: a lost face is a gap in the strip, never Normal", {
  skip_if_not_installed("ggplot2")
  p <- plot_recording_strip(strip_rows())
  st <- p$data[p$data$lane == "State", ]
  lost <- st$t_s >= -10 & st$t_s <= -6                # the five Unknown rows
  expect_true(all(is.na(st$value[lost])))
  expect_equal(unique(st$value[st$t_s == 0]), match("Drowsy", rev(HYPNOGRAM_ORDER)))
})

test_that("DASHBOARD: every state has its DESIGN.md colour, Unknown grey", {
  expect_setequal(names(BEHAVIOUR_COLOURS),
                  c("Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking",
                    "Unknown"))
  expect_equal(BEHAVIOUR_COLOURS[["Unknown"]], "#8A8F98")
})

test_that("DASHBOARD: the recording strip draws a window with no missing faces", {
  w <- data.frame(session_id = "S01", t_ms = c(0, 100, 200), primary_state = "Normal",
                  ear_avg = .33, yaw_deg = 0, pitch_deg = 0)
  expect_s3_class(plot_recording_strip(w), "ggplot")
})
