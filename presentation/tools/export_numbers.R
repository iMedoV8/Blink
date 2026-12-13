# Run from the repository root. All illustration and contrast calculations stay in R.
pkgload::load_all("r/blinkstats", quiet = TRUE)

meta_section <- function(r, p, files) {
  list(about = "Study counts from trial_predictions() and the model version from export_params().",
       n_people = r$n_people, n_trials = r$n_trials, params_version = p$params_version,
       sources = files)
}

setup_section <- function(d, p) {
  ids <- head(unique(d$calibrations$session_id[d$calibrations$quality == "accepted"]), 2)
  people <- lapply(ids, function(id) {
    o <- d$observations
    ear <- o$ear_avg[o$session_id == id & !is.na(o$setup_step) & !is.na(o$ear_avg)]
    fit <- fit_ear_mixture(ear)
    # fit_ear_mixture discards the proportions. Recover them from the identical V fit.
    mclustBIC <- mclust::mclustBIC
    mix <- mclust::Mclust(ear, G = 2, modelNames = "V", verbose = FALSE)$parameters
    weights <- unname(mix$pro[order(mix$mean)])
    grid <- seq(min(ear), max(ear), length.out = 120)
    closed <- weights[1] * dnorm(grid, fit$closed_mu, fit$closed_sd)
    open <- weights[2] * dnorm(grid, fit$ear_open_mu, fit$ear_open_sd)
    list(participant_code = d$sessions$participant_code[match(id, d$sessions$session_id)],
         samples = head(ear, 400), cutoff = fit$ear_threshold,
         components = data.frame(state = c("closed", "open"), weight = weights,
                                 mean = c(fit$closed_mu, fit$ear_open_mu),
                                 sd = c(fit$closed_sd, fit$ear_open_sd)),
         density = data.frame(ear = grid, closed, open, total = closed + open))
  })
  out <- list(about = "Personal eye cut-offs from fit_ear_mixture() with weighted Mclust() curves. The configured duration can differ from the simulated recording.",
              population_cutoff = p$population$ear_threshold,
              setup_seconds = sum(unlist(p$timing$setup_ms)) / 1000, people = people)
  if (length(ids) < 2) {
    out$people[2] <- list(NULL)
    out$missing <- "Fewer than two accepted set-ups."
  }
  out
}

study_windows <- function(d, p) {
  o <- d$observations
  last <- tapply(d$trials$end_t_ms, d$trials$session_id, max)
  o <- o[is.na(o$setup_step) & o$t_ms <= last[o$session_id], ]
  w <- do.call(rbind, lapply(split(o, o$session_id), function(s) {
    me <- setup_values(d$calibrations, s$session_id[1], p$population)
    window_features(s, me, p$features$fill, p$timing)
  }))
  w <- label_windows(w, d$trials)
  w$participant_code <- d$sessions$participant_code[match(w$session_id, d$sessions$session_id)]
  w
}

window_probs <- function(w, p) {
  f <- p$features
  t(apply(as.matrix(w[f$names]), 1, function(x) {
    softmax_probs(x, f$center, f$scale, p$model$intercept, p$model$coefficients)
  }))
}

model_section <- function(w, p) {
  labels <- c(ear_z = "Eye openness relative to baseline", closed_frac = "Share with eyes closed",
              yaw_z = "Head turn from forward", pitch_z = "Head tilt from baseline",
              mar_max = "Widest mouth opening", hand_mouth_min = "Closest hand to mouth",
              hand_ear_min = "Closest hand to ear", phone_score = "Strongest phone detection",
              cup_score = "Strongest cup or bottle detection", food_score = "Strongest food detection",
              blink_rate = "Blinks per minute")
  f <- p$features$names
  set.seed(31)
  sample <- w[sample.int(nrow(w), min(600, nrow(w))), ]
  x <- sample[f]
  scales <- vapply(x, sd, numeric(1))
  scales[scales == 0] <- 1
  pc <- prcomp(x, scale. = scales)
  xyz <- apply(pc$x[, 1:3], 2, function(v) 2 * (v - min(v)) / diff(range(v)) - 1)
  example <- sample[1, ]
  list(about = "prcomp() projects standardised window_features() into three dimensions. label_windows() supplies trial and rest labels. softmax_probs() scores the example.",
       features = data.frame(name = f, label = unname(labels[f])),
       embedding = data.frame(x = xyz[, 1], y = xyz[, 2], z = xyz[, 3], state = sample$state),
       variance_share = pc$sdev[1:3]^2 / sum(pc$sdev^2),
       example = list(state = example$state, values = as.list(example[f]),
                      standardised = as.list(setNames(
                        (unlist(example[f]) - p$features$center) / p$features$scale, f)),
                      scores = as.list(setNames(example_scores(example, p), p$states)),
                      probabilities = as.list(setNames(window_probs(example, p)[1, ], p$states))))
}

# The linear score of each state before softmax, step 2 of softmax_probs().
example_scores <- function(example, p) {
  z <- (unlist(example[p$features$names]) - p$features$center) / p$features$scale
  as.vector(p$model$intercept + as.vector(p$model$coefficients %*% z))
}

problem_section <- function(d, p) {
  # 0.25 is the eye cut-off often copied from tutorials: the counter-example the
  # talk opens with. It is never a Blink setting. Each person's Normal-trial
  # frames are compared with it and with their own fitted cut-off.
  guessed <- 0.25
  breaks <- seq(0.10, 0.42, by = 0.01)
  ok <- d$calibrations$quality == "accepted"
  people <- lapply(unique(d$calibrations$session_id[ok]), function(id) {
    o <- d$observations[d$observations$session_id == id, ]
    tr <- d$trials[d$trials$session_id == id & d$trials$instructed == "Normal" &
                     d$trials$excluded == 0, ]
    normal <- Reduce(`|`, lapply(seq_len(nrow(tr)), function(i)
      o$t_ms >= tr$start_t_ms[i] & o$t_ms < tr$end_t_ms[i]), FALSE)
    ear <- o$ear_avg[normal & is.na(o$setup_step) & !is.na(o$ear_avg)]
    setup <- o$ear_avg[!is.na(o$setup_step) & !is.na(o$ear_avg)]
    fit <- fit_ear_mixture(setup)
    h <- graphics::hist(pmin(pmax(ear, min(breaks)), max(breaks) - 1e-9), breaks = breaks,
                        plot = FALSE)
    list(participant_code = d$sessions$participant_code[match(id, d$sessions$session_id)],
         n_frames = length(ear), open_mu = fit$ear_open_mu, cutoff = fit$ear_threshold,
         share_below_guess = mean(ear < guessed), share_below_own = mean(ear < fit$ear_threshold),
         counts = h$counts)
  })
  list(about = "Normal-trial eye openness per person against a copied cut-off and against fit_ear_mixture() on their own set-up.",
       guessed_cutoff = guessed, breaks = breaks, people = people)
}

head_section <- function(d, p) {
  # The same head angle, scored against each person's set-up and against the population (yaw_z).
  angle <- -12
  cal <- d$calibrations[d$calibrations$quality == "accepted", ]
  cal$participant_code <- d$sessions$participant_code[match(cal$session_id, d$sessions$session_id)]
  pop <- p$population
  list(about = "Set-up yaw from the calibrations table; z = (angle - mean) / sd, the yaw_z feature.",
       angle = angle, flag_z = p$head_pose_z,
       population = list(yaw_mu = pop$yaw_mu, yaw_sd = pop$yaw_sd, z = (angle - pop$yaw_mu) / pop$yaw_sd),
       people = data.frame(participant_code = cal$participant_code, yaw_mu = cal$yaw_mu,
                           yaw_sd = cal$yaw_sd, z = (angle - cal$yaw_mu) / cal$yaw_sd))
}

params_section <- function(p) {
  # make_params_v1.R assembles the fields. export_params() serializes all of them.
  producers <- list(params_version = "make_params_v1.R", created_utc = "format(Sys.time())",
                    trained_on = "make_params_v1.R", calibrated = "calibration_passes",
                    states = "BLINK_STATES", population = "population_values",
                    features = "train_model + fitted_values", model = "model_numbers",
                    events = "choose_events", alerts = "yaml::read_yaml",
                    timing = "yaml::read_yaml", head_pose_z = "yaml::read_yaml")
  list(about = "export_params() writes every field assembled by make_params_v1.R. The creation time belongs to the source file.",
       content = p, writers = setNames(as.list(rep("export_params", length(p))), names(p)),
       producers = producers)
}

ear_section <- function(setup, p) {
  # The compressed demo has no three-second closure. Simulate a full-length
  # closed step with this person's fitted baseline, without modifying the log.
  me <- setup$people[[1]]
  if (is.null(me)) return(list(about = "Eye trace from simulate_session().", trace = NULL,
                               cutoff = NULL, missing = "No accepted personal set-up."))
  sim <- sim_params()
  sim$hz <- p$timing$observation_hz
  sim$ear_open_mu <- me$components$mean[2]
  sim$ear_closed_mu <- me$components$mean[1]
  sim$ear_within_sd <- me$components$sd[2]
  sim$ear_open_between_sd <- sim$missing_prob <- sim$face_loss_rate <- 0
  t <- (seq_len(20 * sim$hz) - 1) / sim$hz
  closed <- t >= 10 & t < 10 + p$timing$setup_ms$closed / 1000
  obs <- simulate_session(params = sim, seed = 31, participant = me$participant_code,
                          states = rep("Normal", length(t)),
                          setup_step = ifelse(closed, "closed", "blink"))$observations
  list(about = "New simulate_session() illustration using the first fitted baseline, ordinary blinks and the configured closed-eyes step with full visibility.",
       participant_code = me$participant_code, cutoff = me$cutoff,
       trace = data.frame(time_s = t, ear = obs$ear_avg))
}

cutoffs_section <- function(d, p) {
  # Use the first illustration where both methods trigger and the counts differ.
  for (id in d$sessions$session_id) {
    replay <- cutoff_replay(d, p, id)
    if (replay$n_events > 0 && replay$n_events < replay$single_alarms) return(replay)
    if (id == d$sessions$session_id[1]) first <- replay
  }
  first
}

cutoff_replay <- function(d, p, id) {
  e <- p$events
  o <- d$observations
  s <- o[o$session_id == id & is.na(o$setup_step), ]
  start <- min(s$t_ms)
  s <- s[s$t_ms <= start + 60000, ]
  me <- setup_values(d$calibrations, id, p$population)
  w <- window_features(s, me, p$features$fill, p$timing)
  times <- seq(start + p$timing$window_ms, max(s$t_ms), by = p$timing$step_ms)
  prob <- window_probs(w, p)[match(times, w$t_end_ms), match("Drowsy", p$states)]
  prob[s$visibility[findInterval(times, s$t_ms)] <= 0] <- NA_real_
  above <- prob[!is.na(prob)] >= e$enter_prob
  events <- events_from_probs(times - start, prob, e$enter_prob, e$exit_prob, e$min_event_ms)
  out <- list(about = "Drowsy softmax_probs() replay with events_from_probs() versus upward crossings. Times are relative to the end of set-up.",
              session_id = id, trace = data.frame(t_ms = times - start, p_drowsy = prob),
              enter_prob = e$enter_prob, exit_prob = e$exit_prob, min_event_ms = e$min_event_ms,
              single_alarms = sum(diff(c(FALSE, above)) == 1), events = events, n_events = nrow(events))
  if (anyNA(prob)) out$missing <- "No score when the face or window measurements are unavailable."
  out
}

escalation_section <- function(p) {
  a <- p$alerts
  states <- setdiff(p$states, "Normal")
  list(about = "Alert delays copied from settings.yml by export_params(), in seconds.",
       states = data.frame(state = states, warning_s = a$warning_after_ms / 1000,
                           critical_s = ifelse(states %in% a$critical_states,
                                               a$critical_after_ms / 1000, NA_real_)),
       missing = "States outside critical_states never escalate to CRITICAL.")
}

event_section <- function(d, db) {
  about <- "Logged replay from write_sim_replay(), its brief_export() row and the event_window() used by black_box_plot(), centred on onset."
  ev <- d$events
  last <- tapply(d$observations$t_ms, d$observations$session_id, max)
  ev <- ev[ev$start_t_ms >= 10000 & ev$start_t_ms + 10000 <= last[ev$session_id], ]
  if (!nrow(ev)) return(list(about = about, row = NULL, brief = NULL, measurements = NULL,
                             missing = "No event with ten seconds on each side of onset."))
  e <- ev[order(ev$behavior != "Drowsy")[1], ]
  b <- brief_export(db)
  b <- b[b$Session_ID == e$session_id & b$Timestamp_UTC == e$start_utc &
           b$Behavior == e$behavior & b$Confidence == e$peak_prob, ]
  stopifnot(nrow(b) == 1)
  w <- event_window(d$observations, e)
  w$t_s <- (w$t_ms - e$start_t_ms) / 1000
  cols <- c("t_s", "ear_avg", "yaw_deg", "pitch_deg", paste0("p_", c("normal", "drowsy",
            "distracted", "phone", "eating", "drinking")), "primary_state", "visibility")
  list(about = about, row = as.list(e), brief = as.list(b[setdiff(names(b), "Timestamp_UTC")]),
       measurements = w[w$t_s < 10, cols],
       missing = "The simulator leaves ear_min, head_pose and reason unset, including EAR and Head_Pose in the brief. Gaps indicate unavailable measurements or predictions.")
}

# Deliberately invalid contrast. Random folds let neighbouring windows from the
# same person leak into training. Reassemble predictions before scoring trials.
leaky_split <- function(w, trials, p, dmd) {
  outside <- NULL
  if (file.exists(dmd)) {
    rows <- read_outside(dmd, "DMD")
    stopifnot("simulated" %in% names(rows), all(rows$simulated %in% TRUE))
    outside <- outside_windows(rows, p$population, p$features$fill, p$timing)
  }
  set.seed(31)
  folds <- sample(rep_len(1:5, nrow(w)))
  scores <- do.call(rbind, lapply(unique(folds), function(i) {
    train <- w[folds != i, ]
    test <- w[folds == i, ]
    stopifnot(all(test$participant_code %in% train$participant_code))
    model <- train_model(rbind(train, outside), p$states, p$features$names)
    cbind(test[c("session_id", "t_end_ms")], predict_probs(model, test))
  }))
  pred <- trial_predictions(scores, trials, p$states, p$timing$step_ms)
  list(label = "leaky", method = "Five random window folds share people. Invalid for new drivers.",
       accuracy = accuracy_table(pred, p$states)$accuracy, n_trials = nrow(pred),
       n_people = length(unique(trials$participant_code)))
}

lopo_section <- function(pred, r, w, trials, p, dmd) {
  people <- lapply(split(pred, pred$participant_code), function(x) {
    data.frame(participant_code = x$participant_code[1], n_trials = nrow(x),
               accuracy = accuracy_table(x, p$states)$accuracy)
  })
  list(about = "Held-out trials from trial_predictions() and accuracy_table(), compared with a deliberately leaky train_model() split.",
       per_person = do.call(rbind, people), accuracy = r$accuracy$accuracy,
       accuracy_ci = unname(r$accuracy_ci), n_trials = r$n_trials, n_people = r$n_people,
       leaky = leaky_split(w, trials, p, dmd))
}

bootstrap_section <- function(pred) {
  # Capture the metric on each package draw. cluster_boot_ci returns only quantiles.
  draws <- numeric(2000)
  i <- 0L
  ci <- cluster_boot_ci(pred, function(x) {
    i <<- i + 1L
    draws[i] <<- mean(x$instructed == x$predicted)
    draws[i]
  }, B = length(draws), seed = 1)
  set.seed(31)
  correct <- pred$instructed == pred$predicted
  naive <- replicate(length(draws), mean(sample(correct, replace = TRUE)))
  naive_ci <- quantile(naive, c(.025, .975), names = FALSE)
  list(about = "cluster_boot_ci() resamples people for a 95% percentile interval. The naive trial bootstrap ignores dependence and is shown only as a contrast.",
       replicates = draws, ci = unname(ci), width = unname(diff(ci)),
       naive_ci = naive_ci, naive_width = diff(naive_ci))
}

reliability_section <- function(r) {
  list(about = "Held-out confidence bins and Brier scores from trial_confidence().",
       rows = r$reliability, brier = r$brier, brier_no_skill = r$brier_no_skill)
}

hypotheses_section <- function(r, personal, population, trials, p) {
  notes <- character()
  h1 <- r$h1
  if (!is.null(h1) && !is.null(population)) {
    score <- function(run) per_person_scores(run$lopo, trials, run$fold_events, p$states)
    arms <- merge(score(personal), score(population), by = "participant_code",
                  suffixes = c("_personal", "_population"))
    h1$per_person <- merge(arms, h1$per_person, by = "participant_code")
    # Rates rest on very little Normal time in the simulated study: show the counts too.
    ok <- trials[trials$excluded == 0 & trials$instructed == "Normal", ]
    normal_s <- tapply((ok$end_t_ms - ok$start_t_ms) / 1000, ok$participant_code, sum)
    h1$per_person$normal_seconds <- as.numeric(normal_s[h1$per_person$participant_code])
    hours <- h1$per_person$normal_seconds / 3600
    h1$per_person$false_count_personal <- round(h1$per_person$false_per_normal_hour_personal * hours)
    h1$per_person$false_count_population <- round(h1$per_person$false_per_normal_hour_population * hours)
    if (is.null(h1$test)) notes <- c(notes, h1_test_note(h1))
    h1 <- c(h1[setdiff(names(h1), "test")],
            list(statistic = unname(h1$test$statistic), p = h1$test$p.value,
                 mean_recall_diff = mean(h1$per_person$recall_diff)))
  } else {
    h1 <- NULL
    notes <- c(notes, "Paired H1 results or the population run are unavailable.")
  }
  h2 <- r$h2
  if (!is.null(h2)) {
    h2$exploratory <- NULL
    h2$pooled_naive_r <- if (nrow(h2$ratings) >= 2) {
      suppressWarnings(cor(h2$ratings$score, h2$ratings$eye_closure))
    } else NA_real_
    if (anyNA(h2, recursive = TRUE)) notes <- c(notes, "Insufficient variation or complete repeated ratings.")
  } else notes <- c(notes, "No H2 ratings in results.")
  out <- list(about = "per_person_scores() and h1_per_person() compare false alarms per Normal hour and recall. h2_fatigue() relates KSS score to eye closure within people. Pooled cor() ignores people.",
              h1 = h1, h2 = h2)
  if (length(notes)) out$missing <- paste(notes, collapse = " ")
  out
}

challenge_section <- function(pred) {
  # Replay consecutive held-out trial predictions, never fabricate outcomes.
  prior <- formals(challenge_score)
  grid <- seq(0, 1, length.out = 101)
  right <- pred$instructed == pred$predicted
  tries <- lapply(seq_len(min(8, nrow(pred))), function(i) {
    answers <- right[seq_len(i)]
    score <- challenge_score(answers)
    score$posterior <- as.list(score$posterior)
    score$density <- data.frame(accuracy = grid, density = dbeta(grid, score$posterior$a,
                                                                 score$posterior$b))
    c(list(instructed = pred$instructed[i], predicted = pred$predicted[i], right = right[i],
           x = sum(answers), n = i), score)
  })
  out <- list(about = "Replay of the first held-out trials as Challenge tries. challenge_score() gives exact intervals and dbeta() draws each posterior.",
              prior_a = prior$prior_a, prior_b = prior$prior_b, tries = tries)
  if (length(tries) < 8) out$missing <- "Fewer than eight trials available."
  out
}

samplesize_section <- function() {
  widths <- ci_width_by_n(seed = 1)
  widths$half_width_pp <- widths$mean_ci_width * 100 / 2
  list(about = "ci_width_by_n() simulates average 95% interval widths under planning assumptions.",
       rows = widths)
}

outside_section <- function(r) {
  out <- list(about = "outside_test() checks Drowsy predictions on simulated outside videos.")
  if (is.null(r$outside)) {
    out$missing <- "Outside predictions are unavailable."
    return(c(out, list(per_video = NULL, auc = NULL, auc_ci = NULL, recall_drowsy = NULL,
                       alert_event_share = NULL, n_videos = NULL)))
  }
  if (anyNA(r$outside, recursive = TRUE)) out$missing <- "Insufficient valid video scores or labels."
  c(out, r$outside)
}

build_numbers <- function(dir) {
  set.seed(31)
  path <- function(name) file.path(dir, name)
  db <- path("study.sqlite")
  d <- load_blink(db)
  r <- readRDS(path("results.rds"))
  p <- jsonlite::fromJSON(path("params_v1_simulated.json"))
  if (!isTRUE(r$simulated) || !identical(p$params_version, "v1-simulated") ||
      !identical(p$trained_on, "simulated data") || !nrow(d$sessions) ||
      !all(d$sessions$params_version %in% "simulated" & d$sessions$session_type %in% "study")) {
    stop("Presentation export requires a wholly simulated study.")
  }
  personal <- readRDS(path("lopo_personal.rds"))
  population <- if (file.exists(path("lopo_population.rds"))) readRDS(path("lopo_population.rds"))
  files <- c("study.sqlite", "params_v1_simulated.json", "results.rds", "lopo_personal.rds",
             "lopo_population.rds", "dmd.csv", "uta.csv")
  code <- function(id) d$sessions$participant_code[match(id, d$sessions$session_id)]
  d$trials$participant_code <- code(d$trials$session_id)
  trials <- subset(d$trials, excluded == 0 & is.na(note))
  pred <- trial_predictions(personal$lopo, trials, p$states, p$timing$step_ms)
  pred$participant_code <- code(pred$session_id)
  stopifnot(nrow(pred) == r$n_trials, length(unique(pred$participant_code)) == r$n_people,
            accuracy_table(pred, p$states)$accuracy == r$accuracy$accuracy)
  w <- study_windows(d, p)
  setup <- setup_section(d, p)
  sections <- list(
    meta = meta_section(r, p, files[file.exists(path(files))]),
    problem = problem_section(d, p), setup = setup, model = model_section(w, p),
    head = head_section(d, p), params = params_section(p),
    ear = ear_section(setup, p), cutoffs = cutoffs_section(d, p),
    escalation = escalation_section(p), event = event_section(d, db),
    lopo = lopo_section(pred, r, w, trials, p, path("dmd.csv")),
    bootstrap = bootstrap_section(pred), reliability = reliability_section(r),
    hypotheses = hypotheses_section(r, personal, population, d$trials, p),
    challenge = challenge_section(pred), samplesize = samplesize_section(),
    outside = outside_section(r)
  )
  stamp <- list(simulated = TRUE, label = "Simulated: shows the method, not a result")
  lapply(sections, function(s) c(stamp, s))
}

write_numbers <- function(numbers, out) {
  # Significant digits preserve small p-values. Retain the source params verbatim
  # as numeric values so the illustrated model remains reproducible.
  rounded <- function(x) {
    if (is.data.frame(x)) {
      x[] <- lapply(x, rounded)
    } else if (is.list(x)) {
      x <- lapply(x, rounded)
    } else if (is.double(x)) {
      x <- signif(x, 6)
    }
    x
  }
  data <- rounded(numbers)
  data$params$content <- numbers$params$content
  json <- jsonlite::toJSON(data, auto_unbox = TRUE, pretty = TRUE, digits = NA,
                           null = "null", na = "null", rownames = FALSE)
  dir.create(dirname(out), recursive = TRUE, showWarnings = FALSE)
  writeLines(c("// Generated by presentation/tools/export_numbers.R. Do not edit.",
               paste0("window.BLINK_NUMBERS = ", json, ";")), out, useBytes = TRUE)
}

if (sys.nframe() == 0L) {
  args <- script_args(list(dir = "data/demo", out = "presentation/data/numbers.js"))
  write_numbers(build_numbers(args$dir), args$out)
}
