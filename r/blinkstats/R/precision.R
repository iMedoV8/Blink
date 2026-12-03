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
