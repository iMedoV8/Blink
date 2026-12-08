# r/blinkstats/tests/testthat/test-orders.R
settings <- list(trials = list(reps = 2, duration_ms = 10000, rest_ms = 5000,
                               normal_block_ms = 120000))

test_that("EXPERIMENT: a Normal block opens each light; behaviours twice per light; reproducible", {
  a <- make_order(1, settings, seed = 1001)
  expect_equal(nrow(a), 26)                           # 24 acted trials + 2 Normal blocks
  acted <- a[is.na(a$note), ]
  expect_true(all(table(acted$instructed, acted$lighting) == 2))
  expect_equal(a$note[c(1, 14)], c("normal block", "normal block"))
  expect_equal(a$duration_ms[c(1, 14)], c(120000, 120000))
  expect_equal(a$lighting[1:13], rep("bright", 13))   # odd numbers start in bright light
  expect_equal(make_order(2, settings, seed = 1002)$lighting[1], "dim")
  expect_identical(a, make_order(1, settings, seed = 1001))
  expect_equal(tail(a$rest_ms, 1), 0L)
})
