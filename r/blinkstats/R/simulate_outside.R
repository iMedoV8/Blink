#' Write labelled, simulated outside observations for the reproducibility checks.
write_sim_outside <- function(path, source, labels, seed_base = NULL) {
  if (is.null(seed_base)) seed_base <- 50L + sum(utf8ToInt(source)) * 100L
  fields <- c("t_ms", "face_visible", "visibility", "ear_l", "ear_r", "ear_avg", "mar",
              "yaw_deg", "pitch_deg", "roll_deg", "hand_mouth_d", "hand_ear_d", "obj_class", "obj_score",
              "gaze_down", "gaze_side", "jaw_open", "mouth_pucker", "phone_score",
              "phone_face_d", "phone_hand_d", "cup_score", "cup_mouth_d", "food_score", "food_mouth_d",
              "participant_code", "video_id", "label", "simulated")
  videos <- lapply(seq_along(labels), function(i) {
    code <- sprintf("%s-%02d", source, i)
    sim <- simulate_session(participant = code, states = rep(names(labels)[i], 60), seed = seed_base + i)
    rows <- transform(sim$observations, face_visible = visibility > 0, roll_deg = NA_real_,
                      participant_code = code, video_id = paste0(code, "-V1"),
                      label = unname(labels[true_state]), simulated = TRUE)
    rows[fields]
  })
  utils::write.csv(do.call(rbind, videos), path, row.names = FALSE, na = "")
}
