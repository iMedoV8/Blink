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
    drowsy_blink_rate_per_min = 62, drowsy_blink_dur_s = 0.42,
    yaw_sd = 4, distracted_yaw = 30, phone_pitch = -17, drink_pitch = 9,
    pose_between_sd = 5,              # differences in habitual head position
    overlap = 0.20,                   # share of risky bouts with weak visible cues
    noise = 1,                        # multiplier for within-person measurement noise
    object_occlusion = 0.25,          # share of object-use bouts with no visible object
    mimic_rate = 0.012,                # Normal-time look-alike movements per second
    missing_prob = 0.02,
    face_loss_rate = 0.012,            # longer camera occlusions per second
    face_loss_s = 1.0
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
#' @param setup_step optional set-up marker per observation (forward / blink / closed)
#' @return list(observations, events, truth, participant_effects)
#' @export
simulate_session <- function(duration_s = 600, participant = "SIM01", session_id = "SIM-S01",
                             params = sim_params(), seed = NULL, states = NULL, setup_step = NULL) {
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

  # Cue strength and object occlusion persist for an entire bout. Some Normal
  # movements look like risky actions, while some scripted actions are barely visible.
  setup <- if (is.null(setup_step)) rep(NA_character_, n) else setup_step
  bouts <- rle(state)
  strength <- ifelse(runif(length(bouts$lengths)) < p$overlap,
                     runif(length(bouts$lengths), .02, .30),
                     runif(length(bouts$lengths), .65, 1.2))
  strength <- rep(strength, bouts$lengths)
  object_visible <- rep(runif(length(bouts$lengths)) >= p$object_occlusion, bouts$lengths)
  cue <- state
  mimics <- which(state == "Normal" & is.na(setup) & runif(n) < p$mimic_rate * dt)
  for (start in mimics) {
    i <- seq.int(start, min(n, start + round(runif(1, 1.5, 3.5) * p$hz)))
    i <- i[state[i] == "Normal" & is.na(setup[i])]
    cue[i] <- sample(c("Distracted", "Using Phone", "Eating", "Drinking"), 1)
    strength[i] <- runif(1, .4, 1)
  }
  drowsy <- (cue == "Drowsy" & is.na(setup)) * strength
  drowsy_prolonged <- rep(runif(length(bouts$lengths)) < 0.55, bouts$lengths)
  dist <- (cue == "Distracted") * strength
  phone <- (cue == "Using Phone") * strength
  drink <- (cue == "Drinking") * strength
  eat <- (cue == "Eating") * strength

  ear_open <- rnorm(1, p$ear_open_mu, p$ear_open_between_sd)
  yaw_offset <- rnorm(1, 0, p$pose_between_sd)
  pitch_offset <- rnorm(1, 0, p$pose_between_sd)
  blink_p <- (p$blink_rate_per_min + drowsy * (p$drowsy_blink_rate_per_min - p$blink_rate_per_min)) / 60 * dt
  blink_s <- p$blink_dur_s + drowsy * (p$drowsy_blink_dur_s - p$blink_dur_s)
  closed <- setup %in% "closed" | (drowsy > 0.35 & drowsy_prolonged)
  for (start in which(runif(n) < blink_p & !setup %in% "forward")) {
    end <- min(n, start + max(1L, round(blink_s[start] * p$hz)) - 1L)
    closed[start:end] <- TRUE
  }
  ear_droop <- ifelse(is.na(setup), 0.045 * drowsy, 0)
  ear <- ifelse(closed, pmax(0.02, rnorm(n, p$ear_closed_mu, .025 * p$noise)),
                pmax(0.02, rnorm(n, ear_open - ear_droop, p$ear_within_sd * p$noise)))
  ear_l <- pmax(0, ear + rnorm(n, 0, .005))
  ear_r <- pmax(0, ear + rnorm(n, 0, .005))

  yaw <- yaw_offset + rnorm(n, 0, p$yaw_sd * p$noise) +
    sample(c(-1, 1), 1) * p$distracted_yaw * dist
  pitch <- pitch_offset + rnorm(n, 0, 5 * p$noise) +
    p$phone_pitch * phone + p$drink_pitch * drink - 2.5 * drowsy
  mar <- pmax(0, rnorm(n, .15, .045 * p$noise) +
                (.13 + .08 * sin(2 * pi * 1.5 * seq_len(n) * dt)) * eat + .07 * drink)
  hand_mouth <- pmax(0, rnorm(n, .55, .16 * p$noise) - .40 * pmax(eat, drink) - .12 * phone)
  hand_ear <- pmax(0, rnorm(n, .65, .14 * p$noise) - .34 * phone)
  hand_mouth[runif(n) < .16] <- NA_real_
  hand_ear[runif(n) < .16] <- NA_real_

  objects <- c(`Using Phone` = "cell phone", Drinking = "bottle", Eating = "sandwich")
  obj_class <- unname(objects[cue])
  obj_class[!object_visible | runif(n) > .65 * pmax(eat, drink, phone)] <- NA_character_
  obj_score <- ifelse(is.na(obj_class), NA_real_, runif(n, .35, .95))

  # Face loss leaves the measurements missing and preserves the scripted ground truth.
  miss <- state == "Unknown" | runif(n) < p$missing_prob
  for (start in which(is.na(setup) & runif(n) < p$face_loss_rate * dt)) {
    miss[start:min(n, start + max(1L, round(p$face_loss_s * p$hz)) - 1L)] <- TRUE
  }
  ear_l[miss] <- NA; ear_r[miss] <- NA; mar[miss] <- NA
  yaw[miss] <- NA; pitch[miss] <- NA
  hand_mouth[miss] <- NA_real_; hand_ear[miss] <- NA_real_

  obs <- data.frame(
    session_id = session_id, t_ms = as.integer(round((seq_len(n) - 1) * dt * 1000)),
    ear_l = ear_l, ear_r = ear_r, ear_avg = (ear_l + ear_r) / 2, mar = mar,
    yaw_deg = yaw, pitch_deg = pitch, hand_mouth_d = hand_mouth, hand_ear_d = hand_ear,
    obj_class = obj_class, obj_score = obj_score,
    visibility = ifelse(miss, 0, runif(n, 0.85, 1)),
    true_state = state, stringsAsFactors = FALSE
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
