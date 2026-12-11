# r/blinkstats/inst/scripts/make_params_v1.R
# After the study: Rscript r/blinkstats/inst/scripts/make_params_v1.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(db = "data/blink.sqlite", outside = NULL,
                         `outside-source` = "DMD", `out-dir` = "data",
                         `params-out` = "models/params_v1.json"))
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
d <- load_blink(args$db)
study <- d$sessions[d$sessions$session_type == "study", ]
sources <- study$params_version %in% "simulated"
if (any(sources) && !all(sources)) stop("use separate databases for real and simulated studies", call. = FALSE)
simulated <- length(sources) > 0L && all(sources)
obs <- d$observations[d$observations$session_id %in% study$session_id, ]
trials <- d$trials[d$trials$session_id %in% study$session_id, ]
code_of <- function(session) study$participant_code[match(session, study$session_id)]
obs$participant_code <- code_of(obs$session_id)
trials$participant_code <- code_of(trials$session_id)
outside_source <- args$`outside-source`
source_file <- if (outside_source == "UTA") "uta" else "dmd"
outside_path <- outside_input(args$outside, paste0("~/blink-outside/", source_file, "_rows.csv"),
                              args$db, paste0(source_file, ".csv"), simulated)
outside <- read_outside(outside_path, outside_source)
cat(outside_source, "outside label counts (before filtering):\n")
print(attr(outside, "label_counts"))
if (outside_source == "UTA") {
  split_path <- "models/outside_split.csv"
  if (!file.exists(split_path)) stop("UTA training requires ", split_path, call. = FALSE)
  partition <- utils::read.csv(split_path, colClasses = "character")
  if (anyDuplicated(partition$participant_code)) stop("duplicate people in ", split_path, call. = FALSE)
  outside <- outside[outside$participant_code %in% partition$participant_code[partition$role == "train"], ]
}

# Population and fill values, fitted on fit_people only.
fitted_values <- function(fit_people) {
  fit <- obs[obs$participant_code %in% fit_people, ]
  setup_rows <- fit[!is.na(fit$setup_step), ]
  list(pop = population_values(setup_rows$ear_avg, setup_rows[setup_rows$setup_step == "forward", ]),
       fill = list(hand_mouth_min = unname(stats::quantile(fit$hand_mouth_d, 0.95, na.rm = TRUE)),
                   hand_ear_min = unname(stats::quantile(fit$hand_ear_d, 0.95, na.rm = TRUE))))
}

# Labelled study windows. The population arm and the outside rows use the pooled set-up.
make_windows <- function(people, values, personal) {
  mine <- obs[obs$participant_code %in% people & is.na(obs$setup_step), ]
  last <- tapply(trials$end_t_ms, trials$session_id, max)
  valid <- !is.na(last[mine$session_id]) & mine$t_ms <= last[mine$session_id]
  # Drive-only windows cannot have trial labels, so skip feature extraction for them.
  w <- do.call(rbind, lapply(split(mine[valid, , drop = FALSE], mine$session_id[valid]), function(s) {
    me <- if (personal) setup_values(d$calibrations, s$session_id[1], values$pop) else values$pop
    window_features(s, me, values$fill, settings$timing)
  }))
  w <- label_windows(w, trials)
  w$participant_code <- code_of(w$session_id)
  w
}

build_for <- function(personal) function(train, test) {
  v <- fitted_values(train)
  list(train = rbind(make_windows(train, v, personal),
                     outside_windows(outside, v$pop, v$fill, settings$timing)),
       test = make_windows(test, v, personal))
}

people <- unique(study$participant_code)
grid <- expand.grid(enter_prob = c(0.5, 0.6, 0.7), exit_prob = c(0.3, 0.4),
                    min_event_ms = c(500, 1000, 1500))
grid <- grid[grid$exit_prob < grid$enter_prob, ]
dir.create(args$`out-dir`, recursive = TRUE, showWarnings = FALSE)

# Fair results, for both H1 versions, with a separate nested event choice in each outer fold.
for (version in c("personal", "population")) {
  build <- build_for(personal = version == "personal")
  lopo <- lopo_refit(people, build, BLINK_STATES, FEATURE_NAMES)
  fold_events <- nested_events(people, build, trials, BLINK_STATES, FEATURE_NAMES, grid)
  saveRDS(list(lopo = lopo, fold_events = fold_events),
          file.path(args$`out-dir`, sprintf("lopo_%s.rds", version)))
}

# The deployed model uses everyone plus the outside training rows.
v <- fitted_values(people)
outside_train <- outside_windows(outside, v$pop, v$fill, settings$timing)
if (is.null(outside_train)) stop("no usable outside training windows", call. = FALSE)
windows <- rbind(make_windows(people, v, personal = TRUE), outside_train)
lopo <- readRDS(file.path(args$`out-dir`, "lopo_personal.rds"))$lopo
best <- choose_events(lopo, trials, BLINK_STATES, grid)
model <- train_model(windows, BLINK_STATES, FEATURE_NAMES)
test_trials <- trials[trials$excluded == 0 & is.na(trials$note), ]
pred <- trial_predictions(lopo, test_trials, BLINK_STATES, settings$timing$step_ms)
pred$participant_code <- code_of(pred$session_id)
confidence <- trial_confidence(pred, BLINK_STATES)
simulated_training <- simulated || any(outside$simulated %in% TRUE)
calibrated <- calibration_passes(confidence$reliability, confidence$brier,
                                 confidence$no_skill, simulated_training)
n_study <- length(unique(windows$participant_code[windows$participant_code %in% people]))
n_outside <- length(unique(outside_train$participant_code))
params <- c(list(
  params_version = if (simulated_training) "v1-simulated" else if (calibrated) "v1" else "v1-uncalibrated",
  created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = if (simulated) "simulated data" else
    sprintf("study sessions, %d participants, plus %s%s", n_study,
            if (simulated_training) "simulated " else "", outside_source),
  calibrated = calibrated, states = BLINK_STATES, population = v$pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = v$fill),
  model = model_numbers(model), events = best),
  settings[c("alerts", "timing", "head_pose_z")])
dir.create(dirname(args$`params-out`), recursive = TRUE, showWarnings = FALSE)
export_params(params, args$`params-out`)
cat(sprintf("Used %d study and %d %s training people.\n", n_study, n_outside, outside_source))
