# r/blinkstats/R/calibration_lab.R
# Personal Calibration Lab: visualises the 23-second Gaussian mixture fit, the 2D look-forward
# head target region, and a live counterfactual H1 replay (personal vs. population values).

#' Load an exported params JSON file from the project's models/ or demo/ directory.
#' @export
load_blink_params <- function(root, params_version = NULL) {
  candidates <- character()
  if (!is.null(params_version) && length(params_version) > 0 && !is.na(params_version[1]) &&
      nzchar(params_version[1])) {
    v <- gsub(".", "_", as.character(params_version[1]), fixed = TRUE)   # v0.2 -> params_v0_2.json
    stem <- if (grepl("^params_", v)) v else paste0("params_", v)
    base_stem <- sub("-(simulated|uncalibrated)$", "", stem)
    candidates <- c(
      file.path(root, "models", paste0(stem, ".json")),
      file.path(root, "models", paste0(base_stem, ".json")),
      file.path(root, "data/demo", paste0(stem, ".json")),
      file.path(root, "data/demo", paste0(base_stem, ".json"))
    )
  }
  candidates <- unique(c(
    candidates,
    file.path(root, "models/params_v1.json"),
    file.path(root, "data/demo/params_v1.json"),
    file.path(root, "models/params_v0.json")
  ))
  hit <- candidates[file.exists(candidates)][1]
  if (is.na(hit)) stop("No params JSON file found under ", root, call. = FALSE)
  p <- jsonlite::fromJSON(hit, simplifyVector = TRUE)
  if (!is.matrix(p$model$coefficients)) {
    p$model$coefficients <- do.call(rbind, p$model$coefficients)
  }
  p
}

ellipse_95 <- function(x, y, n = 100L) {
  ok <- is.finite(x) & is.finite(y)
  x <- x[ok]; y <- y[ok]
  if (length(x) < 3L) return(data.frame(yaw = numeric(), pitch = numeric()))
  S <- stats::cov(cbind(x, y))
  if (any(!is.finite(S)) || det(S) <= 1e-12) {
    return(data.frame(yaw = numeric(), pitch = numeric()))
  }
  eig <- eigen(S, symmetric = TRUE)
  if (any(eig$values <= 0)) return(data.frame(yaw = numeric(), pitch = numeric()))
  r <- sqrt(stats::qchisq(0.95, df = 2))
  theta <- seq(0, 2 * pi, length.out = n)
  unit <- rbind(cos(theta), sin(theta))
  pts <- eig$vectors %*% diag(sqrt(eig$values), 2) %*% (r * unit)
  data.frame(yaw = mean(x) + pts[1, ], pitch = mean(y) + pts[2, ])
}

#' Summarise one session's 23-second personal set-up against R's population reference values.
#' @export
calibration_summary <- function(obs, cal_row = NULL, params) {
  pop <- params$population
  z_mult <- params$head_pose_z %||% 2.58
  has_step <- !is.null(obs) && nrow(obs) > 0 && "setup_step" %in% names(obs)
  setup_obs <- if (has_step) {
    obs[!is.na(obs$setup_step) & nzchar(as.character(obs$setup_step)), , drop = FALSE]
  } else {
    obs[0, , drop = FALSE]
  }
  ear <- if (nrow(setup_obs) > 0) setup_obs$ear_avg[is.finite(setup_obs$ear_avg)] else numeric()
  fwd <- if (nrow(setup_obs) > 0) {
    setup_obs[setup_obs$setup_step == "forward" &
                is.finite(setup_obs$yaw_deg) & is.finite(setup_obs$pitch_deg), , drop = FALSE]
  } else {
    setup_obs[0, , drop = FALSE]
  }
  out <- list(
    quality = "not_run",
    n_setup_frames = nrow(setup_obs),
    n_ear = length(ear),
    n_forward = nrow(fwd),
    ear_values = ear,
    ear_threshold = NA_real_, ear_open_mu = NA_real_, ear_open_sd = NA_real_,
    closed_mu = NA_real_, closed_sd = NA_real_,
    open_weight = NA_real_, closed_weight = NA_real_,
    yaw_mu = NA_real_, yaw_sd = NA_real_, pitch_mu = NA_real_, pitch_sd = NA_real_,
    ear_shift = NA_real_,
    forward_points = data.frame(yaw = fwd$yaw_deg, pitch = fwd$pitch_deg),
    head_ellipse = ellipse_95(fwd$yaw_deg, fwd$pitch_deg),
    population = pop,
    head_pose_z = z_mult
  )
  if (nrow(setup_obs) == 0L) return(out)

  fit <- fit_setup(setup_obs)
  mix <- if (length(ear) >= 20L) tryCatch(fit_ear_mixture(ear), error = function(e) NULL) else NULL
  out$quality <- fit$quality
  for (k in c("ear_threshold", "ear_open_mu", "ear_open_sd", "yaw_mu", "yaw_sd", "pitch_mu", "pitch_sd")) {
    out[[k]] <- fit[[k]]
  }
  if (!is.null(mix)) {
    out$closed_mu <- mix$closed_mu; out$closed_sd <- mix$closed_sd
    out$open_weight <- mix$open_weight; out$closed_weight <- mix$closed_weight
    if (!is.finite(out$ear_threshold)) out$ear_threshold <- mix$ear_threshold
    if (!is.finite(out$ear_open_mu)) out$ear_open_mu <- mix$ear_open_mu
    if (!is.finite(out$ear_open_sd)) out$ear_open_sd <- mix$ear_open_sd
  }
  if (!is.null(cal_row) && nrow(cal_row) > 0) {
    row <- cal_row[nrow(cal_row), , drop = FALSE]
    if (!is.na(row$quality[1])) out$quality <- as.character(row$quality[1])
    for (k in c("ear_threshold", "ear_open_mu", "ear_open_sd", "yaw_mu", "yaw_sd", "pitch_mu", "pitch_sd")) {
      if (k %in% names(row) && is.finite(row[[k]][1])) out[[k]] <- as.numeric(row[[k]][1])
    }
  }
  if (is.finite(out$ear_threshold) && is.finite(pop$ear_threshold)) {
    out$ear_shift <- out$ear_threshold - pop$ear_threshold
  }
  out
}

#' Plot one person's 23-second EAR histogram with the two weighted Gaussian curves vs. population.
#' @export
plot_calibration_ear <- function(cal) {
  if (length(cal$ear_values) == 0L) {
    return(ggplot2::ggplot() +
             ggplot2::annotate("text", x = 0.5, y = 0.5, colour = "#647184", size = 4,
                               label = "No 23-second set-up observations in this session.") +
             ggplot2::theme_void() +
             ggplot2::theme(plot.background = ggplot2::element_rect(fill = "#FFFFFF", colour = NA)))
  }
  df <- data.frame(ear = cal$ear_values)
  pop_cut <- cal$population$ear_threshold
  x_lo <- max(0, min(df$ear, pop_cut, cal$ear_threshold, na.rm = TRUE) - 0.03)
  x_hi <- max(df$ear, pop_cut, cal$ear_threshold, na.rm = TRUE) + 0.03
  grid_x <- seq(x_lo, x_hi, length.out = 300)

  p <- ggplot2::ggplot(df, ggplot2::aes(ear)) +
    ggplot2::geom_histogram(ggplot2::aes(y = ggplot2::after_stat(density)),
                            bins = 28, fill = "#E3E8EF", colour = "#FFFFFF", linewidth = 0.25)

  has_mix <- all(is.finite(c(cal$closed_mu, cal$closed_sd, cal$ear_open_mu, cal$ear_open_sd,
                             cal$closed_weight, cal$open_weight))) &&
    cal$closed_sd > 0 && cal$ear_open_sd > 0
  if (has_mix) {
    curves <- rbind(
      data.frame(ear = grid_x,
                 density = cal$closed_weight * stats::dnorm(grid_x, cal$closed_mu, cal$closed_sd),
                 component = "Closed eyes"),
      data.frame(ear = grid_x,
                 density = cal$open_weight * stats::dnorm(grid_x, cal$ear_open_mu, cal$ear_open_sd),
                 component = "Open eyes")
    )
    curves$component <- factor(curves$component, levels = c("Closed eyes", "Open eyes"))
    p <- p +
      ggplot2::geom_area(data = curves,
                         ggplot2::aes(ear, density, fill = component, group = component),
                         position = "identity", alpha = 0.18, inherit.aes = FALSE) +
      ggplot2::geom_line(data = curves,
                         ggplot2::aes(ear, density, colour = component, group = component),
                         linewidth = 0.9, inherit.aes = FALSE) +
      ggplot2::scale_colour_manual(values = c("Closed eyes" = "#CC79A7", "Open eyes" = "#009E73"),
                                   name = NULL) +
      ggplot2::scale_fill_manual(values = c("Closed eyes" = "#CC79A7", "Open eyes" = "#009E73"),
                                 name = NULL)
  }

  p <- p +
    ggplot2::geom_vline(xintercept = pop_cut, colour = "#647184",
                        linetype = "dashed", linewidth = 0.7) +
    ggplot2::annotate("text", x = pop_cut, y = Inf, label = sprintf("Pop %.3f", pop_cut),
                      vjust = 1.5, hjust = if (is.finite(cal$ear_threshold) && pop_cut < cal$ear_threshold) 1.08 else -0.08,
                      colour = "#647184", size = 3.2)

  if (is.finite(cal$ear_threshold)) {
    p <- p +
      ggplot2::geom_vline(xintercept = cal$ear_threshold, colour = "#121A26", linewidth = 0.9) +
      ggplot2::annotate("text", x = cal$ear_threshold, y = Inf,
                        label = sprintf("Personal %.3f", cal$ear_threshold),
                        vjust = 1.5, hjust = if (cal$ear_threshold >= pop_cut) -0.08 else 1.08,
                        colour = "#121A26", fontface = "bold", size = 3.4)
  }

  p +
    ggplot2::coord_cartesian(xlim = c(x_lo, x_hi), clip = "off") +
    ggplot2::labs(x = "Eye openness (EAR)", y = "Density") +
    theme_blink(11) +
    ggplot2::theme(legend.position = "top", legend.justification = "left",
                   plot.margin = ggplot2::margin(8, 12, 8, 8))
}

#' Plot the 10-second forward head pose points with personal vs. population safe zones.
#' @export
plot_calibration_head <- function(cal) {
  pts <- cal$forward_points
  if (nrow(pts) == 0L) {
    return(ggplot2::ggplot() +
             ggplot2::annotate("text", x = 0.5, y = 0.5, colour = "#647184", size = 4,
                               label = "No look-forward head-pose observations in this session.") +
             ggplot2::theme_void() +
             ggplot2::theme(plot.background = ggplot2::element_rect(fill = "#FFFFFF", colour = NA)))
  }
  pop <- cal$population
  z <- cal$head_pose_z
  pop_box <- data.frame(
    xmin = pop$yaw_mu - z * pop$yaw_sd, xmax = pop$yaw_mu + z * pop$yaw_sd,
    ymin = pop$pitch_mu - z * pop$pitch_sd, ymax = pop$pitch_mu + z * pop$pitch_sd
  )
  p <- ggplot2::ggplot(pts, ggplot2::aes(yaw, pitch)) +
    ggplot2::geom_rect(data = pop_box, inherit.aes = FALSE,
                       ggplot2::aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax),
                       fill = NA, colour = "#647184", linetype = "dashed", linewidth = 0.7)

  has_personal <- all(is.finite(c(cal$yaw_mu, cal$yaw_sd, cal$pitch_mu, cal$pitch_sd))) &&
    cal$yaw_sd > 0 && cal$pitch_sd > 0
  if (has_personal) {
    per_box <- data.frame(
      xmin = cal$yaw_mu - z * cal$yaw_sd, xmax = cal$yaw_mu + z * cal$yaw_sd,
      ymin = cal$pitch_mu - z * cal$pitch_sd, ymax = cal$pitch_mu + z * cal$pitch_sd
    )
    p <- p +
      ggplot2::geom_rect(data = per_box, inherit.aes = FALSE,
                         ggplot2::aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax),
                         fill = "#009E73", alpha = 0.08, colour = "#009E73", linewidth = 0.8)
  }

  p <- p +
    ggplot2::geom_point(colour = "#4A5869", alpha = 0.38, size = 1.4)

  if (nrow(cal$head_ellipse) > 2L) {
    p <- p +
      ggplot2::geom_path(data = cal$head_ellipse, ggplot2::aes(yaw, pitch),
                         colour = "#009E73", linewidth = 0.9, inherit.aes = FALSE)
  }
  if (has_personal) {
    p <- p +
      ggplot2::geom_point(data = data.frame(yaw = cal$yaw_mu, pitch = cal$pitch_mu),
                          ggplot2::aes(yaw, pitch), shape = 3, size = 3.5, stroke = 1.1,
                          colour = "#121A26", inherit.aes = FALSE)
  }

  p +
    ggplot2::labs(x = "Yaw (degrees · left / right)", y = "Pitch (degrees · down / up)") +
    theme_blink(11)
}

predict_probs_from_params <- function(windows, params) {
  fnames <- params$features$names
  X <- as.matrix(windows[, fnames, drop = FALSE])
  Z <- sweep(sweep(X, 2, params$features$center, "-"), 2, params$features$scale, "/")
  B <- params$model$coefficients
  if (!is.matrix(B)) B <- do.call(rbind, B)
  eta <- sweep(Z %*% t(B), 2, params$model$intercept, "+")
  eta <- eta - apply(eta, 1, max)
  ex <- exp(eta)
  probs <- ex / rowSums(ex)
  if (!is.null(params$model$classes)) {
    colnames(probs) <- params$model$classes
    mapping <- stats::setNames(params$model$class_state, params$model$classes)
    return(state_probs(probs, mapping)[, params$states, drop = FALSE])
  }
  colnames(probs) <- params$states
  probs
}

replay_events_for_values <- function(mon, me, params) {
  w <- window_features(mon, me, NO_HAND, params$timing)
  risky <- setdiff(params$states, "Normal")
  counts <- stats::setNames(integer(length(risky)), risky)
  if (is.null(w) || nrow(w) == 0L) return(counts)
  probs <- predict_probs_from_params(w, params)
  for (k in risky) {
    ev <- events_from_probs(w$t_end_ms, probs[, k],
                            enter_for(params$events, k), params$events$exit_prob,
                            params$events$min_event_ms)
    counts[[k]] <- nrow(ev)
  }
  counts
}

#' Counterfactual H1 replay on one session: compare events under personal vs. population set-up.
#' @export
counterfactual_calibration_replay <- function(obs, personal, params) {
  risky <- setdiff(params$states, "Normal")
  empty_tbl <- data.frame(behaviour = risky, population = 0L, personal = 0L, difference = 0L)
  if (is.null(obs) || nrow(obs) == 0L) {
    return(list(has_monitoring = FALSE, valid_minutes = 0,
                population_total = 0L, personal_total = 0L, delta_total = 0L,
                by_behaviour = empty_tbl))
  }
  mon <- if ("setup_step" %in% names(obs)) {
    obs[is.na(obs$setup_step) | !nzchar(as.character(obs$setup_step)), , drop = FALSE]
  } else {
    obs
  }
  if (nrow(mon) < 2L || diff(range(mon$t_ms, na.rm = TRUE)) < params$timing$window_ms) {
    return(list(has_monitoring = FALSE, valid_minutes = 0,
                population_total = 0L, personal_total = 0L, delta_total = 0L,
                by_behaviour = empty_tbl))
  }
  mon <- mon[order(mon$t_ms), , drop = FALSE]
  dt <- diff(mon$t_ms)
  vis <- !is.na(mon$visibility[-1]) & mon$visibility[-1] > 0
  valid_min <- sum(dt[vis & dt > 0 & dt <= 2000]) / 60000

  pop_counts <- replay_events_for_values(mon, params$population, params)
  per_counts <- replay_events_for_values(mon, personal, params)
  tbl <- data.frame(
    behaviour = risky,
    population = unname(as.integer(pop_counts[risky])),
    personal = unname(as.integer(per_counts[risky])),
    difference = unname(as.integer(per_counts[risky] - pop_counts[risky]))
  )
  list(
    has_monitoring = TRUE,
    valid_minutes = valid_min,
    population_total = sum(tbl$population),
    personal_total = sum(tbl$personal),
    delta_total = sum(tbl$personal) - sum(tbl$population),
    by_behaviour = tbl
  )
}
