test_that("ACCURACY: refit LOPO never lets the tested person into any fitted value", {
  people <- c("P1", "P2", "P3", "P4")
  states <- c("Normal", "Drowsy")
  seen <- list()
  build <- function(train, test) {                    # a spy: records who each fit saw
    seen[[length(seen) + 1]] <<- list(train = train, test = test)
    mk <- function(ps) data.frame(participant_code = rep(ps, each = 5),
                                  session_id = rep(ps, each = 5),
                                  t_end_ms = rep(1:5, length(ps)) * 500,
                                  state = rep(c("Normal", "Normal", "Drowsy", "Drowsy", "Drowsy"),
                                              length(ps)),
                                  a = rep(1:5, length(ps)))
    list(train = mk(train), test = mk(test))
  }
  out <- lopo_refit(people, build, states, "a")
  expect_equal(nrow(out), 20)
  for (s in seen) expect_false(s$test %in% s$train)

  seen <- list()                                      # nested: the outer person is in no inner fold
  trials <- data.frame(session_id = rep(people, each = 2), instructed = states,
                       start_t_ms = c(0, 1000), end_t_ms = c(1000, 3000), excluded = 0)
  grid <- data.frame(enter_prob = 0.6, exit_prob = 0.4, min_event_ms = 1000)
  ev <- nested_events(people, build, trials, states, "a", grid)
  expect_equal(names(ev), people)
  expect_length(seen, 4 * 3)
  for (k in 1:4) for (s in seen[(k - 1) * 3 + 1:3]) {
    expect_false(people[k] %in% c(s$train, s$test))
  }
})
