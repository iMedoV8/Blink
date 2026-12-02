# r/shiny/app.R
# Blink Lab. Run from the project folder: Rscript -e 'shiny::runApp("r/shiny")'
# Data logic from docs/guide/analysis-lead.md (Phase 2 Step 3); the look from DESIGN.md (layout 2)
# and design/stills/lab-01-live.png. The app reads and shows saved rows; it computes no statistic.
library(shiny)
library(bslib)
root <- Sys.getenv("BLINK_ROOT", normalizePath("../..", mustWork = FALSE))  # Shiny runs in r/shiny
pkgload::load_all(file.path(root, "r/blinkstats"), quiet = TRUE)
db_path <- Sys.getenv("BLINK_DB", file.path(root, "data/sim.sqlite"))   # later: data/blink.sqlite
P_COLUMNS <- c("p_normal", "p_drowsy", "p_distracted", "p_phone", "p_eating", "p_drinking")
STRIP_ROWS <- 650                                             # 65 s at 10 rows per second

query <- function(sql, params = NULL) {                       # open, ask, close (read-only)
  con <- blink_connect(db_path)
  on.exit(DBI::dbDisconnect(con))
  DBI::dbGetQuery(con, sql, params = params)
}

# ---- Icons (Lucide, ISC licence; names from DESIGN.md) -------------------------------------
ICON_PATHS <- list(
  eye = '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
  `eye-off` = paste0('<path d="M10.73 5.08A10.74 10.74 0 0 1 21.94 11.65a1 1 0 0 1 0 .7 ',
                     '10.75 10.75 0 0 1-1.44 2.49"/><path d="M14.08 14.16a3 3 0 0 1-4.24-4.24"/>',
                     '<path d="M17.48 17.5A10.75 10.75 0 0 1 2.06 12.35a1 1 0 0 1 0-.7 10.75 ',
                     '10.75 0 0 1 4.45-5.14"/><path d="m2 2 20 20"/>'),
  `arrow-left-right` = paste0('<path d="M8 3 4 7l4 4"/><path d="M4 7h16"/>',
                              '<path d="m16 21 4-4-4-4"/><path d="M20 17H4"/>'),
  smartphone = '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
  utensils = paste0('<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/>',
                    '<path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>'),
  `cup-soda` = paste0('<path d="m6 8 1.75 12.28a2 2 0 0 0 2 1.72h4.54a2 2 0 0 0 2-1.72L18 8"/>',
                      '<path d="M5 8h14"/><path d="M7 15a6.47 6.47 0 0 1 5 0 6.47 6.47 0 0 0 5 0"/>',
                      '<path d="m12 8 1-6h2"/>'),
  `circle-dashed` = paste0('<path d="M10.1 2.18a10 10 0 0 1 3.8 0"/><path d="M13.9 21.82a10 10 0 0 1-3.8 0"/>',
                           '<path d="M17.61 3.72a10 10 0 0 1 2.69 2.7"/><path d="M2.18 13.9a10 10 0 0 1 0-3.8"/>',
                           '<path d="M20.28 17.61a10 10 0 0 1-2.7 2.69"/><path d="M21.82 10.1a10 10 0 0 1 0 3.8"/>',
                           '<path d="M3.72 6.39a10 10 0 0 1 2.7-2.69"/><path d="M6.39 20.28a10 10 0 0 1-2.69-2.7"/>'),
  activity = '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  `chart-column` = paste0('<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/>',
                          '<path d="M13 17V5"/><path d="M8 17v-3"/>'),
  target = '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  info = '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>')
STATE_ICONS <- c(Normal = "eye", Drowsy = "eye-off", Distracted = "arrow-left-right",
                 `Using Phone` = "smartphone", Eating = "utensils", Drinking = "cup-soda",
                 Unknown = "circle-dashed")

lucide <- function(name, size = 20, colour = "currentColor") {
  HTML(sprintf(paste0('<svg class="icon" width="%d" height="%d" viewBox="0 0 24 24" fill="none" ',
                      'stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" ',
                      'aria-hidden="true">%s</svg>'), size, size, colour, ICON_PATHS[[name]]))
}
state_icon <- function(state, size = 20, colour = NULL) {
  state <- if (is.na(state) || !state %in% names(STATE_ICONS)) "Unknown" else state
  lucide(STATE_ICONS[[state]], size, if (is.null(colour)) BEHAVIOUR_COLOURS[[state]] else colour)
}
# The wordmark: an eye drawn from the six EAR landmark points (DESIGN.md "Wordmark")
WORDMARK <- HTML(paste0(
  '<svg class="wordmark-eye" width="34" height="22" viewBox="0 0 34 22" fill="none" ',
  'stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">',
  '<path d="M2 11 10 3h14l8 8-8 8H10Z"/><path d="M12 11l5-4 5 4-5 4Z"/></svg>'))

# ---- Small formatters (display only) -------------------------------------------------------
dash <- "—"
fmt_num <- function(x, digits = 2) if (length(x) == 0 || is.na(x)) dash else formatC(x, digits, format = "f")
fmt_s <- function(ms) if (length(ms) == 0 || is.na(ms)) dash else sprintf("%.1f s", ms / 1000)
utc_time <- function(x) as.POSIXct(x, format = "%Y-%m-%dT%H:%M:%OSZ", tz = "UTC")
clock <- function(t) if (length(t) == 0 || is.na(t)) dash else format(t, "%H:%M:%S", tz = "")
local_clock <- function(utc) clock(utc_time(utc))            # saved in UTC, shown in local time
or_dash <- function(x) if (length(x) == 0 || is.na(x)) dash else x
SEVERITY <- c(OFF = 0, INFO = 1, WARNING = 2, CRITICAL = 3)
p_column <- function(state) P_COLUMNS[match(state, BLINK_STATES)]
is_calibrated <- function(setup, params_version) {          # fail closed (RULES.md section 3)
  nrow(setup) > 0 && identical(setup$quality[1], "accepted") && !is.na(params_version) &&
    !params_version %in% "simulated" && !grepl("^(params_)?v0", params_version)
}

field <- function(label, value, meta = NULL, meta_class = NULL) {
  div(class = "ctx-field", div(class = "ctx-label", label), div(class = "ctx-value", value),
      if (!is.null(meta)) div(class = paste("ctx-meta", meta_class), meta))
}
nav_link <- function(id, label, icon, active = FALSE) {
  actionLink(id, tagList(lucide(icon, 20), span(label)),
             class = paste("lab-nav-link", if (active) "active"))
}

# ---- Pages ---------------------------------------------------------------------------------
live_tab <- div(class = "lab-page",
  div(class = "context-bar",
    h1(class = "page-title", "Live"),
    uiOutput("ctx_session", class = "ctx-slot"),
    uiOutput("ctx_participant", class = "ctx-slot"),
    uiOutput("ctx_setup", class = "ctx-slot"),
    uiOutput("ctx_params", class = "ctx-slot"),
    div(class = "ctx-action",
        tags$label(`for` = "session", class = "ctx-label", "Change session"),
        selectInput("session", NULL, choices = c("Follow live (newest)" = ""), selectize = FALSE,
                    width = "220px"))),
  div(class = "lab-content",
    uiOutput("alert"),
    uiOutput("empty"),
    div(class = "live-grid",
      div(class = "state-col",
        div(class = "state-head", uiOutput("state_icon", inline = TRUE),
            textOutput("state", container = span)),
        uiOutput("state_numbers"),
        uiOutput("calibration_line"),
        h2(class = "section-heading", "All six states"),
        uiOutput("probs")),
      div(class = "events-col",
        h2(class = "section-heading", "Open events and warnings"),
        uiOutput("events_table"),
        p(class = "caption", paste("Open events first, then those that ended in this session.",
                                   "Every event is counted once, from the events table.")))),
    div(class = "strip-head",
        h2(class = "section-heading", "Last 65 seconds"),
        textOutput("strip_meta", container = span)),
    div(class = "strip", plotOutput("strip", height = "300px"))))

placeholder <- function(title, text) {
  div(class = "lab-page",
      div(class = "context-bar", h1(class = "page-title", title)),
      div(class = "lab-content", p(class = "coming-soon", text)))
}
analysis_tab <- placeholder("Analysis", "Coming in Phase 2 Step 4: every brief analysis and the Black Box.")
results_tab <- placeholder("Results", "Coming in Phase 6: accuracy, confidence, H1, H2 and the Challenge.")

theme <- bs_theme(version = 5, bg = "#F4F6F9", fg = "#121A26", primary = "#121A26",
                  base_font = font_collection("Inter", "Segoe UI", "system-ui", "sans-serif"),
                  code_font = font_collection("Roboto Mono", "Consolas", "monospace"),
                  "border-radius" = "0", "enable-rounded" = FALSE, "enable-shadows" = FALSE)

ui <- page(theme = theme, title = "Blink Lab", lang = "en",
  tags$head(tags$link(rel = "stylesheet", href = "blink.css"),
            tags$script(HTML(paste0(
              "$(document).on('click', '.lab-nav-link', function () {",
              "  $('.lab-nav-link').removeClass('active'); $(this).addClass('active'); });")))),
  div(class = "lab",
    tags$aside(class = "lab-nav",
      div(class = "wordmark", WORDMARK, span(class = "wm-blink", "Blink"), span(class = "wm-lab", "Lab")),
      tags$nav(nav_link("go_live", "Live", "activity", active = TRUE),
               nav_link("go_analysis", "Analysis", "chart-column"),
               nav_link("go_results", "Results", "target")),
      div(class = "lab-nav-foot", div(class = "mono", basename(db_path)), div("read only"))),
    tags$main(class = "lab-main",
      navset_hidden(id = "page",
        nav_panel_hidden("live", live_tab),
        nav_panel_hidden("analysis", analysis_tab),
        nav_panel_hidden("results", results_tab)))))

server <- function(input, output, session) {
  observeEvent(input$go_live, nav_select("page", "live"))
  observeEvent(input$go_analysis, nav_select("page", "analysis"))
  observeEvent(input$go_results, nav_select("page", "results"))

  latest <- reactivePoll(1000, session,                      # check every second
    checkFunc = function() query("SELECT MAX(observation_id) AS id FROM observations")$id,
    valueFunc = function() query("SELECT * FROM observations ORDER BY observation_id DESC LIMIT 600"))

  sessions <- reactive({
    latest()
    query("SELECT * FROM sessions ORDER BY started_utc DESC, session_id DESC")
  })
  known_ids <- reactiveVal(character())
  observe({                                                   # only when the list changes
    ids <- sessions()$session_id
    if (identical(ids, isolate(known_ids()))) return()
    known_ids(ids)
    keep <- isolate(input$session)
    updateSelectInput(session, "session", choices = c("Follow live (newest)" = "", ids),
                      selected = if (!is.null(keep) && keep %in% ids) keep else "")
  })
  shown_id <- reactive({
    if (!is.null(input$session) && nzchar(input$session)) input$session else latest()$session_id[1]
  })
  rows <- reactive({                                          # newest first, one session
    latest()
    id <- shown_id()
    if (length(id) == 0 || is.na(id)) return(latest()[0, ])
    query(sprintf("SELECT * FROM observations WHERE session_id = ? ORDER BY observation_id DESC LIMIT %d",
                  STRIP_ROWS), params = list(id))
  })
  this_session <- reactive(sessions()[sessions()$session_id %in% shown_id(), ][1, ])
  setup <- reactive({
    latest()
    query("SELECT * FROM calibrations WHERE session_id = ? ORDER BY calibration_id DESC LIMIT 1",
          params = list(shown_id() %||% ""))
  })
  events <- reactive({
    latest()
    query(paste("SELECT * FROM events WHERE session_id = ?",
                "ORDER BY (end_t_ms IS NULL) DESC, start_t_ms DESC LIMIT 8"),
          params = list(shown_id() %||% ""))
  })
  open_events <- reactive(events()[is.na(events()$end_t_ms), ])
  now_ms <- reactive(if (nrow(rows())) rows()$t_ms[1] else NA)
  calibrated <- reactive(is_calibrated(setup(), this_session()$params_version))
  row_clock <- function(t_ms) {
    start <- utc_time(this_session()$started_utc)
    if (length(start) == 0 || is.na(start)) return(NA)
    start + t_ms / 1000
  }

  output$empty <- renderUI({
    if (nrow(rows()) > 0) return(NULL)
    div(class = "empty-note",
        p(strong("No rows saved yet."), " Start Blink Live, or feed simulated rows with ",
          tags$code("Rscript r/shiny/dev/feed_sim.R"), "."))
  })

  # ---- Context bar ----
  output$ctx_session <- renderUI({
    s <- this_session()
    if (is.na(s$session_id)) return(field("Session", dash))
    running <- is.na(s$ended_utc)
    mins <- if (nrow(rows())) round(max(rows()$t_ms) / 60000) else 0
    field("Session",
          tagList(span(class = "mono", s$session_id),
                  span(class = paste("pill", if (running) "pill-live" else "pill-ended"),
                       if (running) "recording" else "ended")),
          sprintf("%s · started %s · %s %d min", s$session_type,
                  local_clock(s$started_utc),
                  if (running) "running" else "lasted", mins))
  })
  output$ctx_participant <- renderUI({
    field("Participant", span(class = "mono", or_dash(this_session()$participant_code)),
          "from the session")
  })
  output$ctx_setup <- renderUI({
    st <- setup()
    if (nrow(st) == 0) return(field("Personal set-up", "Not done", "population values"))
    if (identical(st$quality, "accepted")) {
      field("Personal set-up", "Accepted", sprintf("eye cut-off %s", fmt_num(st$ear_threshold)))
    } else {
      field("Personal set-up", "Insufficient", "too few clear frames · population values",
            "warn-text")
    }
  })
  output$ctx_params <- renderUI({
    v <- this_session()$params_version
    field("Params", span(class = "mono", if (is.na(v)) dash else v),
          if (calibrated()) "personal values"
          else paste0(if (identical(v, "simulated")) "simulated data · " else "", "UNCALIBRATED"),
          if (!calibrated()) "warn-text")
  })

  # ---- Warning line (48 px band) ----
  output$alert <- renderUI({
    ev <- open_events()
    level <- if (nrow(ev)) names(SEVERITY)[match(max(SEVERITY[ev$alert_level]), SEVERITY)] else "OFF"
    if (level == "OFF") {
      return(div(class = "band band-quiet", lucide("eye", 18),
                 span(class = "band-text", "No warning"),
                 span(class = "band-meta", paste("watching", or_dash(this_session()$participant_code)))))
    }
    e <- ev[ev$alert_level == level, ][1, ]
    why <- if (!is.na(e$reason) && nzchar(e$reason)) paste0(", ", e$reason) else ""
    div(class = paste0("band band-", tolower(level)), role = "status",
        if (level == "INFO") lucide("info", 18) else state_icon(e$behavior, 18, "#111111"),
        span(class = "band-text", sprintf("%s on: %s%s for %s", tools::toTitleCase(tolower(level)),
                                          e$behavior, why, fmt_s(now_ms() - e$start_t_ms))),
        span(class = "band-meta mono", paste("since", local_clock(e$start_utc))))
  })

  # ---- State block ----
  output$state <- renderText(rows()$primary_state[1])
  output$state_icon <- renderUI(state_icon(rows()$primary_state[1], 40))
  output$state_numbers <- renderUI({
    r <- rows()
    req(nrow(r) > 0)
    s <- r$primary_state[1]
    since <- r$t_ms[which(r$primary_state != s)[1] - 1]        # first row of the current run
    if (is.na(since)) since <- min(r$t_ms)
    ev <- open_events()[open_events()$behavior == s, ]
    third <- if (nrow(ev)) list(fmt_num(ev$ear_min[1]), "lowest EAR")
             else list(fmt_num(r$ear_avg[1]), "EAR now")
    p <- if (s %in% BLINK_STATES) r[[p_column(s)]][1] else NA
    num <- function(v, label) div(class = "key-number", div(class = "mono", v), div(class = "key-label", label))
    div(class = "key-numbers", num(fmt_num(p), "probability"),
        num(fmt_s(r$t_ms[1] - since), "so far"), num(third[[1]], third[[2]]))
  })
  output$calibration_line <- renderUI({
    v <- this_session()$params_version
    if (calibrated()) {
      div(class = "calibration", span(class = "badge badge-ok",
                                      paste("Personal set-up", this_session()$participant_code)),
          span(sprintf("params %s", v)))
    } else {
      div(class = "calibration", span(class = "badge badge-warn", "UNCALIBRATED"),
          span(sprintf("params %s · population values", if (is.na(v)) dash else v)))
    }
  })
  output$probs <- renderUI({
    r <- rows()
    req(nrow(r) > 0)
    p <- unlist(r[1, P_COLUMNS])
    ord <- if (all(is.na(p))) seq_along(p) else order(-p, na.last = TRUE)
    lead <- if (all(is.na(p))) NA else which.max(p)
    tagList(lapply(ord, function(i) {
      colour <- if (!is.na(lead) && i == lead) BEHAVIOUR_COLOURS[[BLINK_STATES[i]]] else "#647184"
      div(class = paste("prob-row", if (!is.na(lead) && i == lead) "lead"),
          span(class = "prob-name", BLINK_STATES[i]),
          div(class = "prob-track", div(class = "prob-fill",
              style = sprintf("width:%.1f%%;background:%s", 100 * ifelse(is.na(p[i]), 0, p[i]), colour))),
          span(class = "prob-value mono", fmt_num(p[i])))
    }),
    if (all(is.na(p))) p(class = "caption", "No probabilities saved for this row (simulated data)."))
  })

  # ---- Events table ----
  output$events_table <- renderUI({
    ev <- events()
    if (nrow(ev) == 0) return(p(class = "caption", "No events in this session yet."))
    open <- is.na(ev$end_t_ms)
    cells <- lapply(seq_len(nrow(ev)), function(i) {
      e <- ev[i, ]
      alert <- if (!open[i]) span(class = "muted", "ended")
               else if (e$alert_level == "OFF") span(class = "muted", dash)
               else span(class = paste0("alert-", tolower(e$alert_level)), e$alert_level)
      ack <- if (e$alert_level == "OFF") dash else if (e$alert_acknowledged == 1) "yes" else "not yet"
      tags$tr(class = if (open[i]) "open",
        tags$td(span(class = "key", style = sprintf("background:%s", BEHAVIOUR_COLOURS[[e$behavior]])),
                span(class = "behaviour", e$behavior)),
        tags$td(class = "mono", local_clock(e$start_utc)),
        tags$td(class = "mono num", if (open[i]) fmt_s(now_ms() - e$start_t_ms) else fmt_s(e$duration_ms)),
        tags$td(class = "mono num", fmt_num(e$peak_prob)),
        tags$td(alert), tags$td(ack))
    })
    tags$table(class = "lab-table",
      tags$thead(tags$tr(tags$th("Behaviour"), tags$th("Started"), tags$th(class = "num", "Length"),
                         tags$th(class = "num", "Peak p"), tags$th("Alert"), tags$th("Acknowledged"))),
      tags$tbody(cells))
  })

  # ---- Recording strip ----
  output$strip_meta <- renderText({
    req(nrow(rows()) > 0)
    paste("updates every second · last row", clock(row_clock(rows()$t_ms[1])))
  })
  output$strip <- renderPlot({
    r <- rows()
    req(nrow(r) > 1)
    plot_recording_strip(r, events())
  }, res = 96, bg = "#FFFFFF")
}  # end of server

shinyApp(ui, server)
