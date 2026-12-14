# r/blinkstats/R/clips.R
# Training on public action clips (D-031): real faces, hands and objects measured by Blink's own
# Python code (tools/outside_clips.py). The rows stay outside the repository.

CLIP_LETTERS <- c(n = "Normal", p = "Using Phone", e = "Eating", d = "Drinking",
                  s = "Distracted", y = "Yawning", z = "Drowsy")
# Clips of people who only talk or look: Normal from start to end, unless the head is turned.
# Laughing clips are left out: people squint, and eyes that look shut would teach a wrong Normal.
NORMAL_ACTIONS <- c("k600__staring", "k600__news_anchoring", "k600__testifying")
# Not used: film clips at 240 lines (hmdb; some "talk" clips are phone calls) and babies with
# sippy cups, which look nothing like a driver drinking from a bottle or a mug.
LEFT_OUT <- "^(hmdb__|k600__sipping_cup)"

#' Measured rows with a label per row. `labels` has one line per clip: a tag and one letter per
#' second, marked by eye on the contact sheets before any model was fitted.
read_clips <- function(root) {
  clips <- utils::read.csv(file.path(root, "clips.csv"))
  files <- list.files(file.path(root, "rows"), pattern = "\\.csv$", full.names = TRUE)
  rows <- do.call(rbind, lapply(files, utils::read.csv))
  rows$action <- clips$action[match(rows$clip, clips$clip)]
  lines <- readLines(file.path(root, "labels_a.txt"))
  lines <- lines[nzchar(lines) & !startsWith(lines, "#")]
  letters_of <- stats::setNames(sub("^\\S+\\s+", "", lines), sub("\\s.*$", "", lines))
  unknown <- setdiff(names(letters_of), clips$tag)
  if (length(unknown) > 0) stop("labels for unknown clips: ", paste(unknown, collapse = ", "),
                                call. = FALSE)
  tag <- clips$tag[match(rows$clip, clips$clip)]
  second <- floor(rows$t_ms / 1000 + 0.5) + 1
  letter <- substr(unname(letters_of[tag]), second, second)
  rows$state <- unname(CLIP_LETTERS[letter])
  rows$state[is.na(letters_of[tag]) & rows$action %in% NORMAL_ACTIONS] <- "Normal"
  rows$session_id <- rows$clip
  rows[!grepl(LEFT_OUT, rows$action), ]
}

#' Set-up values for one clip. Clip people did no 23-second set-up, so their own open-eye level is
#' read from the clip itself (the upper half of the openness values, which a blink never reaches);
#' the cut-off keeps the population's ratio to it. The head uses the population values. NULL when
#' the eyes never measure as open (a face too small to read): a set-up the app would not accept.
clip_setup <- function(clip, pop, cut_ratio = pop$ear_threshold / pop$ear_open_mu) {
  ear <- clip$ear_avg[!is.na(clip$ear_avg)]
  if (length(ear) < 10) return(NULL)
  open <- stats::median(ear[ear >= stats::median(ear)])
  if (open < 1.15 * pop$ear_threshold) return(NULL)
  pop$ear_threshold <- cut_ratio * open
  pop$ear_open_mu <- open
  pop
}

#' Population values from many clips. The head spreads are the typical spread WITHIN one clip, as
#' in a personal set-up, not the spread between different cameras and people.
clip_population <- function(forward, min_sd) {
  pop <- population_values(forward$ear_avg, forward)
  within <- function(x) stats::median(tapply(x, forward$clip, stats::sd, na.rm = TRUE), na.rm = TRUE)
  for (k in c("yaw", "pitch")) {
    pop[[paste0(k, "_sd")]] <- max(within(forward[[paste0(k, "_deg")]]), min_sd[[paste0(k, "_sd")]])
  }
  pop$ear_open_sd <- max(within(forward$ear_avg), min_sd$ear_open_sd)
  pop
}

#' Windows of every clip, labelled when the whole last second carries one label. Distracted is
#' the brief's own definition, the head turned away: more than `away_deg` from the camera in a
#' Normal clip. Between `forward_deg` and `away_deg` the label is unclear, so the window is dropped.
clip_windows <- function(rows, pop, fill, timing, forward_deg = 18, away_deg = 28,
                         cut_ratio = pop$ear_threshold / pop$ear_open_mu) {
  do.call(rbind, lapply(split(rows, rows$clip), function(clip) {
    if (all(is.na(clip$state))) return(NULL)
    me <- if (is.null(clip$open_mu)) clip_setup(clip, pop, cut_ratio)
    if (!is.null(clip$open_mu)) {                          # a closed-eye copy: the original's level
      me <- pop
      me$ear_threshold <- cut_ratio * clip$open_mu[1]
      me$ear_open_mu <- clip$open_mu[1]
    }
    if (is.null(me)) return(NULL)
    w <- window_features(clip, me, fill, timing)
    if (is.null(w)) return(NULL)
    w$state <- vapply(w$t_end_ms, function(t) {
      here <- clip[clip$t_ms > t - timing$window_ms & clip$t_ms <= t, ]
      s <- unique(here$state)
      if (length(s) != 1L || is.na(s)) return(NA_character_)
      if (s != "Normal") return(s)
      turn <- stats::median(abs(here$yaw_deg), na.rm = TRUE)
      if (is.na(turn)) NA_character_ else if (turn > away_deg) "Distracted" else
        if (turn > forward_deg) NA_character_ else "Normal"
    }, "")
    w$source <- clip$source[1]
    w[!is.na(w$state), ]
  }))
}

#' Eye-closure examples: real Normal clips in which only the eyes are replaced, by long closures
#' and slow blinks. Openness and gaze are copied together from real frames with closed eyes
#' (a closed eye also reads as looking down), scaled to the person's own open-eye level. The head
#' may droop. Everything else stays real, so the model cannot spot these rows by anything else.
close_eyes <- function(rows, pop, seed = 31) {
  set.seed(seed)
  # clearly closed: well below the cut-off, so frames of eyes that only look down stay out
  real <- rows[!is.na(rows$ear_avg) & !is.na(rows$gaze_down) &
                 rows$ear_avg < 0.5 * pop$ear_threshold & abs(rows$yaw_deg) < 18, ]
  if (nrow(real) == 0) stop("no real closed-eye frames to copy", call. = FALSE)
  normal <- rows[rows$state %in% "Normal" & abs(rows$yaw_deg) < 18 & !is.na(rows$yaw_deg), ]
  do.call(rbind, lapply(split(normal, normal$clip), function(clip) {
    me <- clip_setup(clip, pop)
    if (nrow(clip) < 15 || is.null(me)) return(NULL)
    shut <- if (stats::runif(1) < 0.6) rep(TRUE, nrow(clip)) else {
      cycle <- stats::runif(1, 900, 1600)                        # slow, long blinks
      (clip$t_ms %% cycle) < cycle * stats::runif(1, 0.45, 0.7)
    }
    clip$open_mu <- me$ear_open_mu
    from <- real[sample(nrow(real), sum(shut), replace = TRUE), ]
    clip$ear_avg[shut] <- from$ear_avg * clip$open_mu[1] / pop$ear_open_mu
    clip$gaze_down[shut] <- from$gaze_down
    clip$pitch_deg <- clip$pitch_deg - stats::runif(1, 0, 12)     # the head may droop
    clip$state <- "Drowsy"
    clip$clip <- clip$session_id <- paste0(clip$clip, "~closed")
    clip
  }))
}

#' Folds that never split one source video
source_folds <- function(source, k = 5, seed = 31) {
  set.seed(seed)
  ids <- sort(unique(source))
  fold <- sample(rep_len(seq_len(k), length(ids)))
  fold[match(source, ids)]
}

#' Every state counts the same in training, however many clips it has; Normal counts more,
#' because most driving is normal and a false alarm is worse than a miss.
class_weights <- function(state, normal_weight = 3) {
  n <- table(state)
  w <- 1 / as.numeric(n[state])
  w <- ifelse(state == "Normal", normal_weight * w, w)
  w / mean(w)
}

#' One row per true action (a run of one label inside a clip) and whether an event caught it,
#' plus the false events that start during Normal time. `enter` is one cut-off, or one per state.
clip_events <- function(windows, probs, enter, exit, min_ms, step_ms = 500) {
  states <- setdiff(colnames(probs), "Normal")
  out <- lapply(split(seq_len(nrow(windows)), windows$session_id), function(i) {
    i <- i[order(windows$t_end_ms[i])]
    t <- windows$t_end_ms[i]
    truth <- unname(CLASS_STATE[windows$state[i]])
    ev <- do.call(rbind, lapply(states, function(s) {
      e <- events_from_probs(t, probs[i, s], if (length(enter) > 1) enter[[s]] else enter, exit, min_ms)
      if (nrow(e) > 0) cbind(e, state = s) else NULL
    }))
    r <- rle(truth)
    last <- cumsum(r$lengths); first <- last - r$lengths + 1L
    actions <- data.frame(session_id = windows$session_id[i[1]], source = windows$source[i[1]],
                          truth = r$values, start = t[first] - step_ms, end = t[last])
    hit <- function(k, same) {
      if (is.null(ev)) return(FALSE)
      any(ev$start_t_ms < actions$end[k] & ev$end_t_ms > actions$start[k] &
            (ev$state == actions$truth[k]) == same)
    }
    actions$caught <- vapply(seq_len(nrow(actions)), hit, logical(1), same = TRUE)
    actions$false_events <- vapply(seq_len(nrow(actions)), function(k) {
      if (is.null(ev) || actions$truth[k] != "Normal") return(0L)
      sum(ev$start_t_ms >= actions$start[k] & ev$start_t_ms < actions$end[k])
    }, integer(1))
    actions
  })
  do.call(rbind, unname(out))
}

#' One opening cut-off per state: the largest mean share caught whose false events, added up over
#' the states, stay within the limit. The states' events are independent (one tracker each), so
#' every combination can be scored by adding up the single-state results.
#' `by_state` has one row per state and cut-off: state, enter, caught, false.
choose_enter <- function(by_state, max_false) {
  states <- unique(by_state$state)
  cuts <- sort(unique(by_state$enter))
  at <- function(column) sapply(states, function(s) {
    d <- by_state[by_state$state == s, ]
    d[[column]][match(cuts, d$enter)]
  })
  caught <- at("caught"); false <- at("false")
  combos <- as.matrix(expand.grid(rep(list(seq_along(cuts)), length(states))))
  total <- function(m) rowSums(sapply(seq_along(states), function(j) m[combos[, j], j]))
  sum_false <- total(false); score <- total(caught) / length(states)
  ok <- which(sum_false <= max_false)
  if (length(ok) == 0) ok <- which.min(sum_false)
  top <- ok[score[ok] >= max(score[ok]) - 1e-9]
  pick <- top[which.min(sum_false[top])]                 # equally good: the fewest false events
  list(enter = stats::setNames(cuts[combos[pick, ]], states), caught = score[pick],
       false = sum_false[pick],
       by_state = stats::setNames(caught[cbind(combos[pick, ], seq_along(states))], states))
}

#' The clip results per behaviour for the report: how many actions were caught, with the exact
#' (Clopper-Pearson) interval. Actions shorter than `min_ms` cannot open an event and are left out.
clip_action_table <- function(events, states = setdiff(BLINK_STATES, "Normal"), min_ms = 2000) {
  long <- events[events$truth != "Normal" & events$end - events$start >= min_ms, , drop = FALSE]
  do.call(rbind, lapply(states, function(s) {
    d <- long[long$truth == s, , drop = FALSE]
    n <- nrow(d)
    ci <- if (n > 0) stats::binom.test(sum(d$caught), n)$conf.int else c(NA_real_, NA_real_)
    data.frame(behaviour = s, caught = sum(d$caught), actions = n, videos = length(unique(d$source)),
               share = if (n > 0) mean(d$caught) else NA_real_, lower = ci[1], upper = ci[2])
  }))
}

#' False events during the Normal parts of the clips, with the Normal minutes behind the rate
clip_false_rate <- function(events) {
  normal <- events[events$truth == "Normal", , drop = FALSE]
  minutes <- sum(normal$end - normal$start) / 60000
  list(events = sum(normal$false_events), minutes = minutes,
       per_5_min = 5 * sum(normal$false_events) / minutes)
}
