# Run from the project folder: Rscript r/blinkstats/inst/scripts/coverage_check.R
pkgload::load_all("r/blinkstats", quiet = TRUE)

accuracy <- accuracy_coverage()
auc <- outside_auc_coverage()
cat(sprintf("Trial accuracy interval coverage (10 people): %.1f%% (%d/%d)\n",
            100 * mean(accuracy), sum(accuracy), length(accuracy)))
cat(sprintf("Outside AUC interval coverage (20 people): %.1f%% (%d/%d)\n",
            100 * mean(auc), sum(auc), length(auc)))
