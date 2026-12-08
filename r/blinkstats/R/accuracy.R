# r/blinkstats/R/accuracy.R
# Fair accuracy (statistics.md section 5): leave-one-person-out, per trial, intervals over people.

#' Window probabilities, each from a model that never saw that person
lopo_predict <- function(windows, states, feature_names, trainer = train_model) {
  people <- unique(windows$participant_code)
  keep <- intersect(c("participant_code", "session_id", "t_end_ms", "state"), names(windows))
  pieces <- lapply(people, function(p) {
    model <- trainer(windows[windows$participant_code != p, ], states, feature_names)
    test <- windows[windows$participant_code == p, ]
    cbind(test[keep], predict_probs(model, test))
  })
  do.call(rbind, pieces)
}

#' One answer per trial: the highest mean probability, ignoring the first half second.
#' Unknown (and NA probabilities) when fewer than half the trial's windows had a visible face.
#' Also returns each state's mean probability over the trial (for the confidence check).
trial_predictions <- function(window_probs, trials, states, step_ms, skip_ms = 500) {
  rows <- lapply(seq_len(nrow(trials)), function(i) {
    tr <- trials[i, ]
    w <- window_probs[window_probs$session_id == tr$session_id &
                        window_probs$t_end_ms > tr$start_t_ms + skip_ms &
                        window_probs$t_end_ms <= tr$end_t_ms, states, drop = FALSE]
    expected <- (tr$end_t_ms - tr$start_t_ms - skip_ms) / step_ms
    if (nrow(w) < expected / 2) {
      m <- stats::setNames(rep(NA_real_, length(states)), states)
      return(data.frame(as.list(m), predicted = "Unknown", check.names = FALSE))
    }
    m <- colMeans(w)
    data.frame(as.list(m), predicted = states[which.max(m)], check.names = FALSE)
  })
  cbind(trials[c("trial_id", "session_id", "instructed")], do.call(rbind, rows))
}

#' Confusion matrix, accuracy (with Unknown counted as wrong and with Unknown excluded),
#' the Unknown count, and precision / recall / F1 per state.
accuracy_table <- function(pred, states) {
  cm <- table(true = factor(pred$instructed, levels = states),
              predicted = factor(pred$predicted, levels = c(states, "Unknown")))
  correct <- diag(cm[, states, drop = FALSE])
  precision <- correct / colSums(cm[, states, drop = FALSE])
  recall <- correct / rowSums(cm)
  list(confusion = cm, accuracy = sum(correct) / sum(cm),
       accuracy_known = sum(correct) / sum(cm[, states, drop = FALSE]),
       n_unknown = sum(cm[, "Unknown"]),
       by_state = data.frame(state = states, precision = as.vector(precision),
                             recall = as.vector(recall),
                             f1 = as.vector(2 * precision * recall / (precision + recall))))
}

#' 95% interval for any metric, resampling PEOPLE (all their trials together)
cluster_boot_ci <- function(trials, metric, B = 2000, seed = 1) {
  set.seed(seed)
  people <- unique(trials$participant_code)
  stats <- replicate(B, {
    pick <- sample(people, replace = TRUE)
    resample <- do.call(rbind, lapply(pick, function(p) trials[trials$participant_code == p, ]))
    metric(resample)
  })
  stats::quantile(stats, c(0.025, 0.975), na.rm = TRUE)
}

#' Percentile intervals for precision and recall, resampling complete people.
accuracy_intervals_by_state <- function(pred, states, B = 2000, seed = 1) {
  counts <- lapply(split(pred, pred$participant_code), function(d) {
    cm <- accuracy_table(d, states)$confusion
    cbind(correct = diag(cm[, states, drop = FALSE]),
          predicted = colSums(cm[, states, drop = FALSE]), actual = rowSums(cm))
  })
  set.seed(seed)
  n <- length(counts)
  weights <- replicate(B, tabulate(sample.int(n, n, replace = TRUE), nbins = n))
  sum_draws <- function(key) {
    by_person <- do.call(rbind, lapply(counts, function(x) x[, key]))
    crossprod(weights, by_person)
  }
  intervals <- function(draws) {
    apply(draws, 2, stats::quantile, probs = c(.025, .975), na.rm = TRUE, names = FALSE)
  }
  correct <- sum_draws("correct")
  precision <- intervals(correct / sum_draws("predicted"))
  recall <- intervals(correct / sum_draws("actual"))
  data.frame(precision_lower = precision[1, ], precision_upper = precision[2, ],
             recall_lower = recall[1, ], recall_upper = recall[2, ])
}
