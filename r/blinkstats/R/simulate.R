# Monte-Carlo driver simulator (base R only).
# A semi-Markov generative model of driver behavior. It produces 10 Hz feature streams that match
# the `observations` table, plus the true episodes. Used for pipeline tests with known truth,
# the sample-size (CI width) simulation and demo data before any real sessions exist.

BEHAVIORS <- c("Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking")

#' Default simulation parameters (all on the 10 Hz scale; durations in seconds)
#' @export
sim_params <- function() {
  list(
    hz = 10,
    # Probability of leaving Normal for each risky state, per second of Normal time.
    # The drowsy hazard grows linearly with fatigue over the session.
    exit_rate = c(Drowsy = 0.004, Distracted = 0.010, `Using Phone` = 0.004,
                  Eating = 0.002, Drinking = 0.003),
    fatigue_slope = 1.5,                 # drowsy hazard multiplier at session end = 1 + slope
    # Episode durations: gamma(shape, mean)
    dur_mean  = c(Drowsy = 3.0, Distracted = 2.5, `Using Phone` = 8.0, Eating = 6.0, Drinking = 4.0),
    dur_shape = 3,
    # Participant-level variation
    ear_open_mu = 0.30, ear_open_between_sd = 0.03, ear_within_sd = 0.015,
    ear_closed_mu = 0.10,
    blink_rate_per_min = 15, blink_dur_s = 0.15,
    drowsy_closure_prob = 0.7,          # share of a drowsy episode with eyes closed
    yaw_sd = 4, distracted_yaw = 35, phone_pitch = -25, drink_pitch = 15,
    missing_prob = 0.02                 # frames with no face (NA features, state Unknown)
  )
}

.rgamma_mean <- function(n, mean, shape) rgamma(n, shape = shape, rate = shape / mean)

#' Simulate one session
#' @param duration_s session length in seconds
#' @param participant participant code
#' @param params list from sim_params()
#' @param seed optional RNG seed
#' @param states optional state per observation, including Unknown for missing faces;
#'   its length sets the session duration when supplied
#' @return list(observations, events, truth, participant_effects)
#' @export
simulate_session <- function(duration_s = 600, participant = "SIM01", session_id = "SIM-S01",
                             params = sim_params(), seed = NULL, states = NULL) {
  if (!is.null(seed)) set.seed(seed)
  p <- params
  n <- if (is.null(states)) as.integer(duration_s * p$hz) else length(states)
  dt <- 1 / p$hz

  # --- 1. latent behavior sequence (semi-Markov) ---
  if (is.null(states)) {
    state <- character(n)
    i <- 1L
    while (i <= n) {
      frac <- (i - 1) / n
      rates <- p$exit_rate
      rates["Drowsy"] <- rates["Drowsy"] * (1 + p$fatigue_slope * frac)
      total <- sum(rates)
      normal_len <- max(1L, as.integer(ceiling(rexp(1, total) * p$hz)))
      end <- min(n, i + normal_len - 1L)
      state[i:end] <- "Normal"
      i <- end + 1L
      if (i > n) break
      nxt <- sample(names(rates), 1, prob = rates)
      ep_len <- max(1L, as.integer(round(.rgamma_mean(1, p$dur_mean[[nxt]], p$dur_shape) * p$hz)))
      end <- min(n, i + ep_len - 1L)
      state[i:end] <- nxt
      i <- end + 1L
    }
  } else {
    if (!is.character(states) || n == 0L || any(!states %in% c(BEHAVIORS, "Unknown"))) {
      stop("states must be a non-empty character vector of Blink states", call. = FALSE)
    }
    state <- states
  }

  # --- 2. emissions ---
  ear_open <- rnorm(1, p$ear_open_mu, p$ear_open_between_sd)
  blink_p <- p$blink_rate_per_min / 60 * dt
  blink_len <- max(1L, round(p$blink_dur_s * p$hz))
  closed <- logical(n)
  starts <- which(runif(n) < blink_p)
  for (s in starts) closed[s:min(n, s + blink_len - 1L)] <- TRUE
  drowsy <- state == "Drowsy"
  closed[drowsy] <- closed[drowsy] | runif(sum(drowsy)) < p$drowsy_closure_prob

  ear <- ifelse(closed, rnorm(n, p$ear_closed_mu, 0.02), rnorm(n, ear_open, p$ear_within_sd))
  ear_l <- pmax(0, ear + rnorm(n, 0, 0.005))
  ear_r <- pmax(0, ear + rnorm(n, 0, 0.005))

  yaw <- rnorm(n, 0, p$yaw_sd)
  dist <- state == "Distracted"
  yaw[dist] <- sample(c(-1, 1), 1) * p$distracted_yaw + rnorm(sum(dist), 0, 6)
  pitch <- rnorm(n, 0, 3)
  pitch[state == "Using Phone"] <- p$phone_pitch + rnorm(sum(state == "Using Phone"), 0, 5)
  pitch[state == "Drinking"]   <- p$drink_pitch + rnorm(sum(state == "Drinking"), 0, 4)
  pitch[drowsy] <- pitch[drowsy] - abs(rnorm(sum(drowsy), 8, 4))       # head drooping

  mar <- rnorm(n, 0.15, 0.03)
  mar[state == "Eating"] <- 0.35 + 0.15 * sin(2 * pi * 1.5 * seq_len(sum(state == "Eating")) * dt)

  hand_mouth <- runif(n, 0.4, 0.9)
  hm <- state %in% c("Eating", "Drinking")
  hand_mouth[hm] <- runif(sum(hm), 0.02, 0.12)
  hand_ear <- runif(n, 0.4, 0.9)
  hand_ear[state == "Using Phone"] <- runif(sum(state == "Using Phone"), 0.05, 0.4)

  obj_class <- rep(NA_character_, n)
  obj_class[state == "Using Phone"] <- "cell phone"
  obj_class[state == "Drinking"] <- "bottle"
  obj_class[state == "Eating"] <- "sandwich"
  obj_score <- ifelse(is.na(obj_class), NA_real_, runif(n, 0.4, 0.95))

  # --- 3. missing face frames ---
  miss <- if (is.null(states)) runif(n) < p$missing_prob else state == "Unknown"
  ear_l[miss] <- NA; ear_r[miss] <- NA; ear[miss] <- NA; mar[miss] <- NA
  yaw[miss] <- NA; pitch[miss] <- NA
  observed_state <- ifelse(miss, "Unknown", state)

  obs <- data.frame(
    session_id = session_id, t_ms = as.integer(round((seq_len(n) - 1) * dt * 1000)),
    ear_l = ear_l, ear_r = ear_r, ear_avg = (ear_l + ear_r) / 2, mar = mar,
    yaw_deg = yaw, pitch_deg = pitch, hand_mouth_d = hand_mouth, hand_ear_d = hand_ear,
    obj_class = obj_class, obj_score = obj_score,
    visibility = ifelse(miss, 0, runif(n, 0.85, 1)),
    true_state = observed_state, stringsAsFactors = FALSE
  )

  list(observations = obs,
       events = episodes_from_states(state, obs$t_ms, session_id),
       truth = state,
       participant_effects = list(participant = participant, ear_open = ear_open))
}

#' Turn a per-frame state vector into one row per risky episode (counted once, with duration)
#' @export
episodes_from_states <- function(state, t_ms, session_id = NA_character_) {
  r <- rle(state)
  ends <- cumsum(r$lengths)
  starts <- ends - r$lengths + 1L
  keep <- r$values != "Normal" & r$values != "Unknown"
  if (!any(keep)) {
    return(data.frame(session_id = character(), behavior = character(), start_t_ms = integer(),
                      end_t_ms = integer(), duration_ms = integer()))
  }
  step <- if (length(t_ms) > 1) t_ms[2] - t_ms[1] else 0L
  data.frame(session_id = session_id, behavior = r$values[keep],
             start_t_ms = t_ms[starts[keep]], end_t_ms = t_ms[ends[keep]] + step,
             duration_ms = t_ms[ends[keep]] + step - t_ms[starts[keep]],
             stringsAsFactors = FALSE)
}

#' Simulate a whole study: n participants x sessions, with participant-level random effects
#' @export
simulate_study <- function(n_participants = 10, duration_s = 600, params = sim_params(), seed = NULL) {
  if (!is.null(seed)) set.seed(seed)
  sims <- lapply(seq_len(n_participants), function(k) {
    code <- sprintf("SIM%02d", k)
    simulate_session(duration_s, participant = code, session_id = paste0(code, "-S01"), params = params)
  })
  list(observations = do.call(rbind, lapply(sims, `[[`, "observations")),
       events = do.call(rbind, lapply(sims, `[[`, "events")),
       participants = do.call(rbind, lapply(sims, function(s) as.data.frame(s$participant_effects))))
}
