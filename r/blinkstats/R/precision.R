# r/blinkstats/R/precision.R
#' Average width of the 95% cluster-bootstrap interval of accuracy, for each study size.
#' mean_acc and acc_sd are GUESSES: update them after the pilot and say so in statistics.md.
ci_width_by_n <- function(n_grid = c(8, 10, 12, 14), reps = 200, trials = 24, mean_acc = 0.8,
                          acc_sd = 0.08, B = 1000, seed = 1) {
  set.seed(seed)
  k <- mean_acc * (1 - mean_acc) / acc_sd^2 - 1        # Beta shape from the mean and SD
  width <- function(n) {
    correct <- stats::rbinom(n, trials, stats::rbeta(n, mean_acc * k, (1 - mean_acc) * k))
    idx <- matrix(sample.int(n, n * B, replace = TRUE), nrow = B)    # B resamples of people
    acc <- rowSums(matrix(correct[idx], nrow = B)) / (n * trials)
    unname(diff(stats::quantile(acc, c(0.025, 0.975))))
  }
  data.frame(n_people = n_grid,
             mean_ci_width = vapply(n_grid, function(n) mean(replicate(reps, width(n))), numeric(1)))
}

# Coverage simulations used by the slow tests and the standalone reproducibility script.
accuracy_coverage <- function(reps = 200, B = 500) {
  set.seed(7)
  replicate(reps, {
    acc_p <- stats::rbeta(10, 16, 4)                  # true mean accuracy 0.8
    trials <- data.frame(participant_code = rep(sprintf("P%02d", 1:10), each = 24),
                         correct = stats::rbinom(240, 1, rep(acc_p, each = 24)))
    ci <- cluster_boot_ci(trials, function(d) mean(d$correct), B = B, seed = sample.int(1e6, 1))
    ci[1] <= 0.8 && 0.8 <= ci[2]
  })
}

outside_auc_coverage <- function(reps = 200, B = 500) {
  set.seed(7)
  # Alert ~ Beta(1, 2), drowsy X ~ Beta(2, 1). AUC = E[2X - X^2] = 5/6.
  true_auc <- 5 / 6
  replicate(reps, {
    videos <- data.frame(participant_code = rep(sprintf("UTA-%02d", 1:20), each = 2),
                         state = rep(c("Normal", "Drowsy"), 20),
                         share_drowsy = as.vector(rbind(stats::rbeta(20, 1, 2),
                                                        stats::rbeta(20, 2, 1))))
    ci <- cluster_boot_ci(videos, outside_auc, B = B, seed = sample.int(1e6, 1))
    ci[1] <= true_auc && true_auc <= ci[2]
  })
}
