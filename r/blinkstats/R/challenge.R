# r/blinkstats/R/challenge.R
#' Challenge Mode: accuracy with its exact interval and the Beta posterior
challenge_score <- function(correct, prior_a = 1, prior_b = 1) {   # flat prior (D-020): keep 1, 1
  x <- sum(correct); n <- length(correct)
  list(accuracy = x / n,
       exact_ci = stats::binom.test(x, n)$conf.int,                 # Clopper-Pearson
       posterior = c(a = prior_a + x, b = prior_b + n - x),
       credible = stats::qbeta(c(0.025, 0.975), prior_a + x, prior_b + n - x))
}
