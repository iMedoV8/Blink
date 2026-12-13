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
    yaw_sd = 4, distracted_yaw = 30, phone_pitch = -15, drink_pitch = 9,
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
  # A call or a text, and the chewing rhythm, persist through a bout.
  bout <- function(x) rep(x, bouts$lengths)
  nb <- length(bouts$lengths)
  call <- phone > 0 & bout(runif(nb) < .5)
  texting <- phone > 0 & !call
  pitch <- pitch_offset + rnorm(n, 0, 5 * p$noise) +
    p$phone_pitch * texting + p$drink_pitch * drink - 2.5 * drowsy
  unit <- function(x) pmin(1, pmax(0, x))
  gaze_down <- unit(rnorm(n, .12 + .48 * texting, .05 * p$noise))
  gaze_side <- unit(rnorm(n, .10 + .45 * dist, .05 * p$noise))

  elapsed <- (sequence(bouts$lengths) - 1) * dt
  phase <- 2 * pi * bout(runif(nb, 1.1, 1.7)) * elapsed
  mar <- pmax(0, rnorm(n, .006, .004 * p$noise))
  # Speech and desk objects can persist across changes in behaviour.
  per_second <- function() rep(runif(ceiling(n / p$hz)), each = p$hz, length.out = n)
  talking <- eat == 0 & drink == 0 & per_second() < .08
  mar[talking] <- runif(sum(talking), .02, .294)
  mar[eat > 0] <- .135 + .115 * sin(phase[eat > 0])
  mar <- mar + .07 * drink
  jaw_open <- unit(rnorm(n, 1.5 * mar, .02 * p$noise))
  mouth_pucker <- unit(rnorm(n, .04 + .4 * drink, .03 * p$noise))

  bite <- eat > 0 & elapsed %% 3 < .7
  hand <- call | texting | bite | runif(n) < ifelse(drink > 0, .55, .13)
  hand_mouth <- ifelse(hand, runif(n, 1.5, 4.5), NA_real_)
  hand_ear <- ifelse(hand, runif(n, 1.5, 4.5), NA_real_)
  hand_ear[call] <- runif(sum(call), .1, .3)
  hand_mouth[bite] <- runif(sum(bite), .1, .3)
  sip <- drink > 0 & hand
  hand_mouth[sip] <- runif(sum(sip), .2, .4)

  # Desk objects may coexist. A high score alone does not imply use.
  desk_phone <- phone == 0 & per_second() < .12
  desk_cup <- drink == 0 & per_second() < .12
  using <- phone > 0 & object_visible
  drinking <- drink > 0 & object_visible
  food <- bite & bout(runif(nb) < .4)
  phone_score <- ifelse(using, runif(n, .3, .9), ifelse(desk_phone, runif(n, .3, .8), NA_real_))
  phone_face_d <- ifelse(using, ifelse(call, runif(n, 0, .4), runif(n, 1, 2.5)),
                         ifelse(desk_phone, runif(n, 2.5, 5), NA_real_))
  phone_hand_d <- ifelse(using, runif(n, 0, .3), ifelse(desk_phone & hand, runif(n, 2.5, 5), NA_real_))
  cup_score <- ifelse(drinking, runif(n, .2, .8), ifelse(desk_cup, runif(n, .3, .8), NA_real_))
  cup_mouth_d <- ifelse(drinking, runif(n, 0, .4), ifelse(desk_cup, runif(n, 2.5, 5), NA_real_))
  food_score <- ifelse(food, runif(n, .2, .8), NA_real_)
  food_mouth_d <- ifelse(food, runif(n, 0, .4), NA_real_)
  obj_score <- pmax(phone_score, cup_score, food_score, na.rm = TRUE)
  obj_class <- rep(NA_character_, n)
  obj_class[which(obj_score == phone_score)] <- "cell phone"
  obj_class[which(obj_score == cup_score)] <- "bottle"
  obj_class[which(obj_score == food_score)] <- "sandwich"

  # Face loss leaves the measurements missing and preserves the scripted ground truth.
  miss <- state == "Unknown" | runif(n) < p$missing_prob
  for (start in which(is.na(setup) & runif(n) < p$face_loss_rate * dt)) {
    miss[start:min(n, start + max(1L, round(p$face_loss_s * p$hz)) - 1L)] <- TRUE
  }
  obs <- data.frame(
    session_id = session_id, t_ms = as.integer(round((seq_len(n) - 1) * dt * 1000)),
    ear_l = ear_l, ear_r = ear_r, ear_avg = (ear_l + ear_r) / 2, mar = mar,
    yaw_deg = yaw, pitch_deg = pitch, hand_mouth_d = hand_mouth, hand_ear_d = hand_ear,
    gaze_down = gaze_down, gaze_side = gaze_side, jaw_open = jaw_open, mouth_pucker = mouth_pucker,
    phone_score = phone_score, phone_face_d = phone_face_d, phone_hand_d = phone_hand_d,
    cup_score = cup_score, cup_mouth_d = cup_mouth_d, food_score = food_score, food_mouth_d = food_mouth_d,
    obj_class = obj_class, obj_score = obj_score,
    visibility = ifelse(miss, 0, runif(n, 0.85, 1)),
    true_state = state, stringsAsFactors = FALSE
  )

  obs[miss, setdiff(names(obs), c("session_id", "t_ms", "visibility", "true_state"))] <- NA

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
