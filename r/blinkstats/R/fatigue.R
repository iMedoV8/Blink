# r/blinkstats/R/fatigue.R
#' H2: eye closure (share of frames below the person's cut-off) in the minutes before each rating,
#' counting only the drive (frames after drive_start_by_session), never the acted trials before it
eye_closure_before <- function(obs, kss, threshold_by_session, drive_start_by_session,
                               minutes = 5) {
  kss$eye_closure <- vapply(seq_len(nrow(kss)), function(i) {
    s <- kss$session_id[i]
    end <- kss$t_min[i] * 60000
    start <- max(end - minutes * 60000, drive_start_by_session[[s]])
    e <- obs$ear_avg[obs$session_id == s & obs$t_ms > start & obs$t_ms <= end]
    if (all(is.na(e))) return(NA_real_)          # no drive frames yet (the first rating)
    mean(e < threshold_by_session[[s]], na.rm = TRUE)
  }, numeric(1))
  kss
}
