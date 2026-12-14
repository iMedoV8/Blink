# The report (specs/032-final-report): honest labels, and no accuracy figure typed by hand.
paper <- function() readLines(testthat::test_path("../../../quarto/paper.qmd"))

test_that("ACCURACY: the status note says simulated results are simulated", {
  expect_match(study_status_note(TRUE, 6, 144), "simulated")
  expect_match(study_status_note(TRUE, 6, 144), "study with volunteers has not been run")
  expect_false(grepl("simulated", study_status_note(FALSE, 11, 264)))
})

test_that("ACCURACY: the report states the study's status in the summary and before the results", {
  x <- paper()
  expect_true(any(grepl("^status <- study_status_note\\(res\\$simulated", x)))
  notes <- grep("`r status`", x, fixed = TRUE)
  expect_gte(length(notes), 2)
  summary_at <- grep("^# Summary", x); intro_at <- grep("^# Introduction", x)
  results_at <- grep("^## Results: the study", x)
  expect_true(any(notes > summary_at & notes < intro_at))
  expect_true(any(notes > results_at & notes < results_at + 12))
})

test_that("ACCURACY: the report types no percentage by hand outside its methods", {
  x <- paper()
  code <- cumsum(grepl("^```", x)) %% 2 == 1
  prose <- gsub("`r [^`]*`", "", x[!code])            # inline R is computed, so it is allowed
  prose <- gsub("\\{#[^}]*\\}", "", prose)              # picture widths
  hits <- grep("[0-9]+(\\.[0-9]+)? ?\\\\?%", prose, value = TRUE)
  expect_equal(hits[!grepl("95% (confidence |bootstrap |exact )?interval|middle 95%|\"80%\"", hits)], character())
})

test_that("SAFETY: the report source holds no student ID", {
  # they live in data/report/team.yml, which Git ignores (specs/033-open-source)
  expect_false(any(grepl("\\b[0-9]{9}\\b|\\bid:", paper()[1:40])))
})
