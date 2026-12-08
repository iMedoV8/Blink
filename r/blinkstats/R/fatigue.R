# r/blinkstats/R/fatigue.R
#' H2: eye closure (share of frames below the person's cut-off) in the minutes before each rating,
#' counting only the drive (frames after drive_start_by_session), never the acted trials before it
eye_closure_before <- function(obs, kss, threshold_by_session, drive_start_by_session,
                               minutes = 5) {
  kss$eye_closure <- vapply(seq_len(nrow(kss)), function(i) {
    s <- kss$session_id[i]
    if (is.null(drive_start_by_session[[s]]) || is.null(threshold_by_session[[s]])) return(NA_real_)
    end <- round(kss$t_min[i] * 60000)
    start <- max(end - minutes * 60000, drive_start_by_session[[s]])
    e <- obs$ear_avg[obs$session_id == s & obs$t_ms > start & obs$t_ms <= end]
    if (all(is.na(e))) return(NA_real_)          # no drive frames yet (the first rating)
    mean(e < threshold_by_session[[s]], na.rm = TRUE)
  }, numeric(1))
  kss
}

#' Repeated-measures correlation of drive eye closure and KSS (H2).
h2_fatigue <- function(ratings) {
  complete <- stats::complete.cases(ratings[c("participant_code", "score", "eye_closure")])
  d <- ratings[complete, , drop = FALSE]
  counts <- table(d$participant_code)
  d <- d[d$participant_code %in% names(counts[counts >= 2L]), , drop = FALSE]
  d$participant_code <- factor(d$participant_code)
  n_people <- nlevels(d$participant_code)
  out <- list(r = NA_real_, ci = c(NA_real_, NA_real_), p = NA_real_, n_people = n_people,
              n_ratings = nrow(d), n_dropped = nrow(ratings) - nrow(d), ratings = d,
              exploratory = NULL)
  if (n_people < 2L || nrow(d) <= n_people + 1L) return(out)
  varying <- function(x) any(abs(x - ave(x, d$participant_code)) > sqrt(.Machine$double.eps))
  if (!varying(d$score) || !varying(d$eye_closure)) return(out)
  fit <- rmcorr::rmcorr(participant_code, eye_closure, score, d)
  out$r <- fit$r
  out$ci <- fit$CI
  out$p <- fit$p
  # Time and KSS may be inseparable or leave insufficient information for this exploratory fit.
  out$exploratory <- tryCatch({
    model <- nlme::lme(eye_closure ~ score + t_min, data = d, random = ~ 1 | participant_code)
    summary(model)$tTable
  }, error = function(e) NULL, warning = function(w) NULL)
  out
}
