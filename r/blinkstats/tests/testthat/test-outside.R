test_that("ACCURACY: TEST-ACCURACY-5 maps DMD labels and counts dropped rows", {
  path <- tempfile(fileext = ".csv")
  input <- data.frame(
    participant_code = "DMD-01", video_id = sprintf("dmd-%02d", 1:11),
    label = c("safe_drive", "texting_right", "texting_left", "phonecall_right", "phonecall_left",
              "drinking", "eyes_closed", "yawning_with_hand", "yawning_without_hand",
              "radio", "radio")
  )
  utils::write.csv(input, path, row.names = FALSE)
  rows <- read_outside(path, "DMD")

  expect_equal(rows$video_id, input$video_id[1:9])
  expect_equal(rows$state, c("Normal", rep("Using Phone", 4), "Drinking", rep("Drowsy", 3)))
  expect_equal(attr(rows, "label_counts"), table(input$label))
})

test_that("ACCURACY: TEST-ACCURACY-5 maps UTA codes and counts low-vigilance rows", {
  path <- tempfile(fileext = ".csv")
  input <- data.frame(participant_code = "UTA-01", video_id = c("alert", "tired", "low"),
                      label = c("0", "10", "5"))
  utils::write.csv(input, path, row.names = FALSE)
  rows <- read_outside(path, "UTA")

  expect_equal(rows$video_id, c("alert", "tired"))
  expect_equal(rows$state, c("Normal", "Drowsy"))
  expect_equal(attr(rows, "label_counts"), table(input$label))

  input$label[1:2] <- c("alert", "drowsy")
  utils::write.csv(input, path, row.names = FALSE)
  expect_equal(read_outside(path, "UTA")$state, c("Normal", "Drowsy"))
  expect_error(read_outside(path, "other"), "unknown outside source")
})

test_that("ACCURACY: TEST-ACCURACY-5 outside people can only enter training folds", {
  people <- c("P01", "P02", "P03", "P04")
  outside <- c("DMD-01", "UTA-01")
  states <- c("Normal", "Drowsy")
  windows <- function(codes) {
    data.frame(participant_code = rep(codes, each = 5), session_id = rep(codes, each = 5),
               t_end_ms = rep(seq(500, 2500, by = 500), length(codes)),
               state = rep(c("Normal", "Normal", "Drowsy", "Drowsy", "Drowsy"), length(codes)),
               a = rep(1:5, length(codes)))
  }

  for (code in outside) {
    build_leak <- function(train, test) list(train = windows(train), test = windows(c(test, code)))
    expect_error(lopo_refit(people, build_leak, states, "a"),
                 "outside people may only be training data")
  }

  build <- function(train, test) list(train = windows(c(train, outside)), test = windows(test))
  result <- lopo_refit(people, build, states, "a")
  expect_equal(result$participant_code, rep(people, each = 5))
  expect_false(any(result$participant_code %in% outside))
})

test_that("STAT-MODELS: outside windows inherit the video's label and use population values", {
  frames <- data.frame(t_ms = seq(100, 2000, by = 100), visibility = 1, ear_avg = 0.25,
                       mar = 0.1, yaw_deg = 0, pitch_deg = 0, hand_mouth_d = NA_real_,
                       hand_ear_d = NA_real_, obj_class = NA_character_, obj_score = NA_real_)
  rows <- rbind(
    transform(frames, participant_code = "DMD-01", video_id = "first", state = "Normal"),
    transform(frames, participant_code = "DMD-02", video_id = "second", state = "Drowsy")
  )
  pop <- list(ear_open_mu = 0.35, ear_open_sd = 0.05, ear_threshold = 0.2,
              yaw_mu = 0, yaw_sd = 1, pitch_mu = 0, pitch_sd = 1)
  fill <- list(hand_mouth_min = 1, hand_ear_min = 2)
  timing <- list(window_ms = 1000, step_ms = 500, visibility_floor = 0.5)
  result <- outside_windows(rows, pop, fill, timing)
  result <- result[order(result$session_id, result$t_end_ms), ]

  expect_equal(result$session_id, rep(c("first", "second"), each = 3))
  expect_equal(result$participant_code, rep(c("DMD-01", "DMD-02"), each = 3))
  expect_equal(result$state, rep(c("Normal", "Drowsy"), each = 3))
  expect_equal(result$t_end_ms, rep(c(1000, 1500, 2000), 2))
  expect_equal(result$ear_z, rep((0.25 - 0.35) / 0.05, 6))
})

test_that("STAT-MODELS: outside AUC, event recall and counts match video-level truth", {
  drowsy <- c(0.35, 0.25, 0.25, 0.25,  0.8, 0.25, 0.8, 0.25,
              0.8,  0.25, 0.25, 0.25,  0.8, 0.8,  0.8, 0.8,
              0.8,  0.8,  0.25, 0.25,  0.55, 0.55, 0.55, 0.55,
              0.8,  0.8,  0.8,  0.25,  0.8, 0.8,  0.8, 0.8)
  distracted <- ifelse(drowsy == 0.35, 0.45, 0)
  windows <- data.frame(participant_code = rep(sprintf("UTA-%02d", 1:4), each = 8),
                        session_id = rep(sprintf("V%02d", 1:8), each = 4),
                        t_end_ms = rep(seq(1000, 2500, by = 500), 8),
                        state = rep(rep(c("Normal", "Drowsy"), each = 4), 4),
                        Normal = 1 - drowsy - distracted, Drowsy = drowsy,
                        Distracted = distracted, `Using Phone` = 0, Eating = 0, Drinking = 0,
                        check.names = FALSE)
  events <- list(enter_prob = 0.7, exit_prob = 0.4, min_event_ms = 1000)
  result <- outside_test(windows[rev(seq_len(nrow(windows))), ], events)

  videos <- result$per_video[order(result$per_video$session_id), ]
  expect_equal(videos$share_drowsy, c(0, 0.5, 0.25, 1, 0.5, 1, 0.75, 1))
  # One drowsy video beats two alert videos and ties one; the other three beat all four.
  expect_equal(result$auc, (2 + 0.5 + 3 * 4) / 16)
  expect_equal(result$recall_drowsy, 2 / 4)          # V04 and V08
  expect_equal(result$alert_event_share, 1 / 4)      # V07
  expect_equal(result$n_videos, 8)
  expect_equal(result$n_people, 4)
  expect_length(result$auc_ci, 2)
  expect_true(all(is.finite(result$auc_ci)))

  alert_only <- outside_test(windows[windows$state == "Normal", ], events)
  expect_true(is.na(alert_only$auc))
  expect_true(all(is.na(alert_only$auc_ci)))
})

test_that("STAT-MODELS: the outside AUC cluster interval covers known truth (slow)", {
  skip_if_not(Sys.getenv("BLINK_SLOW_TESTS") == "1")
  set.seed(7)
  # Alert ~ Beta(1, 2), drowsy X ~ Beta(2, 1). AUC = E[2X - X^2] = 5/6.
  true_auc <- 5 / 6
  covered <- replicate(200, {
    videos <- data.frame(participant_code = rep(sprintf("UTA-%02d", 1:20), each = 2),
                         state = rep(c("Normal", "Drowsy"), 20),
                         share_drowsy = as.vector(rbind(stats::rbeta(20, 1, 2),
                                                        stats::rbeta(20, 2, 1))))
    ci <- cluster_boot_ci(videos, outside_auc, B = 500, seed = sample.int(1e6, 1))
    ci[1] <= true_auc && true_auc <= ci[2]
  })
  coverage <- mean(covered)
  cat(sprintf("Outside AUC interval coverage: %.1f%% (%d/200)\n", 100 * coverage, sum(covered)))
  expect_gt(coverage, 0.85)
})
