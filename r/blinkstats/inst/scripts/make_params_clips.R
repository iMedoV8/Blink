# r/blinkstats/inst/scripts/make_params_clips.R
# The model trained on public action clips (D-031): models/params_v0_2.json
# Run from the project folder, after tools/outside_clips.py:
#   Rscript r/blinkstats/inst/scripts/make_params_clips.R
# These are development results on film and web clips, NOT the study's accuracy.
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(root = "~/blink-outside", `params-out` = "models/params_v0_2.json",
                         `out-dir` = "data", final = "false", `max-false` = "4"))
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
timing <- settings$timing
MAX_FALSE_PER_5_MIN <- as.numeric(args$`max-false`)      # the team's choice

rows <- read_clips(args$root)
forward <- rows[rows$state %in% "Normal" & abs(rows$yaw_deg) < 18 & !is.na(rows$yaw_deg), ]

# Source videos set aside for one final test: nothing below looks at them until the end.
set.seed(2027)
sources <- sort(unique(rows$source))
held_out <- sample(sources, round(0.2 * length(sources)))

windows_for <- function(fit_sources) {
  fwd <- forward[forward$source %in% fit_sources, ]
  pop <- clip_population(fwd, settings$setup$min_sd)
  eyes <- fit_ear_mixture(fwd$ear_avg)
  w <- rbind(clip_windows(rows, pop, NO_HAND, timing),
             clip_windows(close_eyes(rows, pop, eyes$closed_mu, eyes$closed_sd), pop, NO_HAND, timing))
  rownames(w) <- NULL
  list(w = w, pop = pop)
}
fit_on <- function(w, set) {
  train_model(w, MODEL_CLASSES, FEATURE_NAMES, decay = set$decay,
              weights = class_weights(w$state, set$normal))
}
summarise <- function(a) {
  long <- a$truth != "Normal" & a$end - a$start >= 2000       # shorter actions cannot open an event
  list(false = sum(a$false_events) / (sum((a$end - a$start)[a$truth == "Normal"]) / 3e5),
       recall = tapply(a$caught[long], factor(a$truth[long], setdiff(BLINK_STATES, "Normal")), mean))
}

# 1. Choose the ridge strength, the weight of Normal and the event cut-offs by cross-validation
#    grouped by source video, on the development sources only.
dev <- windows_for(setdiff(sources, held_out))
w <- dev$w[!dev$w$source %in% held_out, ]
cat("Development windows per class:\n"); print(table(factor(w$state, MODEL_CLASSES)))
cat("Source videos per class:\n")
print(tapply(w$source, factor(w$state, MODEL_CLASSES), function(s) length(unique(s))))
fold <- source_folds(w$source)
grid <- expand.grid(enter_prob = c(0.5, 0.55, 0.6, 0.65, 0.7), exit_prob = c(0.3, 0.4),
                    min_event_ms = c(1000, 1500))
choices <- expand.grid(decay = c(1, 10), normal = c(1, 2, 4))
tried <- do.call(rbind, parallel::mclapply(seq_len(nrow(choices)), mc.cores = 6, FUN = function(i) {
    decay <- choices$decay[i]; normal <- choices$normal[i]
    probs <- matrix(0, nrow(w), length(MODEL_CLASSES), dimnames = list(NULL, MODEL_CLASSES))
    for (k in unique(fold)) {
      m <- fit_on(w[fold != k, ], list(decay = decay, normal = normal))
      probs[fold == k, ] <- predict_probs(m, w[fold == k, ])
    }
    s <- state_probs(probs)
    do.call(rbind, lapply(seq_len(nrow(grid)), function(g) {
      r <- summarise(clip_events(w, s, grid$enter_prob[g], grid$exit_prob[g], grid$min_event_ms[g]))
      data.frame(decay, normal, grid[g, ], false = r$false, mean_recall = mean(r$recall, na.rm = TRUE),
                 t(r$recall), check.names = FALSE)
    }))
}))
cat("\nThe trade-off: best mean share caught for each limit on false events per 5 minutes\n")
print(do.call(rbind, lapply(1:8, function(cap) {
  ok <- tried[tried$false <= cap, ]
  if (nrow(ok) == 0) NULL else cbind(limit = cap, ok[which.max(ok$mean_recall), ])
})), digits = 2, row.names = FALSE)
allowed <- tried[tried$false <= MAX_FALSE_PER_5_MIN, ]
if (nrow(allowed) == 0) allowed <- tried[which.min(tried$false), ]
best <- allowed[which.max(allowed$mean_recall), ]
cat("\nBest settings under the false-alarm limit (cross-validated):\n"); print(best, digits = 2)

# 2. One look at the source videos that were set aside: only with --final=true.
if (args$final == "true") {
model <- fit_on(w, best)
test <- dev$w[dev$w$source %in% held_out, ]
probs <- state_probs(predict_probs(model, test))
events <- clip_events(test, probs, best$enter_prob, best$exit_prob, best$min_event_ms)
final <- summarise(events)
truth <- factor(unname(CLASS_STATE[test$state]), BLINK_STATES)
pred <- factor(colnames(probs)[max.col(probs, "first")], BLINK_STATES)
long <- events[events$truth != "Normal" & events$end - events$start >= 2000, ]
cat("\nSet-aside source videos:", length(held_out), "\nActions caught (exact 95% intervals):\n")
for (s in setdiff(BLINK_STATES, "Normal")) {
  x <- long$caught[long$truth == s]
  if (length(x) > 0) {
    ci <- stats::binom.test(sum(x), length(x))$conf.int
    cat(sprintf("  %-12s %2d of %2d  (%.0f%% to %.0f%%)\n", s, sum(x), length(x), 100 * ci[1], 100 * ci[2]))
  }
}
cat(sprintf("False events per 5 minutes of Normal: %.2f\n", final$false))
cat("Window confusion matrix (rows = truth):\n"); print(round(prop.table(table(truth, pred), 1), 2))
dir.create(args$`out-dir`, showWarnings = FALSE)
saveRDS(list(tried = tried, best = best, events = events, truth = truth, pred = pred,
             held_out = held_out), file.path(args$`out-dir`, "clips_results.rds"))
}

# 3. The deployed model: the same settings, refitted on every source.
all <- windows_for(sources)
model <- fit_on(all$w, best)
numbers <- model_numbers(model)
params <- c(list(
  params_version = "v0.2",
  created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = sprintf("public action clips (Kinetics-600), %d source videos",
                       length(unique(all$w$source))),
  calibrated = FALSE, states = BLINK_STATES, population = all$pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = NO_HAND),
  model = c(list(classes = MODEL_CLASSES, class_state = unname(CLASS_STATE[MODEL_CLASSES])), numbers),
  events = as.list(best[c("enter_prob", "exit_prob", "min_event_ms")])),
  settings[c("alerts", "timing", "head_pose_z")])
export_params(params, args$`params-out`)
cat("wrote", args$`params-out`, "\n")
