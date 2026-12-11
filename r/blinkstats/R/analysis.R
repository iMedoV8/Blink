# r/blinkstats/R/analysis.R
# The analyses the brief asks for (statistics.md section 8). Episodes ALWAYS come from `events`.

#' Events per valid hour with an exact Poisson 95% interval
rate_per_hour <- function(n_events, valid_hours) {
  ci <- stats::poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(n = n_events, hours = valid_hours, rate = n_events / valid_hours,
             lower = ci[1], upper = ci[2])
}

# Session metadata is optional for callers passing events they have already scoped.
analysis_sessions <- function(sessions, session_type) {
  if (!"session_type" %in% names(sessions)) return(sessions)
  sessions[sessions$session_type %in% session_type, , drop = FALSE]
}

# A saved frame represents time until the next one, capped at the typical sampling interval
# so camera interruptions do not add valid time. The last frame gets one sampling interval.
observation_spans <- function(obs) {
  pieces <- lapply(split(seq_len(nrow(obs)), obs$session_id), function(idx) {
    d <- obs[idx[order(obs$t_ms[idx])], , drop = FALSE]
    gaps <- diff(d$t_ms)
    cadence <- if (any(gaps > 0)) stats::median(gaps[gaps > 0]) else 0
    d$span_ms <- pmin(c(gaps, cadence), cadence)
    d$is_setup <- if (is.null(d$setup_step)) FALSE else !is.na(d$setup_step)
    d
  })
  if (length(pieces)) return(do.call(rbind, pieces))
  transform(obs, span_ms = numeric(0), is_setup = logical(0))
}

analysis_events <- function(events, sessions, spans) {
  if (!is.null(sessions)) events <- events[events$session_id %in% sessions$session_id, , drop = FALSE]
  if (is.null(spans) || !any(spans$is_setup)) return(events)
  setup <- split(spans[spans$is_setup, , drop = FALSE], spans$session_id[spans$is_setup])
  in_setup <- vapply(seq_len(nrow(events)), function(i) {
    start <- events$start_t_ms[i]
    if (is.na(start)) return(FALSE)
    s <- setup[[events$session_id[i]]]
    any(start >= s$t_ms & start < s$t_ms + s$span_ms)
  }, logical(1))
  events[!in_setup, , drop = FALSE]
}

#' Count and median duration (with quartiles) per session and behaviour
episode_summary <- function(events, sessions = NULL, obs = NULL, session_type = "study") {
  events <- analysis_events(events, analysis_sessions(sessions, session_type),
                            if (!is.null(obs)) observation_spans(obs))
  events <- events[is.finite(events$duration_ms), , drop = FALSE]
  groups <- split(events, list(events$session_id, events$behavior), drop = TRUE)
  do.call(rbind, lapply(groups, function(g) data.frame(
    session_id = g$session_id[1], behavior = g$behavior[1], n = nrow(g),
    median_s = stats::median(g$duration_ms) / 1000,
    q1_s = stats::quantile(g$duration_ms, 0.25, names = FALSE) / 1000,
    q3_s = stats::quantile(g$duration_ms, 0.75, names = FALSE) / 1000)))
}

#' Episodes per valid hour for each risky behaviour. Supply saved observations to remove set-up.
rates_by_behaviour <- function(events, sessions, obs = NULL, session_type = "study") {
  usable <- analysis_sessions(sessions, session_type)
  spans <- if (!is.null(obs)) observation_spans(obs[obs$session_id %in% usable$session_id, ])
  if (!is.null(spans) && any(spans$is_setup)) {
    setup <- spans[spans$is_setup & !is.na(spans$visibility) & spans$visibility > 0, ]
    setup_seconds <- tapply(setup$span_ms / 1000, setup$session_id, sum)[usable$session_id]
    usable$valid_seconds <- usable$valid_seconds - ifelse(is.na(setup_seconds), 0, setup_seconds)
  }
  usable <- usable[is.finite(usable$valid_seconds) & usable$valid_seconds > 0, , drop = FALSE]
  events <- analysis_events(events, usable, spans)
  hours <- sum(usable$valid_seconds) / 3600
  if (hours == 0) return(NULL)
  states <- setdiff(BLINK_STATES, "Normal")
  do.call(rbind, lapply(states, function(state)
    cbind(behavior = state, rate_per_hour(sum(events$behavior %in% state), hours))))
}

#' Compare dim vs bright event rates within people, using exposure from their trial blocks.
compare_lighting <- function(events, sessions, trials, obs) {
  study <- analysis_sessions(sessions, "study")
  study <- study[!is.na(study$participant_code), , drop = FALSE]
  spans <- observation_spans(obs[obs$session_id %in% study$session_id, , drop = FALSE])
  events <- analysis_events(events, study, spans)
  visible <- spans[!spans$is_setup & !is.na(spans$visibility) & spans$visibility > 0, ]
  states <- setdiff(BLINK_STATES, "Normal")
  trials <- trials[trials$session_id %in% study$session_id, , drop = FALSE]
  trial_groups <- split(trials, trials$session_id)
  blocks <- do.call(rbind, lapply(trial_groups, function(tr) {
    tr <- tr[order(tr$start_t_ms), ]
    # Consecutive trials in the same light define a block, including the rests between them.
    runs <- rle(tr$lighting)$lengths
    block_id <- rep(seq_along(runs), runs)
    id <- tr$session_id[1]
    v <- visible[visible$session_id == id, , drop = FALSE]
    ev <- events[events$session_id == id, , drop = FALSE]
    person <- study$participant_code[match(id, study$session_id)]
    do.call(rbind, lapply(split(tr, block_id), function(b) {
      light <- b$lighting[1]
      if (!light %in% c("bright", "dim")) return(NULL)
      start <- min(b$start_t_ms)
      end <- max(b$end_t_ms)
      # Clip exposure at both boundaries. Assign each event once, by its start.
      valid_ms <- sum(pmax(0, pmin(v$t_ms + v$span_ms, end) - pmax(v$t_ms, start)))
      if (valid_ms <= 0) return(NULL)
      onset <- ev$start_t_ms >= start & ev$start_t_ms < end
      data.frame(person = person, lighting = light, behaviour = states, hours = valid_ms / 3.6e6,
                 count = tabulate(match(ev$behavior[which(onset)], states), nbins = length(states)))
    }))
  }))
  do.call(rbind, lapply(states, function(state) {
    row <- data.frame(behaviour = state, rate_ratio = NA_real_, lower = NA_real_, upper = NA_real_,
                      n_people = 0L, method = NA_character_, note = "Too few events to estimate a rate ratio.")
    if (is.null(blocks)) return(row)
    d <- stats::aggregate(cbind(count, hours) ~ person + lighting,
                          blocks[blocks$behaviour == state, ], sum)
    d <- d[d$hours > 0, , drop = FALSE]
    paired <- names(which(table(d$person) == 2L))
    d <- d[d$person %in% paired, , drop = FALSE]
    if (length(paired) < 2L) {
      row$n_people <- length(paired)
      row$note <- "Fewer than two people with valid time in both lights."
      return(row)
    }
    # People with zero events in both lights have no information about a rate ratio.
    informative <- unique(d$person[d$count > 0])
    d <- d[d$person %in% informative, , drop = FALSE]
    row$n_people <- length(informative)
    if (length(informative) < 2L || length(unique(d$lighting[d$count > 0])) < 2L) return(row)
    d$lighting <- factor(d$lighting, levels = c("bright", "dim"))
    fit <- stats::glm(count ~ lighting + person + offset(log(hours)), stats::poisson(), data = d)
    dispersion <- sum(stats::residuals(fit, type = "pearson")^2) / stats::df.residual(fit)
    method <- "Poisson"
    if (is.finite(dispersion) && dispersion > 1) {
      fit <- stats::update(fit, family = stats::quasipoisson())
      method <- "quasi-Poisson"
    }
    coef <- summary(fit)$coefficients["lightingdim", ]
    if (!isTRUE(fit$converged) || !all(is.finite(coef[1:2]))) return(row)
    critical <- if (method == "Poisson") stats::qnorm(.975) else stats::qt(.975, stats::df.residual(fit))
    row[c("rate_ratio", "lower", "upper")] <- as.list(exp(coef[1] + c(0, -1, 1) * critical * coef[2]))
    row$method <- method
    row$note <- NA_character_
    row
  }))
}

#' Use compare_lighting() with trial blocks and saved observations
compare_sessions <- function(...) {
  .Deprecated("compare_lighting")
  compare_lighting(...)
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
brief_time_summary <- function(obs, events, sessions, B = 2000, session_type = "study") {
  states <- c(BLINK_STATES, "Unknown")
  sessions <- analysis_sessions(sessions, session_type)
  spans <- observation_spans(obs[obs$session_id %in% sessions$session_id, , drop = FALSE])
  events <- analysis_events(events, sessions, spans)
  visible <- spans[!spans$is_setup & !is.na(spans$visibility) & spans$visibility > 0, , drop = FALSE]
  visible$seconds <- visible$span_ms / 1000
  shares <- minutes <- NULL
  if (nrow(visible) && sum(visible$seconds) > 0) {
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
