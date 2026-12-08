# r/blinkstats/R/hypotheses.R
#' H1 (statistics.md section 7): one row per person with false alarms per Normal hour and
#' recall, for each version. Wilcoxon signed-rank on personal minus population.
h1_per_person <- function(personal, population) {
  both <- merge(personal, population, by = "participant_code",
                suffixes = c("_personal", "_population"))
  d <- data.frame(participant_code = both$participant_code,
                  false_diff = both$false_per_normal_hour_personal -
                    both$false_per_normal_hour_population,
                  recall_diff = both$recall_personal - both$recall_population)
  nonzero <- d$false_diff[d$false_diff != 0]           # a person with 0 - 0 says nothing
  ties <- anyDuplicated(abs(nonzero)) > 0
  test <- stats::wilcox.test(nonzero, alternative = "less", exact = !ties, correct = TRUE)
  list(per_person = d, n_people = nrow(d), n_zero = sum(d$false_diff == 0),
       test = test, p_exact = !ties,
       mean_false_diff = mean(d$false_diff),
       false_diff_ci = cluster_boot_ci(d, function(x) mean(x$false_diff)),
       recall_diff_ci = cluster_boot_ci(d, function(x) mean(x$recall_diff)))
}

#' Each person's event scores, with the event settings chosen without them (nested LOPO)
per_person_scores <- function(window_probs, trials, fold_events, states) {
  do.call(rbind, lapply(names(fold_events), function(p) {
    e <- fold_events[[p]]
    s <- event_scores(window_probs[window_probs$participant_code == p, ],
                      trials[trials$participant_code == p, ], states,
                      e$enter_prob, e$exit_prob, e$min_event_ms)
    data.frame(participant_code = p, false_per_normal_hour = s[["false_per_normal_hour"]],
               recall = s[["recall"]])
  }))
}

#' Report the signed-rank result consistently in the paper and dashboard.
h1_test_note <- function(h1) {
  if (is.null(h1$test)) return("All paired false-alarm differences are zero.")
  sprintf("One-sided Wilcoxon signed-rank test (%s), p = %.3g.",
          if (isTRUE(h1$p_exact)) "exact" else "normal approximation",
          h1$test$p.value)
}
