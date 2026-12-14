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

#' Start rendering a session PDF in a background process (returns a promise resolving to the PDF path).
render_session_report_async <- function(root, db, session_id) {
  quarto <- Sys.which("quarto")
  if (!nzchar(quarto)) stop("Quarto CLI is required to export the session report.", call. = FALSE)
  dir <- tempfile("blink-report-")
  dir.create(dir)
  template <- file.path(dir, "session_report.qmd")
  file.copy(file.path(root, "r/quarto/session_report.qmd"), template)
  params <- file.path(dir, "params.yml")
  yaml::write_yaml(list(session_id = session_id, db = normalizePath(db, mustWork = TRUE),
                        root = normalizePath(root, mustWork = TRUE)), params)
  proc <- processx::process$new(quarto, c("render", template, "--execute-params", params),
                                stdout = "|", stderr = "2>&1")
  pdf <- file.path(dir, "session_report.pdf")
  promises::promise(function(resolve, reject) {
    poll <- function() {
      if (proc$is_alive()) {
        later::later(poll, 0.25)
        return()
      }
      status <- proc$get_exit_status()
      log <- proc$read_all_output()
      if (!identical(status, 0L) || !file.exists(pdf)) {
        unlink(dir, recursive = TRUE)
        reject(simpleError(paste0("Session report did not render: ", log)))
        return()
      }
      ready <- tempfile(paste0("blink-", session_id, "-"), fileext = ".pdf")
      ok <- file.copy(pdf, ready, overwrite = TRUE)
      unlink(dir, recursive = TRUE)
      if (!ok) {
        reject(simpleError("Could not save the session report."))
      } else {
        resolve(list(session_id = session_id, path = ready))
      }
    }
    poll()
  })
}

#' What the study results in the report are, said in one place so that no chapter can forget it.
study_status_note <- function(simulated, n_people, n_trials) {
  if (isTRUE(simulated)) {
    sprintf(paste("The study with volunteers has not been run yet. The study results in this report",
                  "come from a **simulated study** of %d artificial drivers (%d acted trials):",
                  "they show that the method works from start to finish,",
                  "not how accurate Blink is on real people."), n_people, n_trials)
  } else {
    sprintf("The study results come from %d volunteers and %d acted trials.", n_people, n_trials)
  }
}
