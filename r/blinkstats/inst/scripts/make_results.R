# r/blinkstats/inst/scripts/make_results.R
# After params_v1: Rscript r/blinkstats/inst/scripts/make_results.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(db = "data/blink.sqlite", params = "models/params_v1.json",
                         uta = "~/blink-outside/uta_rows.csv", `out-dir` = "data"))
params <- jsonlite::fromJSON(args$params)
pop <- params$population
d <- load_blink(args$db)
study <- d$sessions[d$sessions$session_type == "study", ]
obs <- d$observations[d$observations$session_id %in% study$session_id, ]
all_trials <- d$trials[d$trials$session_id %in% study$session_id, ]
all_trials$participant_code <- study$participant_code[match(all_trials$session_id, study$session_id)]
trials <- all_trials[all_trials$excluded == 0 & is.na(all_trials$note), ]
runs <- lapply(c(personal = "personal", population = "population"), function(version) {
  readRDS(file.path(args$`out-dir`, sprintf("lopo_%s.rds", version)))
})

pred <- trial_predictions(runs$personal$lopo, trials, BLINK_STATES, params$timing$step_ms)
pred$participant_code <- study$participant_code[match(pred$session_id, study$session_id)]
pred$lighting <- trials$lighting[match(pred$trial_id, trials$trial_id)]
acc <- accuracy_table(pred, BLINK_STATES)
acc$by_state <- cbind(acc$by_state, accuracy_intervals_by_state(pred, BLINK_STATES))
acc_ci <- cluster_boot_ci(pred, function(x) mean(x$instructed == x$predicted))

known <- pred[pred$predicted != "Unknown", ]
rel <- reliability_table(apply(as.matrix(known[BLINK_STATES]), 1, max),
                         known$predicted == known$instructed, known$participant_code)

# H1 keeps the Normal blocks as exposure, with event settings from the relevant outer fold.
scores <- lapply(runs, function(r) per_person_scores(r$lopo, all_trials, r$fold_events, BLINK_STATES))
if (all(scores$personal$false_per_normal_hour == scores$population$false_per_normal_hour)) {
  # The signed-rank test has no observations when every paired difference is zero.
  differences <- data.frame(participant_code = scores$personal$participant_code, false_diff = 0,
                            recall_diff = scores$personal$recall - scores$population$recall)
  h1 <- list(per_person = differences, n_people = nrow(differences), n_zero = nrow(differences),
             test = NULL, p_exact = NA, mean_false_diff = 0,
             false_diff_ci = cluster_boot_ci(differences, function(x) mean(x$false_diff)),
             recall_diff_ci = cluster_boot_ci(differences, function(x) mean(x$recall_diff)))
} else {
  h1 <- h1_per_person(scores$personal, scores$population)
}

# Outside test (statistics.md section 11), using exactly the exported model and event settings.
outside <- NULL
outside_reason <- "not measured yet"
if (file.exists(args$uta)) {
  rows <- read_outside(args$uta, "UTA")
  cat("UTA outside label counts (before filtering):\n")
  print(attr(rows, "label_counts"))
  split_path <- "models/outside_split.csv"
  if (file.exists(split_path)) {
    partition <- utils::read.csv(split_path, colClasses = "character")
    if (anyDuplicated(partition$participant_code)) stop("duplicate people in ", split_path, call. = FALSE)
    rows <- rows[rows$participant_code %in% partition$participant_code[partition$role == "test"], ]
  } else if (endsWith(params$trained_on, ", plus UTA")) {
    stop("UTA-trained params require ", split_path, call. = FALSE)
  }
  windows <- outside_windows(rows, pop, params$features$fill, params$timing)
  keys <- c("participant_code", "session_id", "t_end_ms", "state")
  window_probs <- data.frame(participant_code = character(), session_id = character(),
                             t_end_ms = numeric(), state = character())
  if (!is.null(windows)) window_probs <- windows[keys]
  # Keep videos with no valid windows in the counts, with no score or event.
  missing <- rows[!duplicated(rows$video_id) & !rows$video_id %in% window_probs$session_id, ]
  window_probs <- rbind(window_probs, data.frame(participant_code = missing$participant_code,
                                                session_id = missing$video_id, state = missing$state,
                                                t_end_ms = missing$t_ms))
  probs <- matrix(NA_real_, nrow(window_probs), length(params$states),
                  dimnames = list(NULL, params$states))
  if (!is.null(windows)) {
    probs[seq_len(nrow(windows)), ] <- t(apply(as.matrix(windows[params$features$names]), 1, function(x) {
      softmax_probs(x, params$features$center, params$features$scale,
                    params$model$intercept, params$model$coefficients)
    }))
  }
  outside <- outside_test(cbind(window_probs, as.data.frame(probs)), params$events)
  outside_reason <- NULL
  cat(sprintf("Used %d UTA outside test people.\n", outside$n_people))
} else {
  cat("UTA outside test: not measured yet (0 people).\n")
}

thresholds <- setNames(vapply(study$session_id, function(id) {
  setup_values(d$calibrations, id, pop)$ear_threshold
}, numeric(1)), study$session_id)
drive_start <- tapply(all_trials$end_t_ms, all_trials$session_id, max)
drive_start <- as.list(drive_start)
kss <- d$kss[d$kss$session_id %in% study$session_id, ]
ratings <- eye_closure_before(obs, kss, as.list(thresholds), drive_start,
                              minutes = params$timing$kss_every_ms / 60000)
ratings$participant_code <- study$participant_code[match(ratings$session_id, study$session_id)]
h2 <- h2_fatigue(ratings)
conditions <- condition_results(pred)
simulated <- any(study$params_version %in% "simulated")
n_people <- length(unique(pred$participant_code))
saveRDS(list(accuracy = acc, accuracy_ci = acc_ci, reliability = rel,
             brier = brier_score(known, known$instructed, BLINK_STATES),
             brier_no_skill = brier_no_skill(known$instructed, BLINK_STATES),
             n_trials = nrow(pred), n_unknown = nrow(pred) - nrow(known), n_people = n_people,
             h1 = h1, h2 = h2, conditions = conditions, simulated = simulated,
             outside = outside, outside_reason = outside_reason),
        file.path(args$`out-dir`, "results.rds"))
cat(sprintf("Used %d study people.\n", n_people))
