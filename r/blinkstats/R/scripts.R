#' Read named --key=value arguments over a list of defaults
#' @export
script_args <- function(defaults, args = commandArgs(trailingOnly = TRUE)) {
  for (arg in args) {
    match <- regmatches(arg, regexec("^--([^=]+)=(.*)$", arg))[[1]]
    if (length(match) == 0L) stop("expected --key=value: ", arg, call. = FALSE)
    key <- match[2]
    if (!key %in% names(defaults)) stop("unknown argument: ", key, call. = FALSE)
    defaults[[key]] <- match[3]
  }
  defaults
}

# Use local demo inputs for a simulated study when the default outside file is absent.
outside_input <- function(explicit, default, db, demo_file, simulated) {
  if (!is.null(explicit)) return(path.expand(explicit))
  default <- path.expand(default)
  if (file.exists(default) || !simulated) return(default)
  candidates <- c(file.path(dirname(db), demo_file), file.path("data/demo", demo_file))
  available <- candidates[file.exists(candidates)]
  if (!length(available)) return(default)
  cat("Using simulated outside rows from", available[1], "\n")
  available[1]
}
