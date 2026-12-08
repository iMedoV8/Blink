# r/blinkstats/R/black_box.R
#' The Black Box chart of one event: probabilities and measurements around it, the event shaded.
#' The guide's black_box_plot() (Phase 2 Step 4), drawn in the Blink Lab look (DESIGN.md,
#' design/stills/lab-04-black-box.png). Time is in seconds from the event's start.
#' @export
black_box_plot <- function(obs, event, seconds = 10) {
  w <- event_window(obs, event, seconds)
  start <- event$start_t_ms
  end <- if (is.na(event$end_t_ms)) max(w$t_ms) else event$end_t_ms
  t_s <- (w$t_ms - start) / 1000
  probs <- c(p_normal = "Normal", p_drowsy = "Drowsy", p_distracted = "Distracted",
             p_phone = "Using Phone", p_eating = "Eating", p_drinking = "Drinking")
  lane <- function(name, series, value) {
    data.frame(t_s = t_s, value = if (is.null(value)) NA_real_ else value, lane = name,
               series = series)
  }
  long <- rbind(do.call(rbind, lapply(names(probs), function(k) lane("Probability", probs[[k]], w[[k]]))),
                lane("EAR", "EAR", w$ear_avg), lane("Yaw", "Yaw", w$yaw_deg),
                lane("Pitch", "Pitch", w$pitch_deg))
  long$lane <- factor(long$lane, levels = c("Probability", "EAR", "Yaw", "Pitch"))
  labels <- c(Probability = "Probability", EAR = "EAR\neye openness", Yaw = "Yaw\ndegrees",
              Pitch = "Pitch\ndegrees")
  colours <- c(BEHAVIOUR_COLOURS[unname(probs)], CHANNEL_COLOURS_LIGHT[c("EAR", "Yaw", "Pitch")])
  marks <- c(0, (end - start) / 1000)

  ggplot2::ggplot(long, ggplot2::aes(t_s, value, colour = series, group = series)) +
    ggplot2::annotate("rect", xmin = marks[1], xmax = marks[2], ymin = -Inf, ymax = Inf,
                      fill = BEHAVIOUR_COLOURS[[event$behavior]], alpha = 0.12) +
    ggplot2::geom_vline(xintercept = marks, colour = "#647184", linewidth = 0.4) +
    ggplot2::geom_blank(data = data.frame(t_s = 0, value = c(0, 1), series = "Normal",
                                          lane = factor("Probability", levels = levels(long$lane)))) +
    ggplot2::geom_line(linewidth = 0.6, na.rm = TRUE) +
    ggplot2::scale_colour_manual(values = colours, breaks = unname(probs), name = NULL) +
    ggplot2::scale_x_continuous(labels = function(x) paste0(ifelse(x > 0, "+", ""), x, " s")) +
    ggplot2::scale_y_continuous(breaks = scales::extended_breaks(n = 3)) +
    ggplot2::facet_grid(lane ~ ., scales = "free_y", switch = "y",
                        labeller = ggplot2::as_labeller(labels)) +
    ggplot2::labs(x = "Seconds from the event's start", y = NULL) +
    theme_blink(11) +
    ggplot2::theme(legend.position = "top", legend.justification = "right",
                   legend.text = ggplot2::element_text(colour = "#4A5869"),
                   strip.placement = "outside",
                   strip.text.y.left = ggplot2::element_text(angle = 0, hjust = 0, face = "bold"),
                   panel.grid.major.y = ggplot2::element_blank(),
                   panel.heights = grid::unit(c(2.4, 1, 1, 1), "null"))
}
