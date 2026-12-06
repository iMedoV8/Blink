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
