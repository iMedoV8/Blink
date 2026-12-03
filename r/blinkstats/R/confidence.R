# r/blinkstats/R/confidence.R
#' Reliability table: trial predictions grouped by probability, with how often they were right.
#' Each group's 95% interval resamples people (cluster bootstrap), never trials or windows.
reliability_table <- function(prob, correct, person, bins = 5, B = 2000) {
  bin <- cut(prob, breaks = seq(0, 1, length.out = bins + 1), include.lowest = TRUE)
  groups <- split(data.frame(prob, correct, participant_code = person), bin, drop = TRUE)
  do.call(rbind, lapply(groups, function(g) {
    ci <- cluster_boot_ci(g, function(x) mean(x$correct), B = B)
    data.frame(mean_prob = mean(g$prob), share_right = mean(g$correct),
               lower = ci[[1]], upper = ci[[2]], n = nrow(g),
               people = length(unique(g$participant_code)))
  }))
}

#' Brier score: squared gaps summed over the states, averaged over predictions (lower is better)
brier_score <- function(probs, truth, states) {
  outcome <- outer(truth, states, "==") * 1             # 1 in the true state's column, else 0
  mean(rowSums((as.matrix(probs[, states]) - outcome)^2))
}

#' Brier score of a no-skill model that always predicts each state's overall share
brier_no_skill <- function(truth, states) {
  share <- as.vector(table(factor(truth, levels = states))) / length(truth)
  probs <- as.data.frame(matrix(share, nrow = length(truth), ncol = length(states),
                                byrow = TRUE, dimnames = list(NULL, states)))
  brier_score(probs, truth, states)
}

#' The reliability chart (for the dashboard and the paper)
plot_reliability <- function(rel) {
  ggplot2::ggplot(rel, ggplot2::aes(mean_prob, share_right)) +
    ggplot2::geom_abline(linetype = "dashed") +
    ggplot2::geom_pointrange(ggplot2::aes(ymin = lower, ymax = upper)) +
    ggplot2::coord_equal(xlim = c(0, 1), ylim = c(0, 1)) +
    ggplot2::labs(x = "Blink's probability", y = "Share that was right")
}
