# Run the sentinelstats tests without installing the package (used by `make check-r` and CI).
# Run from the repository root. Fails with a non-zero exit code on any failing test.
if (!requireNamespace("testthat", quietly = TRUE)) {
  stop("testthat is not installed: install.packages('testthat')", call. = FALSE)
}
pkg <- "r/sentinelstats"
env <- new.env(parent = globalenv())
for (f in sort(list.files(file.path(pkg, "R"), pattern = "\\.R$", full.names = TRUE))) {
  sys.source(f, envir = env)
}
testthat::test_dir(file.path(pkg, "tests", "testthat"), env = env, stop_on_failure = TRUE)
