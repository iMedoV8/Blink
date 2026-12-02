# The analyses the brief asks for (statistics.md section 8), and the Black Box window.
# Episodes ALWAYS come from the `events` table (one row per episode), never from observation rows.
# Exposure is `sessions.valid_seconds` (time with a visible face).

RISKY_BEHAVIORS <- c("Drowsy", "Distracted", "Using Phone", "Eating", "Drinking")

# The people to resample for intervals: participant_code when known, else the session.
.cluster_of <- function(sessions) {
  if ("participant_code" %in% names(sessions)) sessions$participant_code else sessions$session_id
}

#' Events per valid hour with an exact Poisson 95% interval
#' @export
rate_per_hour <- function(n_events, valid_hours) {
  ci <- stats::poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(n = n_events, hours = valid_hours, rate = n_events / valid_hours,
             lower = ci[1], upper = ci[2])
}

#' Count and median duration (with quartiles) per session and behaviour.
#' Open events (no end yet) are counted once; their duration is left out and counted in n_open.
#' @export
episode_summary <- function(events) {
  groups <- split(events, list(events$session_id, events$behavior), drop = TRUE)
  out <- do.call(rbind, lapply(groups, function(g) {
    d <- g$duration_ms[!is.na(g$duration_ms)] / 1000
    q <- if (length(d)) stats::quantile(d, c(0.25, 0.5, 0.75), names = FALSE) else rep(NA_real_, 3)
    data.frame(session_id = g$session_id[1], behavior = g$behavior[1], n = nrow(g),
               n_open = sum(is.na(g$duration_ms)), median_s = q[2], q1_s = q[1], q3_s = q[3])
  }))
  if (is.null(out)) {
    return(data.frame(session_id = character(), behavior = character(), n = integer(),
                      n_open = integer(), median_s = numeric(), q1_s = numeric(), q3_s = numeric()))
  }
  rownames(out) <- NULL
  out[order(out$session_id, out$behavior), ]
}

#' Episodes per valid hour for each risky behaviour, over all sessions.
#' A behaviour with no episodes is kept, with rate 0 and its exact interval.
#' @export
rates_by_behaviour <- function(events, sessions) {
  hours <- sum(sessions$valid_seconds, na.rm = TRUE) / 3600
  n <- table(factor(events$behavior, levels = RISKY_BEHAVIORS))
  do.call(rbind, lapply(RISKY_BEHAVIORS, function(b)
    cbind(behavior = b, rate_per_hour(as.vector(n[[b]]), hours))))
}

#' Frequency and share of valid time for each behaviour.
#' per_session: episodes and share of the session's valid time per behaviour (zeros kept).
#' overall: the mean share across sessions with a 95% bootstrap interval that resamples people.
#' @export
behaviour_share <- function(events, sessions, n_boot = 2000, seed = NULL) {
  grid <- expand.grid(behavior = RISKY_BEHAVIORS, session_id = sessions$session_id,
                      stringsAsFactors = FALSE)
  key <- paste(events$session_id, events$behavior)
  gkey <- paste(grid$session_id, grid$behavior)
  grid$n <- as.vector(table(factor(key, levels = gkey)))
  secs <- tapply(events$duration_ms / 1000, factor(key, levels = gkey), sum, na.rm = TRUE)
  secs[is.na(secs)] <- 0
  grid$seconds <- as.vector(secs)
  grid$share <- grid$seconds / sessions$valid_seconds[match(grid$session_id, sessions$session_id)]
  grid$cluster <- .cluster_of(sessions)[match(grid$session_id, sessions$session_id)]

  if (!is.null(seed)) set.seed(seed)
  people <- unique(grid$cluster)
  overall <- do.call(rbind, lapply(RISKY_BEHAVIORS, function(b) {
    g <- grid[grid$behavior == b, ]
    by_person <- split(g$share, g$cluster)[people]
    boot <- replicate(n_boot, mean(unlist(by_person[sample(people, replace = TRUE)])))
    ci <- stats::quantile(boot, c(0.025, 0.975), names = FALSE, na.rm = TRUE)
    data.frame(behavior = b, episodes = sum(g$n), people = length(people),
               sessions = nrow(g), mean_share = mean(g$share), lower = ci[1], upper = ci[2])
  }))
  list(per_session = grid[c("session_id", "behavior", "n", "seconds", "share")],
       overall = overall)
}

#' When risky behaviour happens: seconds of each behaviour in each minute of each session,
#' from the events' start and end times. Open events are left out.
#' @export
risky_time_by_minute <- function(events) {
  ev <- events[!is.na(events$end_t_ms), ]
  rows <- lapply(seq_len(nrow(ev)), function(i) {
    s <- ev$start_t_ms[i]
    e <- ev$end_t_ms[i]
    minutes <- seq(floor(s / 60000), max(floor(s / 60000), ceiling(e / 60000) - 1))
    overlap <- pmin(e, (minutes + 1) * 60000) - pmax(s, minutes * 60000)
    data.frame(session_id = ev$session_id[i], minute = minutes, behavior = ev$behavior[i],
               risky_s = pmax(overlap, 0) / 1000)
  })
  if (!length(rows)) {
    return(data.frame(session_id = character(), minute = numeric(), behavior = character(),
                      risky_s = numeric()))
  }
  d <- do.call(rbind, rows)
  out <- stats::aggregate(risky_s ~ session_id + minute + behavior, data = d, FUN = sum)
  out[order(out$session_id, out$minute, out$behavior), ]
}

#' Heat map of risky time per minute: mean seconds per session, by behaviour and minute
#' @export
plot_risky_heatmap <- function(minutes, n_sessions = length(unique(minutes$session_id))) {
  d <- stats::aggregate(risky_s ~ minute + behavior, data = minutes, FUN = sum)
  d$mean_s <- d$risky_s / max(n_sessions, 1)
  ggplot2::ggplot(d, ggplot2::aes(minute, behavior, fill = mean_s)) +
    ggplot2::geom_tile() +
    ggplot2::scale_fill_gradient(low = "#F2F2F2", high = "#C62828",
                                 name = "Seconds per\nsession") +
    ggplot2::labs(x = "Minute of the session", y = NULL,
                  title = "When risky behaviour happens") +
    ggplot2::theme_minimal()
}

#' Confidence per behaviour: the events' peak probability (n, how many missing, median, quartiles)
#' @export
confidence_summary <- function(events) {
  do.call(rbind, lapply(RISKY_BEHAVIORS, function(b) {
    p <- events$peak_prob[events$behavior == b]
    q <- if (any(!is.na(p))) stats::quantile(p, c(0.25, 0.5, 0.75), names = FALSE, na.rm = TRUE)
         else rep(NA_real_, 3)
    data.frame(behavior = b, n = length(p), n_missing = sum(is.na(p)),
               median = q[2], q1 = q[1], q3 = q[3])
  }))
}

#' Box plots of the events' peak probability per behaviour
#' @export
plot_confidence <- function(events) {
  d <- events[!is.na(events$peak_prob), ]
  ggplot2::ggplot(d, ggplot2::aes(behavior, peak_prob)) +
    ggplot2::geom_boxplot() +
    ggplot2::coord_cartesian(ylim = c(0, 1)) +
    ggplot2::labs(x = NULL, y = "Peak probability during the event",
                  title = "Confidence per behaviour",
                  caption = sprintf("%d events; %d without a peak probability",
                                    nrow(d), sum(is.na(events$peak_prob)))) +
    ggplot2::theme_minimal()
}

#' Do sessions in dim light have more events per hour? Poisson regression with exposure.
#' Quasi-Poisson when the counts vary more than Poisson allows. Rate ratios with Wald intervals.
#' @export
compare_sessions <- function(events, sessions, behavior) {
  n <- table(factor(events$session_id[events$behavior == behavior], levels = sessions$session_id))
  d <- data.frame(sessions, n = as.vector(n))
  fit <- stats::glm(n ~ lighting + offset(log(valid_seconds / 3600)),
                    family = stats::poisson, data = d)
  dispersion <- sum(stats::residuals(fit, type = "pearson")^2) / stats::df.residual(fit)
  if (is.finite(dispersion) && dispersion > 1) {
    fit <- stats::update(fit, family = stats::quasipoisson)   # more spread than Poisson allows
  }
  rr <- exp(cbind(ratio = stats::coef(fit), stats::confint.default(fit)))
  colnames(rr) <- c("ratio", "lower", "upper")
  list(fit = fit, dispersion = dispersion, rate_ratios = rr)
}

#' Every analysis the brief asks for, from the list load_blink() returns (events, sessions)
#' @export
brief_analyses <- function(data, n_boot = 2000, seed = 1) {
  ev <- data$events
  ss <- data$sessions
  compare <- list()
  if (length(unique(stats::na.omit(ss$lighting))) >= 2) {
    for (b in intersect(RISKY_BEHAVIORS, unique(ev$behavior))) {
      compare[[b]] <- compare_sessions(ev, ss, b)
    }
  }
  list(share = behaviour_share(ev, ss, n_boot = n_boot, seed = seed),
       episodes = episode_summary(ev),
       rates = rates_by_behaviour(ev, ss),
       risky_minutes = risky_time_by_minute(ev),
       confidence = confidence_summary(ev),
       compare = compare)
}

#' The Black Box: one session's measurements from `seconds` before an event to `seconds` after it.
#' An open event (no end yet) runs to its session's last row.
#' @export
event_window <- function(obs, event, seconds = 10) {
  pad <- seconds * 1000
  mine <- obs[obs$session_id == event$session_id, ]
  end <- if (is.na(event$end_t_ms)) max(mine$t_ms) else event$end_t_ms
  mine[mine$t_ms >= event$start_t_ms - pad & mine$t_ms <= end + pad, ]
}
