#' Map measured outside rows to Blink states and attach the original label counts
read_outside <- function(path, source) {
  labels <- switch(as.character(source),
    DMD = c(safe_drive = "Normal", texting_right = "Using Phone", texting_left = "Using Phone",
            phonecall_right = "Using Phone", phonecall_left = "Using Phone", drinking = "Drinking",
            eyes_closed = "Drowsy", yawning_with_hand = "Drowsy", yawning_without_hand = "Drowsy"),
    UTA = c(`0` = "Normal", alert = "Normal", `10` = "Drowsy", drowsy = "Drowsy"),
    stop("unknown outside source: ", source, call. = FALSE)
  )
  rows <- utils::read.csv(path, colClasses = c(label = "character", participant_code = "character",
                                              video_id = "character"))
  counts <- table(rows$label, useNA = "ifany")
  rows$state <- unname(labels[rows$label])
  rows <- rows[!is.na(rows$state), , drop = FALSE]
  attr(rows, "label_counts") <- counts
  rows
}

#' Window each outside video using the population set-up and the video's true state
outside_windows <- function(rows, pop, fill, timing) {
  videos <- split(rows, rows$video_id, drop = TRUE)
  do.call(rbind, lapply(unname(videos), function(video) {
    if (max(video$t_ms) < timing$window_ms) return(NULL)
    video$session_id <- video$video_id
    windows <- window_features(video, pop, fill, timing)
    if (is.null(windows)) return(NULL)
    windows$participant_code <- video$participant_code[1]
    windows$state <- video$state[1]
    windows
  }))
}

#' Identify participant codes from the outside datasets
is_outside <- function(code) {
  grepl("^(DMD|UTA)-", code)
}

# Mann–Whitney AUC: average ranks give a half win to a tied alert–drowsy pair.
outside_auc <- function(videos) {
  scored <- videos[!is.na(videos$share_drowsy), ]
  drowsy <- scored$state == "Drowsy"
  n_drowsy <- sum(drowsy)
  n_alert <- nrow(scored) - n_drowsy
  if (n_drowsy == 0 || n_alert == 0) return(NA_real_)
  ranks <- rank(scored$share_drowsy, ties.method = "average")
  (sum(ranks[drowsy]) - n_drowsy * (n_drowsy + 1) / 2) / (n_drowsy * n_alert)
}

#' Score outside videos with a person-clustered AUC interval and deployed Drowsy events
outside_test <- function(window_probs, events) {
  videos <- split(window_probs, window_probs$session_id, drop = TRUE)
  # Drowsy has priority on an exact tie (design.md section 5).
  states <- c("Drowsy", setdiff(BLINK_STATES, "Drowsy"))
  per_video <- do.call(rbind, lapply(unname(videos), function(video) {
    video <- video[order(video$t_end_ms), ]
    probs <- video[states]
    valid <- stats::complete.cases(probs)
    share <- if (any(valid)) mean(max.col(probs[valid, , drop = FALSE], ties.method = "first") == 1L)
    else NA_real_
    drowsy_events <- events_from_probs(video$t_end_ms, replace(video$Drowsy, !valid, NA_real_),
                                       events$enter_prob, events$exit_prob, events$min_event_ms)
    data.frame(participant_code = video$participant_code[1], session_id = video$session_id[1],
               state = video$state[1], share_drowsy = share, has_drowsy_event = nrow(drowsy_events) > 0)
  }))
  if (is.null(per_video)) {
    per_video <- window_probs[FALSE, c("participant_code", "session_id", "state")]
    per_video$share_drowsy <- numeric(0)
    per_video$has_drowsy_event <- logical(0)
  }

  auc <- outside_auc(per_video)
  auc_ci <- if (is.na(auc)) c(`2.5%` = NA_real_, `97.5%` = NA_real_)
  else cluster_boot_ci(per_video, outside_auc)
  drowsy <- per_video$state == "Drowsy"
  alert <- per_video$state == "Normal"
  list(per_video = per_video, auc = auc, auc_ci = auc_ci,
       recall_drowsy = if (any(drowsy)) mean(per_video$has_drowsy_event[drowsy]) else NA_real_,
       alert_event_share = if (any(alert)) mean(per_video$has_drowsy_event[alert]) else NA_real_,
       n_videos = nrow(per_video), n_people = length(unique(per_video$participant_code)))
}
