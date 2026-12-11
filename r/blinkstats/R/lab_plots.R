# The Blink Lab look for charts (DESIGN.md), shared by the dashboard, the Black Box and the paper.

#' Behaviour colours (Okabe-Ito, DESIGN.md "Behaviours"); Unknown is grey, never green
#' @export
BEHAVIOUR_COLOURS <- c(Normal = "#009E73", Drowsy = "#CC79A7", Distracted = "#E69F00",
                       `Using Phone` = "#D55E00", Eating = "#F0E442", Drinking = "#56B4E9",
                       Unknown = "#8A8F98")

#' Hypnogram lanes, top to bottom (design/stills/lab-01-live.png)
#' @export
HYPNOGRAM_ORDER <- c("Normal", "Distracted", "Using Phone", "Eating", "Drinking", "Drowsy")

# Measurement channels on a light ground (DESIGN.md "Measurement channels")
CHANNEL_COLOURS_LIGHT <- c(State = "#121A26", EAR = "#2F6FC0", Yaw = "#A07214", Pitch = "#7656C2")

#' The shared chart theme: white panel, light grid, grey labels, no legend box
#' @export
theme_blink <- function(base_size = 12, base_family = getOption("blink.font", "")) {
  ggplot2::theme_minimal(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      plot.background = ggplot2::element_rect(fill = "#FFFFFF", colour = NA),
      panel.background = ggplot2::element_rect(fill = "#FFFFFF", colour = NA),
      panel.grid.minor = ggplot2::element_blank(),
      panel.grid.major = ggplot2::element_line(colour = "#E6EAF0", linewidth = 0.4),
      axis.text = ggplot2::element_text(colour = "#647184"),
      axis.title = ggplot2::element_text(colour = "#4A5869"),
      strip.text = ggplot2::element_text(colour = "#121A26", face = "bold", hjust = 0),
      legend.position = "none")
}

#' The recording strip: the last `seconds` of one session's rows (state as a hypnogram, then
#' EAR, yaw and pitch), the newest row at "now". A lost face (Unknown) is a gap with a grey band,
#' never a Normal line. Events overlapping the window are shaded.
#' @export
plot_recording_strip <- function(obs, events = NULL, seconds = 65) {
  now <- max(obs$t_ms)
  w <- obs[obs$t_ms > now - seconds * 1000, ]
  w <- w[order(w$t_ms), ]
  w$t_s <- (w$t_ms - now) / 1000
  lane <- function(name, value) data.frame(t_s = w$t_s, value = value, lane = name)
  long <- rbind(lane("State", match(w$primary_state, rev(HYPNOGRAM_ORDER))),   # Unknown -> NA
                lane("EAR", w$ear_avg), lane("Yaw", w$yaw_deg), lane("Pitch", w$pitch_deg))
  long$lane <- factor(long$lane, levels = c("State", "EAR", "Yaw", "Pitch"))
  labels <- c(State = "State", EAR = "EAR\neye openness", Yaw = "Yaw\ndegrees",
              Pitch = "Pitch\ndegrees")

  lost <- is.na(w$primary_state) | w$primary_state == "Unknown"
  runs <- rle(lost)
  ends <- cumsum(runs$lengths)
  starts <- ends - runs$lengths + 1
  step <- if (nrow(w) > 1) stats::median(diff(w$t_s)) else 0
  gaps <- data.frame(xmin = w$t_s[starts[runs$values]], xmax = w$t_s[ends[runs$values]] + step,
                     lane = factor(rep("State", sum(runs$values)), levels = levels(long$lane)))

  p <- ggplot2::ggplot(long, ggplot2::aes(t_s, value, colour = lane))
  if (!is.null(events) && nrow(events) > 0) {
    ev <- events[events$session_id == w$session_id[1], , drop = FALSE]
    end <- ifelse(is.na(ev$end_t_ms), now, ev$end_t_ms)
    keep <- end > now - seconds * 1000
    if (any(keep)) {
      shade <- data.frame(xmin = pmax((ev$start_t_ms[keep] - now) / 1000, -seconds),
                          xmax = (end[keep] - now) / 1000)
      shade$fill <- unname(BEHAVIOUR_COLOURS[ev$behavior[keep]])  # the behaviour, not a severity
      shade$fill[is.na(shade$fill)] <- "#8A8F98"
      p <- p + ggplot2::geom_rect(data = shade, inherit.aes = FALSE, alpha = 0.16,
                                  ggplot2::aes(xmin = xmin, xmax = xmax, fill = fill,
                                               ymin = -Inf, ymax = Inf)) +
        ggplot2::scale_fill_identity()
    }
  }
  if (nrow(gaps) > 0) {
    p <- p + ggplot2::geom_rect(data = gaps, inherit.aes = FALSE, fill = "#E3E8EF",
                                ggplot2::aes(xmin = xmin, xmax = xmax, ymin = -Inf, ymax = Inf))
  }
  state_breaks <- function(l) {                       # the State lane alone spans about 1 to 6
    if (all(is.finite(l)) && l[1] > 0 && l[2] < 7 && diff(l) > 5) 1:6
    else scales::extended_breaks(n = 3)(l)
  }
  state_labels <- function(b) {
    if (length(b) == 6 && all(b == 1:6)) rev(HYPNOGRAM_ORDER) else format(b, trim = TRUE)
  }
  p +
    ggplot2::geom_blank(data = data.frame(t_s = 0, value = c(0.6, 6.4),
                                          lane = factor("State", levels = levels(long$lane)))) +
    ggplot2::geom_step(data = long[long$lane == "State", ], linewidth = 0.7, na.rm = TRUE) +
    ggplot2::geom_line(data = long[long$lane != "State", ], linewidth = 0.5, na.rm = TRUE) +
    ggplot2::geom_vline(xintercept = 0, colour = "#121A26", linewidth = 0.8) +
    ggplot2::scale_colour_manual(values = CHANNEL_COLOURS_LIGHT) +
    ggplot2::scale_x_continuous(limits = c(-seconds, 1.5), breaks = seq(-60, 0, by = 10),
                                labels = function(x) ifelse(x == 0, "now", paste(x, "s")),
                                expand = c(0, 0)) +
    ggplot2::scale_y_continuous(breaks = state_breaks, labels = state_labels) +
    ggplot2::facet_grid(lane ~ ., scales = "free_y", switch = "y",
                        labeller = ggplot2::as_labeller(labels)) +
    ggplot2::labs(x = NULL, y = NULL) +
    theme_blink(11) +
    ggplot2::theme(strip.placement = "outside", strip.text.y.left = ggplot2::element_text(
                     angle = 0, hjust = 0, vjust = 0.5, face = "bold"),
                   panel.grid.major.y = ggplot2::element_blank(),
                   panel.spacing.y = grid::unit(6, "pt"),
                   panel.heights = grid::unit(c(2.2, 1, 1, 1), "null"))   # the hypnogram is taller
}

plot_risky_minutes <- function(d) {
  ggplot2::ggplot(d, ggplot2::aes(minute, session_id, fill = risky_seconds)) +
    ggplot2::geom_tile() +
    ggplot2::scale_fill_gradient(low = "#F4F6F9", high = "#A14223", name = "Risky seconds") +
    ggplot2::labs(x = "Minute of session", y = "Session") +
    theme_blink() + ggplot2::theme(legend.position = "right")
}

plot_event_confidence <- function(d) {
  ggplot2::ggplot(d, ggplot2::aes(behavior, peak_prob, colour = behavior)) +
    ggplot2::geom_boxplot() +
    ggplot2::scale_colour_manual(values = BEHAVIOUR_COLOURS) +
    ggplot2::coord_cartesian(ylim = c(0, 1)) +
    ggplot2::labs(x = NULL, y = "Peak event probability") + theme_blink()
}

plot_fatigue <- function(h2) {
  ggplot2::ggplot(h2$ratings, ggplot2::aes(score, eye_closure, group = participant_code)) +
    ggplot2::geom_line(alpha = .4, colour = "#2F6FC0") +
    ggplot2::geom_point(colour = "#2F6FC0") +
    ggplot2::labs(x = "Sleepiness (KSS)", y = "Share of time below the personal EAR cut-off") +
    theme_blink()
}
