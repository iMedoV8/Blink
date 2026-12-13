# r/blinkstats/R/setup_fit.R
#' The smallest spreads a set-up may give (settings.yml). Somebody who sits very still for ten
#' seconds would otherwise get a tiny spread, and every later movement would look extreme.
setup_min_sd <- function() {
  paths <- c(system.file("config/settings.yml", package = "blinkstats"),
             "r/blinkstats/inst/config/settings.yml",         # from the project folder
             "../../inst/config/settings.yml")                # from the tests
  yaml::read_yaml(paths[file.exists(paths)][1])$setup$min_sd
}

#' One person's set-up values from their set-up rows (setup_step = forward / blink / closed)
fit_setup <- function(setup_obs, min_sd = setup_min_sd()) {
  ear <- setup_obs$ear_avg[!is.na(setup_obs$ear_avg)]
  fwd <- setup_obs[setup_obs$setup_step == "forward" & !is.na(setup_obs$yaw_deg), ]
  out <- list(ear_threshold = NA_real_, ear_open_mu = NA_real_, ear_open_sd = NA_real_,
              yaw_mu = mean(fwd$yaw_deg), yaw_sd = stats::sd(fwd$yaw_deg),
              pitch_mu = mean(fwd$pitch_deg), pitch_sd = stats::sd(fwd$pitch_deg),
              quality = "insufficient")
  if (length(ear) < 100) return(out)
  e <- tryCatch(fit_ear_mixture(ear), error = function(err) NULL)
  if (is.null(e)) return(out)
  out[c("ear_threshold", "ear_open_mu", "ear_open_sd")] <- e[c("ear_threshold", "ear_open_mu",
                                                               "ear_open_sd")]
  enough_closed <- sum(ear < e$ear_threshold) >= 10
  apart <- (e$ear_open_mu - e$closed_mu) > 2 * max(e$ear_open_sd, e$closed_sd)
  head_ok <- all(is.finite(unlist(out[c("yaw_mu", "yaw_sd", "pitch_mu", "pitch_sd")]))) &&
    out$yaw_sd > 0 && out$pitch_sd > 0
  if (enough_closed && apart && head_ok) out$quality <- "accepted"
  # after the quality check, which must judge the spreads that were really measured
  for (k in names(min_sd)) out[[k]] <- max(out[[k]], min_sd[[k]])
  out
}

#' This session's accepted set-up values, or the population values when it has none.
#' Used by make_params_v1.R, make_results.R and H2, so all three use the same values.
setup_values <- function(calibrations, session_id, pop) {
  row <- calibrations[calibrations$session_id == session_id &
                        calibrations$quality == "accepted", ]
  if (nrow(row) == 0) pop else as.list(row[nrow(row), names(pop)])
}
