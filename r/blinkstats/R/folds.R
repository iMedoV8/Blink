# Fair testing with refitting (statistics.md sections 4 and 5).

#' Leave-one-person-out where EVERYTHING learned from people is refit without the tested
#' person. build(train, test) gets two vectors of participant codes and returns
#' list(train = windows, test = windows): it fits the population and fill values on `train`
#' only, and adds the outside rows (DMD) to the training windows.
lopo_refit <- function(people, build, states, feature_names, trainer = train_model) {
  do.call(rbind, lapply(people, function(p) {
    fold <- build(setdiff(people, p), p)
    if (any(is_outside(fold$test$participant_code))) {
      stop("outside people may only be training data", call. = FALSE)
    }
    model <- trainer(fold$train, states, feature_names)
    cbind(fold$test[c("participant_code", "session_id", "t_end_ms", "state")],
          predict_probs(model, fold$test))
  }))
}

#' The event settings with the best event F1, with at most `max_false` false events per Normal hour
choose_events <- function(window_probs, trials, states, grid, max_false = 1) {
  scores <- t(mapply(function(e, x, m) event_scores(window_probs, trials, states, e, x, m),
                     grid$enter_prob, grid$exit_prob, grid$min_event_ms))
  allowed <- which(scores[, "false_per_normal_hour"] <= max_false)
  if (length(allowed) == 0) allowed <- which.min(scores[, "false_per_normal_hour"])
  as.list(grid[allowed[which.max(scores[allowed, "f1"])], ])
}

#' Nested LOPO: for each tested person, an inner LOPO over the others chooses the event
#' settings, so the tested person never helps choose them.
nested_events <- function(people, build, trials, states, feature_names, grid,
                          trainer = train_model) {
  stats::setNames(lapply(people, function(p) {
    inner <- lopo_refit(setdiff(people, p), build, states, feature_names, trainer)
    choose_events(inner, trials, states, grid)
  }), people)
}
