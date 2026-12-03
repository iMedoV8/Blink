# r/blinkstats/inst/scripts/make_orders.R
# Run from the project folder: Rscript r/blinkstats/inst/scripts/make_orders.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
dir.create("data/orders", recursive = TRUE, showWarnings = FALSE)
for (i in 1:14) {                                    # a few spare codes beyond 12
  code <- sprintf("P%02d", i)
  utils::write.csv(make_order(i, settings, seed = 1000 + i),
                   file.path("data/orders", paste0(code, ".csv")), row.names = FALSE,
                   na = "")                          # an empty note, not the text "NA"
}
cat("wrote data/orders/P01.csv ... P14.csv\n")
