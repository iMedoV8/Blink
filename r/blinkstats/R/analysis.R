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
  usable <- sessions[is.finite(sessions$valid_seconds) & sessions$valid_seconds > 0,
                     , drop = FALSE]
  events <- events[events$session_id %in% usable$session_id, , drop = FALSE]
  hours <- sum(usable$valid_seconds) / 3600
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

#' Held-out trial accuracy by lighting and missed eating/drinking trials.
condition_results <- function(pred, B = 2000) {
  by_light <- lapply(split(pred, pred$lighting), function(d) {
    acc <- function(x) mean(x$instructed == x$predicted)
    n_people <- length(unique(d$participant_code))
    ci <- if (n_people >= 2L) cluster_boot_ci(d, acc, B = B) else c(NA_real_, NA_real_)
    data.frame(lighting = d$lighting[1], accuracy = acc(d), lower = unname(ci[1]),
               upper = unname(ci[2]), n_trials = nrow(d), n_people = n_people)
  })
  misses <- pred$instructed %in% c("Eating", "Drinking") & pred$instructed != pred$predicted
  list(by_light = do.call(rbind, by_light),
       misses = pred[misses, c("trial_id", "session_id", "lighting", "instructed", "predicted")])
}

#' Shares of visible time per session, with people as the bootstrap clusters.
brief_time_summary <- function(obs, events, sessions, B = 2000) {
  states <- c(BLINK_STATES, "Unknown")
  by_session <- lapply(split(obs, obs$session_id), function(d) {
    d <- d[order(d$t_ms), , drop = FALSE]
    gaps <- diff(d$t_ms)
    cadence <- if (any(gaps > 0)) stats::median(gaps[gaps > 0]) else 0
    d$seconds <- pmin(c(gaps, cadence), cadence) / 1000
    d[d$visibility > 0 & !is.na(d$visibility), , drop = FALSE]
  })
  visible <- do.call(rbind, by_session)
  shares <- minutes <- NULL
  if (nrow(obs) && nrow(visible) && sum(visible$seconds) > 0) {
    matrix <- stats::xtabs(seconds ~ session_id + behavior, transform(
      visible, behavior = factor(primary_state, levels = states)))
    matrix <- matrix[rowSums(matrix) > 0, , drop = FALSE]
    per_session <- as.data.frame.matrix(matrix / rowSums(matrix))
    id <- rownames(per_session)
    people <- sessions$participant_code[match(id, sessions$session_id)]
    # Operator/demo sessions may have no participant. Each such session is its own unit.
    per_session$participant_code <- ifelse(is.na(people), paste0("session:", id), people)
    shares <- do.call(rbind, lapply(states, function(state) {
      estimate <- function(x) mean(x[[state]])
      ci <- cluster_boot_ci(per_session, estimate, B = B)
      data.frame(behavior = state, share = estimate(per_session), left = unname(ci[1]),
                 right = unname(ci[2]), n_sessions = nrow(per_session),
                 n_people = length(unique(stats::na.omit(people))))
    }))
    minutes <- stats::aggregate(
      cbind(risky_seconds, valid_seconds) ~ session_id + minute,
      transform(visible, minute = t_ms %/% 60000L,
                risky_seconds = seconds * (primary_state %in% setdiff(BLINK_STATES, "Normal")),
                valid_seconds = seconds), sum)
  }
  confidence <- events[is.finite(events$peak_prob), c("session_id", "behavior", "peak_prob"),
                       drop = FALSE]
  list(shares = shares, risky_minutes = minutes, confidence = confidence)
}
