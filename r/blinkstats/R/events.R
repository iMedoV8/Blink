#' Events from one state's window probabilities, the same rule as Python's EventTracker
events_from_probs <- function(t_ms, prob, enter, exit, min_ms) {
  starts <- c(); ends <- c(); above <- NA; open <- NA
  for (i in seq_along(t_ms)) {
    p <- prob[i]; t <- t_ms[i]
    if (is.na(p)) next                                  # no face: change nothing
    if (is.na(open)) {
      if (p >= enter) {
        if (is.na(above)) above <- t
        if (t - above >= min_ms) open <- above          # backdated to the real start
      } else {
        above <- NA
      }
    } else if (p < exit) {
      starts <- c(starts, open); ends <- c(ends, t); open <- NA; above <- NA
    }
  }
  if (!is.na(open)) { starts <- c(starts, open); ends <- c(ends, max(t_ms)) }
  data.frame(start_t_ms = as.numeric(starts), end_t_ms = as.numeric(ends))
}

#' The opening cut-off of one state: its own when R chose one, otherwise the shared one
enter_for <- function(events, state) {
  own <- events$enter_by_state[[state]]
  if (is.null(own)) events$enter_prob else own
}

#' Label windows from the trials: the instructed behaviour inside a trial (after skip_ms),
#' Normal in the rest between two trials, otherwise dropped. Excluded trials are dropped.
label_windows <- function(windows, trials, skip_ms = 500) {
  windows$state <- NA_character_
  for (s in unique(trials$session_id)) {
    tr <- trials[trials$session_id == s, ]
    tr <- tr[order(tr$start_t_ms), ]
    here <- windows$session_id == s
    for (i in seq_len(nrow(tr))) {
      inside <- here & windows$t_end_ms > tr$start_t_ms[i] + skip_ms &
        windows$t_end_ms <= tr$end_t_ms[i]
      windows$state[inside] <- if (tr$excluded[i] == 1) NA else tr$instructed[i]
      if (i < nrow(tr)) {
        rest <- here & windows$t_end_ms > tr$end_t_ms[i] + skip_ms &
          windows$t_end_ms <= tr$start_t_ms[i + 1]
        windows$state[rest] <- "Normal"
      }
    }
  }
  windows[!is.na(windows$state), ]
}

#' Event-level F1, recall and false events per Normal hour for one choice of event settings.
#' Normal time = the Normal blocks and Normal trials (statistics.md section 5); rests are left out.
event_scores <- function(window_probs, trials, states, enter_prob, exit_prob, min_event_ms) {
  overlaps <- function(start, end, b) any(start < b$end_t_ms & end > b$start_t_ms)
  matches <- function(a, b) vapply(seq_len(nrow(a)), function(i)
    overlaps(a$start_t_ms[i], a$end_t_ms[i], b), logical(1))
  starts_in <- function(a, b) vapply(seq_len(nrow(a)), function(i)
    any(a$start_t_ms[i] >= b$start_t_ms & a$start_t_ms[i] < b$end_t_ms), logical(1))
  tp <- 0; n_pred <- 0; found <- 0; n_true <- 0; false_normal <- 0
  ok <- trials[trials$excluded == 0 & trials$session_id %in% window_probs$session_id, ]
  for (s in unique(window_probs$session_id)) {
    w <- window_probs[window_probs$session_id == s, ]
    tr <- ok[ok$session_id == s, ]
    for (k in setdiff(states, "Normal")) {
      ev <- events_from_probs(w$t_end_ms, w[[k]], enter_prob, exit_prob, min_event_ms)
      truth <- tr[tr$instructed == k, ]
      n_pred <- n_pred + nrow(ev); n_true <- n_true + nrow(truth)
      correct <- matches(ev, truth)
      tp <- tp + sum(correct); found <- found + sum(matches(truth, ev))
      false_normal <- false_normal + sum(starts_in(ev, tr[tr$instructed == "Normal", ]))
    }
  }
  normal_hours <- sum((ok$end_t_ms - ok$start_t_ms)[ok$instructed == "Normal"]) / 3.6e6
  precision <- tp / n_pred; recall <- found / n_true
  c(f1 = if (tp == 0) 0 else 2 * precision * recall / (precision + recall), recall = recall,
    false_per_normal_hour = false_normal / normal_hours)
}
