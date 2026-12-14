# The window features, the personal/population set-up values, and the state model.

BLINK_STATES <- c("Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking")
# The model also learns Yawning, so that a yawn is not called Eating. Its probability is added
# to Drowsy, so every result still has the brief's six states (D-031).
MODEL_CLASSES <- c(BLINK_STATES, "Yawning")
CLASS_STATE <- c(stats::setNames(BLINK_STATES, BLINK_STATES), Yawning = "Drowsy")
FEATURE_NAMES <- c("ear_z", "closed_frac", "blink_rate", "yaw_z", "pitch_z", "gaze_down",
                   "mouth_open", "mouth_motion", "hand_mouth_near", "hand_ear_near",
                   "phone_near", "cup_near", "food_near")
# What a "near" feature is when no hand is seen: nothing is near
NO_HAND <- list(hand_mouth_near = 0, hand_ear_near = 0)

#' The features of one window that ends at t_end (design.md section 5); NULL when too little face
#' is visible. `w` holds the last memory_ms of rows; most features use only the last window_ms.
#' "near" = exp(-distance in eye-distances): 1 when touching, about 0 across the desk.
features_of_window <- function(w, me, fill, visibility_floor, window_ms, memory_ms = window_ms,
                               t_end = max(w$t_ms)) {
  long <- w[w$t_ms > t_end - memory_ms & w$t_ms <= t_end, , drop = FALSE]
  long <- long[order(long$t_ms), , drop = FALSE]
  w <- long[long$t_ms > t_end - window_ms, , drop = FALSE]
  seen <- function(d) d[!is.na(d$visibility) & d$visibility > 0, , drop = FALSE]
  visible <- seen(w)
  if (nrow(w) == 0 || nrow(visible) / nrow(w) < visibility_floor) return(NULL)
  ear <- visible$ear_avg[!is.na(visible$ear_avg)]
  long_ear <- seen(long)$ear_avg
  runs <- rle(long_ear[!is.na(long_ear)] < me$ear_threshold)$values
  blinks <- if (length(runs) >= 3L) sum(runs[-c(1L, length(runs))]) else 0L
  mar <- seen(long)$mar
  mar <- mar[!is.na(mar)]
  nearest <- function(d, if_none) {                            # closest hand, or no hand at all
    d <- d[!is.na(d)]
    if (length(d) > 0) exp(-min(d)) else if_none
  }
  held <- function(rows, score, ...) {                         # best score x nearness, or 0
    near <- exp(-do.call(pmin, c(list(...), na.rm = TRUE)))
    v <- rows[[score]] * near
    v <- v[!is.na(v)]
    if (length(v) > 0) max(v) else 0
  }
  f <- c(ear_z = (mean(ear) - me$ear_open_mu) / me$ear_open_sd,
         closed_frac = mean(ear < me$ear_threshold),
         blink_rate = blinks * 60000 / memory_ms,
         yaw_z = mean(abs(visible$yaw_deg - me$yaw_mu) / me$yaw_sd, na.rm = TRUE),
         pitch_z = (mean(visible$pitch_deg, na.rm = TRUE) - me$pitch_mu) / me$pitch_sd,
         gaze_down = mean(visible$gaze_down, na.rm = TRUE),
         mouth_open = mean(visible$mar, na.rm = TRUE),
         mouth_motion = if (length(mar) >= 2L) mean(abs(diff(mar))) else 0,
         hand_mouth_near = nearest(long$hand_mouth_d, fill$hand_mouth_near),
         hand_ear_near = nearest(w$hand_ear_d, fill$hand_ear_near),
         phone_near = held(long, "phone_score", long$phone_face_d, long$phone_hand_d),
         cup_near = held(long, "cup_score", long$cup_mouth_d),
         food_near = held(long, "food_score", long$food_mouth_d))
  if (all(is.finite(f))) f else NULL
}

#' Features for every window of ONE session: one row per window end, every step_ms
window_features <- function(obs, me, fill, timing) {
  if (nrow(obs) == 0L || max(obs$t_ms) < timing$window_ms) return(NULL)
  obs <- obs[order(obs$t_ms), , drop = FALSE]
  ends <- seq(timing$window_ms, max(obs$t_ms), by = timing$step_ms)
  left <- findInterval(ends - timing$memory_ms, obs$t_ms)
  right <- findInterval(ends, obs$t_ms)
  rows <- lapply(which(right > left), function(i) {
    w <- obs[seq.int(left[i] + 1L, right[i]), ]
    f <- features_of_window(w, me, fill, timing$visibility_floor, timing$window_ms,
                            timing$memory_ms, ends[i])
    if (is.null(f)) NULL else data.frame(session_id = obs$session_id[1], t_end_ms = ends[i], t(f))
  })
  do.call(rbind, rows)
}

#' Add up the class probabilities that belong to one state (Yawning counts as Drowsy)
state_probs <- function(class_probs, class_state = CLASS_STATE) {
  states <- unique(unname(class_state[colnames(class_probs)]))
  out <- vapply(states, function(s) {
    rowSums(class_probs[, class_state[colnames(class_probs)] == s, drop = FALSE])
  }, numeric(nrow(class_probs)))
  matrix(out, ncol = length(states), dimnames = list(NULL, states))
}

#' The most common true state in a window (simulated data only: real data use the trials)
majority_state <- function(obs, t_end, window_ms) {
  s <- obs$true_state[obs$t_ms > t_end - window_ms & obs$t_ms <= t_end]
  s <- s[s != "Unknown"]
  names(which.max(table(s)))
}

#' Two-curve Gaussian mixture on eye openness; the cut-off is where the weighted curves cross
fit_ear_mixture <- function(ear) {
  ear <- ear[!is.na(ear)]
  mclustBIC <- mclust::mclustBIC   # mclust looks this up by name; without it: "could not find function"
  # Two curves with one shared width ("E"). With separate widths, the few frames caught while the
  # lids move stretch the closed curve, and the cut-off climbs to where eyes only look down (D-031).
  m <- mclust::Mclust(ear, G = 2, modelNames = "E", verbose = FALSE)
  mu <- unname(m$parameters$mean)
  sd <- rep(unname(sqrt(m$parameters$variance$sigmasq)), length.out = 2L)
  w <- unname(m$parameters$pro)
  if (length(unique(mu)) != 2L || length(sd) != 2L ||
      any(!is.finite(c(mu, sd, w))) || any(sd <= 0)) {
    stop("the mixture did not identify two usable eye-openness groups", call. = FALSE)
  }
  c_ <- which.min(mu); o <- which.max(mu)                              # closed = lower mean
  crossing <- function(t) w[c_] * stats::dnorm(t, mu[c_], sd[c_]) - w[o] * stats::dnorm(t, mu[o], sd[o])
  limits <- c(mu[c_], mu[o])
  if (prod(crossing(limits)) > 0) {
    stop("the fitted eye-openness curves do not cross between their means", call. = FALSE)
  }
  list(ear_threshold = stats::uniroot(crossing, limits)$root,
       ear_open_mu = mu[o], ear_open_sd = sd[o], closed_mu = mu[c_], closed_sd = sd[c_],
       open_weight = w[o], closed_weight = w[c_])
}

#' Population set-up values: the fallback, and the "fixed" comparison for H1
population_values <- function(ear, forward) {
  e <- tryCatch(fit_ear_mixture(ear), error = function(err) {
    stop("Cannot fit population eye-openness values: ", conditionMessage(err), call. = FALSE)
  })
  list(ear_threshold = e$ear_threshold, ear_open_mu = e$ear_open_mu, ear_open_sd = e$ear_open_sd,
       yaw_mu = mean(forward$yaw_deg, na.rm = TRUE), yaw_sd = stats::sd(forward$yaw_deg, na.rm = TRUE),
       pitch_mu = mean(forward$pitch_deg, na.rm = TRUE),
       pitch_sd = stats::sd(forward$pitch_deg, na.rm = TRUE))
}

#' Standardise the features, then fit the multinomial logistic model (Normal = reference)
train_model <- function(windows, states, feature_names, decay = 0.01, weights = NULL) {
  x <- windows[feature_names]
  center <- colMeans(x)
  scale <- apply(x, 2, stats::sd)
  scale[scale == 0] <- 1                               # a constant feature: avoid dividing by 0
  z <- as.data.frame(base::scale(x, center, scale))
  z$state <- factor(windows$state, levels = states)
  empty <- states[table(z$state) == 0]
  if (length(empty) > 0) stop("no training windows for: ", paste(empty, collapse = ", "),
                              call. = FALSE)
  z$.weight <- if (is.null(weights)) 1 else weights
  fit <- nnet::multinom(stats::reformulate(feature_names, "state"), data = z, weights = .weight,
                        decay = decay, maxit = 1000, trace = FALSE)
  list(fit = fit, center = center, scale = scale)
}

#' Intercepts and weights for the params file, with a row of zeros for Normal
model_numbers <- function(model) {
  co <- stats::coef(model$fit)                         # one row per state except Normal
  list(intercept = c(0, unname(co[, 1])), coefficients = rbind(0, unname(co[, -1, drop = FALSE])))
}

#' The model's probabilities for new windows (one column per state)
predict_probs <- function(model, windows) {
  z <- as.data.frame(base::scale(windows[names(model$center)], model$center, model$scale))
  p <- stats::predict(model$fit, newdata = z, type = "probs")
  states <- model$fit$lev
  if (length(states) == 2) p <- cbind(1 - p, p)        # with two states R returns only the second
  matrix(p, ncol = length(states), dimnames = list(NULL, states))   # also for a single row
}

#' Softmax with exported numbers: exactly what Python's probabilities() does
softmax_probs <- function(x, center, scale, intercept, coefficients) {
  z <- (x - center) / scale                          # 1. standardise, as in training
  s <- intercept + as.vector(coefficients %*% z)     # 2. one score per state (Normal's is 0)
  e <- exp(s - max(s))                               # 3. exp, minus the top score so it never overflows
  e / sum(e)                                         #    divide by the total: they add up to 1
}
