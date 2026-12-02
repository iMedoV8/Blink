# r/blinkstats/R/analysis.R
# The analyses the brief asks for (statistics.md section 8). Episodes ALWAYS come from `events`.

#' Events per valid hour with an exact Poisson 95% interval
rate_per_hour <- function(n_events, valid_hours) {
  ci <- stats::poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(n = n_events, hours = valid_hours, rate = n_events / valid_hours,
             lower = ci[1], upper = ci[2])
}

#' Count and median duration (with quartiles) per session and behaviour
episode_summary <- function(events) {
  groups <- split(events, list(events$session_id, events$behavior), drop = TRUE)
  do.call(rbind, lapply(groups, function(g) data.frame(
    session_id = g$session_id[1], behavior = g$behavior[1], n = nrow(g),
    median_s = stats::median(g$duration_ms) / 1000,
    q1_s = stats::quantile(g$duration_ms, 0.25, names = FALSE) / 1000,
    q3_s = stats::quantile(g$duration_ms, 0.75, names = FALSE) / 1000)))
}

#' Episodes per valid hour for each behaviour, over all sessions
rates_by_behaviour <- function(events, sessions) {
  hours <- sum(sessions$valid_seconds) / 3600
  do.call(rbind, lapply(split(events, events$behavior), function(g)
    cbind(behavior = g$behavior[1], rate_per_hour(nrow(g), hours))))
}

#' Do sessions in dim light have more events per hour? Poisson regression with exposure
compare_sessions <- function(events, sessions, behavior) {
  n <- table(factor(events$session_id[events$behavior == behavior], levels = sessions$session_id))
  d <- data.frame(sessions, n = as.vector(n))
  fit <- stats::glm(n ~ lighting + offset(log(valid_seconds / 3600)),
                    family = stats::poisson, data = d)
  dispersion <- sum(stats::residuals(fit, type = "pearson")^2) / stats::df.residual(fit)
  if (is.finite(dispersion) && dispersion > 1) {
    fit <- stats::update(fit, family = stats::quasipoisson)   # more spread than Poisson allows
  }
  list(fit = fit, dispersion = dispersion,
       rate_ratios = exp(cbind(ratio = stats::coef(fit), stats::confint.default(fit))))
}

#' The Black Box: the measurements from `seconds` before an event to `seconds` after it
event_window <- function(obs, event, seconds = 10) {
  pad <- seconds * 1000
  end <- if (is.na(event$end_t_ms)) max(obs$t_ms) else event$end_t_ms
  obs[obs$session_id == event$session_id &
        obs$t_ms >= event$start_t_ms - pad & obs$t_ms <= end + pad, ]
}
