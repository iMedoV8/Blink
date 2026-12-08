# The Black Box chart (BLACK-BOX): the measurements and probabilities around one event.

bb_rows <- function() {
  t <- seq(0, 60000, by = 1000)
  data.frame(session_id = "S1", t_ms = t, ear_avg = ifelse(t == 25000, NA, 0.3),
             yaw_deg = 0, pitch_deg = 0, p_normal = 0.9, p_drowsy = 0.05, p_distracted = 0.01,
             p_phone = 0.01, p_eating = 0.01, p_drinking = 0.02)
}
bb_event <- data.frame(event_id = "E1", session_id = "S1", behavior = "Drowsy",
                       start_t_ms = 20000, end_t_ms = 30000)

test_that("BLACK-BOX: the chart covers 10 s either side, in seconds from the event's start", {
  skip_if_not_installed("ggplot2")
  p <- black_box_plot(bb_rows(), bb_event)
  expect_s3_class(p, "ggplot")
  expect_equal(range(p$data$t_s), c(-10, 20))            # 10 s before to 10 s after the end
})

test_that("BLACK-BOX: a missing measurement is a gap, never 0", {
  skip_if_not_installed("ggplot2")
  p <- black_box_plot(bb_rows(), bb_event)
  ear <- p$data[p$data$lane == "EAR" & p$data$t_s == 5, ]
  expect_true(is.na(ear$value))
})
