# r/blinkstats/R/orders.R
#' One participant's order: in each light, a 2-minute Normal block, then each behaviour
#' `reps` times in random order. Odd numbers start in bright light, even numbers in dim light.
make_order <- function(participant_number, settings, seed) {
  set.seed(seed)
  tr <- settings$trials
  block <- function(light) {
    acted <- data.frame(instructed = sample(rep(BLINK_STATES, each = tr$reps)), lighting = light,
                        duration_ms = tr$duration_ms, note = NA_character_)
    normal <- data.frame(instructed = "Normal", lighting = light,
                         duration_ms = tr$normal_block_ms, note = "normal block")
    rbind(normal, acted)
  }
  lights <- if (participant_number %% 2 == 1) c("bright", "dim") else c("dim", "bright")
  d <- rbind(block(lights[1]), block(lights[2]))
  d$order_index <- seq_len(nrow(d))
  d$rest_ms <- rep(tr$rest_ms, nrow(d))
  d$rest_ms[nrow(d)] <- 0L
  d[c("order_index", "instructed", "lighting", "duration_ms", "rest_ms", "note")]
}
