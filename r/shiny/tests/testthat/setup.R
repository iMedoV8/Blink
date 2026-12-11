# r/shiny/tests/testthat/setup.R
options(sass.cache = FALSE)
# Run the dashboard tests from the project folder:
#   Rscript -e 'testthat::test_dir("r/shiny/tests/testthat")'
root <- normalizePath("../../../..")                         # tests run in r/shiny/tests/testthat
Sys.setenv(BLINK_ROOT = root)
pkgload::load_all(file.path(root, "r/blinkstats"), quiet = TRUE)
db <- tempfile(fileext = ".sqlite")
write_sim_db(simulate_study(2, duration_s = 120, seed = 2), db,   # a seed whose replay has events
             file.path(root, "python_app/storage/schema.sql"))
Sys.setenv(BLINK_DB = db)
