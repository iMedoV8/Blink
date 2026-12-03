REQUIRED_KEYS <- c("params_version", "created_utc", "trained_on", "calibrated", "states",
                   "population", "features", "model", "events", "alerts", "timing", "head_pose_z")

#' Write models/params_vN.json. Refuses a list with a missing key.
export_params <- function(params, path) {
  missing <- setdiff(REQUIRED_KEYS, names(params))
  if (length(missing) > 0) stop("params missing: ", paste(missing, collapse = ", "), call. = FALSE)
  if (!is.null(params$alerts$critical_states)) {
    params$alerts$critical_states <- I(params$alerts$critical_states)   # a JSON list, even of one
  }
  json <- jsonlite::toJSON(params, auto_unbox = TRUE, digits = NA, pretty = TRUE)
  writeLines(json, path)
  invisible(path)
}
