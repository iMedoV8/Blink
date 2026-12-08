#' Render a selected session to a temporary PDF, then copy it to the download.
render_session_report <- function(root, db, session_id, target) {
  quarto <- Sys.which("quarto")
  if (!nzchar(quarto)) stop("Quarto CLI is required to export the session report.", call. = FALSE)
  dir <- tempfile("blink-report-")
  dir.create(dir)
  on.exit(unlink(dir, recursive = TRUE), add = TRUE)
  template <- file.path(dir, "session_report.qmd")
  file.copy(file.path(root, "r/quarto/session_report.qmd"), template)
  params <- file.path(dir, "params.yml")
  yaml::write_yaml(list(session_id = session_id, db = normalizePath(db, mustWork = TRUE),
                       root = normalizePath(root, mustWork = TRUE)), params)
  args <- c("render", template, "--execute-params", params)
  log <- system2(quarto, shQuote(args), stdout = TRUE, stderr = TRUE)
  pdf <- file.path(dir, "session_report.pdf")
  if (!file.exists(pdf) || !is.null(attr(log, "status"))) {
    stop("Session report did not render: ", paste(log, collapse = "\n"), call. = FALSE)
  }
  if (!file.copy(pdf, target, overwrite = TRUE)) stop("Could not save the session report.")
  invisible(target)
}
