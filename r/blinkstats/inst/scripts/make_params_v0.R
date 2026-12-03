# Run from the project folder: Rscript r/blinkstats/inst/scripts/make_params_v0.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")

sim <- simulate_study(10, duration_s = 600, seed = 2027)
obs <- sim$observations
pop <- population_values(obs$ear_avg, obs[obs$true_state == "Normal", ])   # v0: truth stands in
fill <- list(hand_mouth_min = unname(stats::quantile(obs$hand_mouth_d, 0.95, na.rm = TRUE)),
             hand_ear_min = unname(stats::quantile(obs$hand_ear_d, 0.95, na.rm = TRUE)))

windows <- do.call(rbind, lapply(split(obs, obs$session_id), function(s) {
  w <- window_features(s, pop, fill, settings$timing)
  w$state <- vapply(w$t_end_ms, function(t) majority_state(s, t, settings$timing$window_ms), "")
  w
}))
model <- train_model(windows, BLINK_STATES, FEATURE_NAMES)

params <- c(list(
  params_version = "v0",
  created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = "simulated study, 10 people",
  calibrated = FALSE,
  states = BLINK_STATES,
  population = pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = fill),
  model = model_numbers(model),
  events = list(enter_prob = 0.6, exit_prob = 0.4, min_event_ms = 1000)),  # v0 starting values;
  settings[c("alerts", "timing", "head_pose_z")])                         # Phase 6 picks real ones
dir.create("models", showWarnings = FALSE)
export_params(params, "models/params_v0.json")
cat("wrote models/params_v0.json from", nrow(windows), "windows\n")
