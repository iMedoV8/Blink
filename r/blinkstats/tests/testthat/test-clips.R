timing <- list(window_ms = 1000, memory_ms = 3000, step_ms = 500, visibility_floor = 0.5)
pop <- list(ear_threshold = 0.2, ear_open_mu = 0.3, ear_open_sd = 0.05, yaw_mu = 0, yaw_sd = 4,
            pitch_mu = 0, pitch_sd = 4)
clip <- function(yaw = 0, ear = 0.3, n = 50, state = "Normal") {
  data.frame(clip = "c1", session_id = "c1", source = "s1", state = state, t_ms = (seq_len(n) - 1) * 100,
             visibility = 1, ear_avg = ear, yaw_deg = yaw, pitch_deg = 0, gaze_down = 0.1, mar = 0.01,
             hand_mouth_d = NA_real_, hand_ear_d = NA_real_, phone_score = NA_real_,
             phone_face_d = NA_real_, phone_hand_d = NA_real_, cup_score = NA_real_,
             cup_mouth_d = NA_real_, food_score = NA_real_, food_mouth_d = NA_real_)
}

test_that("EXPERIMENT: folds never split one source video", {
  source <- rep(letters, times = 1:26)
  fold <- source_folds(source)
  expect_true(all(tapply(fold, source, function(f) length(unique(f))) == 1))
  expect_setequal(fold, 1:5)
})

test_that("DISTRACTION: a Normal clip is Distracted only when the head is clearly turned", {
  label <- function(yaw) unique(clip_windows(clip(yaw), pop, NO_HAND, timing)$state)
  expect_equal(label(5), "Normal")
  expect_equal(label(40), "Distracted")
  expect_equal(nrow(clip_windows(clip(22), pop, NO_HAND, timing)), 0)      # unclear: dropped
})

test_that("CALIBRATION: a clip whose eyes never measure as open is not used", {
  expect_null(clip_setup(clip(ear = 0.1), pop))
  me <- clip_setup(clip(ear = 0.27), pop)
  expect_equal(me$ear_open_mu, 0.27)
  expect_equal(me$ear_threshold, 0.2 * 0.27 / 0.3)
})

test_that("DROWSINESS: closed-eye examples copy eyes and gaze together from real closed eyes", {
  rows <- clip(n = 60)
  shut_rows <- transform(clip(ear = 0.03, n = 40), gaze_down = 0.7, clip = "c2", session_id = "c2")
  shut <- close_eyes(rbind(rows, shut_rows), pop)
  shut <- shut[shut$clip == "c1~closed", ]
  same <- setdiff(names(rows), c("ear_avg", "gaze_down", "pitch_deg", "state", "clip", "session_id"))
  expect_equal(shut[same], rows[same], ignore_attr = TRUE)
  closed <- shut$ear_avg < 0.2
  expect_gt(mean(closed), 0.4)
  expect_equal(unique(shut$gaze_down[closed]), 0.7)      # not the open-eye gaze of the copied clip
  expect_true(all(shut$state == "Drowsy"))
})

test_that("ACCURACY: an action is caught once, and a false event is counted once", {
  t <- seq(1000, 8000, by = 500)
  w <- data.frame(session_id = "a", source = "a", t_end_ms = t,
                  state = ifelse(t > 4000, "Eating", "Normal"))
  p <- cbind(Normal = 0.1, Drowsy = ifelse(t <= 3000, 0.9, 0), Eating = ifelse(t > 4000, 0.9, 0))
  e <- clip_events(w, p, 0.6, 0.4, 1000)
  expect_equal(e$false_events, c(1, 0))
  expect_equal(e$caught[e$truth == "Eating"], TRUE)
})

test_that("CLASSIFY: Yawning counts as Drowsy and the probabilities still add up to 1", {
  p <- matrix(1 / 7, 2, 7, dimnames = list(NULL, MODEL_CLASSES))
  s <- state_probs(p)
  expect_setequal(colnames(s), BLINK_STATES)
  expect_equal(unname(s[, "Drowsy"]), c(2, 2) / 7)
  expect_equal(rowSums(s), c(1, 1))
})

test_that("STAT-MODELS: each state gets the cut-off that catches most within the false-alarm limit", {
  by_state <- data.frame(state = rep(c("Eating", "Drinking"), each = 2), enter = c(0.5, 0.6, 0.5, 0.6),
                         caught = c(0.9, 0.6, 0.5, 0.5), false = c(2, 1, 3, 1))
  loose <- choose_enter(by_state, max_false = 3)
  expect_equal(loose$enter, c(Eating = 0.5, Drinking = 0.6))   # equal share caught: fewer false events
  expect_equal(loose$false, 3)
  strict <- choose_enter(by_state, max_false = 2)
  expect_equal(strict$enter, c(Eating = 0.6, Drinking = 0.6))
  expect_equal(enter_for(list(enter_prob = 0.65, enter_by_state = list(Eating = 0.5)), "Eating"), 0.5)
  expect_equal(enter_for(list(enter_prob = 0.65), "Eating"), 0.65)
})

test_that("ACCURACY: the clip table counts long actions with the exact interval", {
  e <- data.frame(source = c("a", "a", "b", "c", "d", "e"),
                  truth = c("Eating", "Eating", "Eating", "Eating", "Normal", "Normal"),
                  start = 0, end = c(5000, 5000, 5000, 1000, 120000, 180000),   # row 4 is too short
                  caught = c(TRUE, TRUE, FALSE, TRUE, FALSE, FALSE),
                  false_events = c(0, 0, 0, 0, 4, 6))
  t <- clip_action_table(e, c("Eating", "Drinking"))
  expect_equal(t$caught, c(2, 0))
  expect_equal(t$actions, c(3, 0))
  expect_equal(t$videos, c(2, 0))
  expect_equal(c(t$lower[1], t$upper[1]), as.numeric(stats::binom.test(2, 3)$conf.int))
  expect_true(is.na(t$lower[2]))                      # nothing to score is NA, never 0
  expect_equal(clip_false_rate(e), list(events = 10, minutes = 5, per_5_min = 10))
})
