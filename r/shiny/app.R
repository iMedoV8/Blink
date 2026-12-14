# r/shiny/app.R
# Blink Lab. Run from the project folder: Rscript -e 'shiny::runApp("r/shiny")'
# Data logic from docs/guide/analysis-lead.md (Phase 2 Step 3); the look from DESIGN.md (layout 2)
# and design/stills/lab-01-live.png. The app reads and shows saved rows; it computes no statistic.
library(shiny)
library(bslib)
root <- Sys.getenv("BLINK_ROOT", normalizePath("../..", mustWork = FALSE))  # Shiny runs in r/shiny
pkgload::load_all(file.path(root, "r/blinkstats"), quiet = TRUE)
db_path <- Sys.getenv("BLINK_DB", file.path(root, "data/blink.sqlite"))
results_path <- Sys.getenv("BLINK_RESULTS", file.path(dirname(db_path), "results.rds"))
P_COLUMNS <- c("p_normal", "p_drowsy", "p_distracted", "p_phone", "p_eating", "p_drinking")
STRIP_ROWS <- 650                                             # 65 s at 10 rows per second

empty_db <- local({                                          # built once, only when no file exists
  con <- NULL
  function() {
    if (is.null(con) || !DBI::dbIsValid(con)) {
      con <<- blinkstats:::create_blink_db(":memory:", file.path(root, "python_app/storage/schema.sql"))
    }
    con
  }
})
empty_blink_query <- function(sql, params) DBI::dbGetQuery(empty_db(), sql, params = params)
has_quarto <- nzchar(Sys.which("quarto"))
font_dir <- file.path(root, "r/shiny/www/fonts")              # the bundled OFL fonts (DESIGN.md)
if (requireNamespace("systemfonts", quietly = TRUE) && dir.exists(font_dir)) {
  try(systemfonts::register_font("Inter", file.path(font_dir, "Inter-Variable.ttf")), silent = TRUE)
  options(blink.font = "Inter")
}
options(shiny.useragg = TRUE)

query <- function(sql, params = NULL) {                       # open, ask, close (read-only)
  if (!file.exists(db_path)) return(empty_blink_query(sql, params))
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
`%|NA|%` <- function(x, y) ifelse(is.na(x), y, x)
pretty_names <- function(d) {                                 # human column names for tables
  map <- c(state = "Behaviour", behavior = "Behaviour", behaviour = "Behaviour", n = "Trials",
           n_trials = "Trials", n_people = "People", accuracy = "Accuracy", precision = "Precision",
           recall = "Recall", f1 = "F1", lower = "Lower 95%", upper = "Upper 95%",
           lower_95 = "Lower 95%", upper_95 = "Upper 95%", lighting = "Lighting",
           support = "Trials", estimate = "Estimate")
  hit <- tolower(names(d)) %in% names(map)
  names(d)[hit] <- map[tolower(names(d))[hit]]
  names(d) <- gsub("_", " ", sub("^(.)", "\\U\\1", names(d), perl = TRUE))
  d
}
SEVERITY <- c(OFF = 0, INFO = 1, WARNING = 2, CRITICAL = 3)
p_column <- function(state) P_COLUMNS[match(state, BLINK_STATES)]
is_simulated_model <- function(version) {
  version %in% "simulated" | grepl("^(params_)?v0($|[-_])|-simulated$", version)
}
is_uncalibrated_model <- function(version) {
  is_simulated_model(version) | grepl("-uncalibrated$", version)
}
setup_accepted <- function(setup) {
  nrow(setup) > 0 && identical(setup$quality[1], "accepted")
}
is_calibrated <- function(setup, params_version) {          # fail closed (RULES.md section 3)
  setup_accepted(setup) && !is.na(params_version) && !is_uncalibrated_model(params_version)
}

field <- function(label, value, meta = NULL, meta_class = NULL) {
  div(class = "ctx-field", div(class = "ctx-label", label), div(class = "ctx-value", value),
      if (!is.null(meta)) div(class = paste("ctx-meta", meta_class), meta))
}
key_mark <- function(behaviour) {                            # colour key; Eating gets its outline
  span(class = paste("key", if (identical(behaviour, "Eating")) "key-eating"),
       style = sprintf("background:%s", BEHAVIOUR_COLOURS[[behaviour]] %||% "#8A8F98"))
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
        tags$label(`for` = "live_session", class = "ctx-label", "Change session"),
        selectInput("live_session", NULL, choices = c("Follow live (newest)" = ""), selectize = FALSE,
                    width = "240px"))),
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
    div(class = "strip", plotOutput("strip", height = "360px"))))

placeholder <- function(title, text) {
  div(class = "lab-page",
      div(class = "context-bar", h1(class = "page-title", title)),
      div(class = "lab-content", p(class = "coming-soon", text)))
}
analysis_tab <- div(class = "lab-page",
  div(class = "context-bar",
    h1(class = "page-title", "Analysis"),
    uiOutput("ctx_data", class = "ctx-slot"),
    uiOutput("ctx_lighting", class = "ctx-slot"),
    div(class = "ctx-slot", div(class = "ctx-field",
      tags$label(`for` = "scope", class = "ctx-label", "Scope"),
      selectInput("scope", NULL, choices = c("Study sessions" = "study", "All sessions" = "all"),
                  selectize = FALSE, width = "170px"))),
    div(class = "ctx-slot", div(class = "ctx-field",
      tags$label(`for` = "session", class = "ctx-label", "Session"),
      selectInput("session", NULL, choices = NULL, selectize = FALSE, width = "275px"))),
    div(class = "ctx-action", uiOutput("example_label", inline = TRUE),
        uiOutput("report_action", inline = TRUE),
        downloadButton("export_csv", "Event log (CSV)", class = "btn-lab",
                       title = "The brief's 7-column event table, every session"),
        actionButton("reload", "Reload data", class = "btn-lab"))),
  div(class = "lab-content",
    div(class = "analysis-grid",
      div(h2(class = "section-heading", "How often each behaviour happens"),
          uiOutput("rates"),
          p(class = "caption", textOutput("rates_caption", inline = TRUE))),
      div(h2(class = "section-heading", "Episodes in this session"),
          tableOutput("episodes"),
          p(class = "caption", textOutput("episodes_caption", inline = TRUE)))),
    h2(class = "section-heading", "Dim versus bright light, within each person"),
    uiOutput("compare"),
    p(class = "caption", paste("Rate ratio dim ÷ bright from each person's own lighting blocks (D-028):",
                               "Poisson regression with a person effect and offset(log(valid hours));",
                               "quasi-Poisson if the counts vary more. Study sessions only. The line at 1",
                               "means no difference. Axis 0–3; wider intervals run to the edge.")),
    h2(class = "section-heading", "Share of visible time"),
    tableOutput("time_share"),
    h2(class = "section-heading", "Risky time by minute"),
    plotOutput("risk_minutes", height = "300px"),
    h2(class = "section-heading", "Event confidence by behaviour"),
    plotOutput("confidence_by_behaviour", height = "270px")))

blackbox_tab <- div(class = "lab-page",
  div(class = "context-bar",
    h1(class = "page-title", "Black Box"),
    div(class = "ctx-slot", div(class = "ctx-field",
      tags$label(`for` = "bb_session", class = "ctx-label", "Session"),
      selectInput("bb_session", NULL, choices = NULL, selectize = FALSE, width = "275px"),
      uiOutput("bb_ctx_session", inline = TRUE))),
    uiOutput("bb_ctx_event", class = "ctx-slot"),
    uiOutput("bb_ctx_alert", class = "ctx-slot"),
    div(class = "ctx-action", uiOutput("example_label_bb", inline = TRUE))),
  div(class = "lab-content",
    div(class = "bb-grid",
      div(class = "bb-list",
          h2(class = "section-heading", "Pick an event"),
          p(class = "caption bb-list-meta", textOutput("bb_list_meta", inline = TRUE)),
          radioButtons("event", NULL, choiceNames = list(), choiceValues = list(), selected = character(0))),
      div(class = "bb-chart",
          h2(class = "section-heading", "20 seconds around the event"),
          uiOutput("bb_empty"),
          div(class = "strip", plotOutput("blackbox", height = "520px")),
          uiOutput("bb_reason")))))
calibration_tab <- div(class = "lab-page",
  div(class = "context-bar",
    h1(class = "page-title", "Calibration"),
    div(class = "ctx-slot", div(class = "ctx-field",
      tags$label(`for` = "cal_session", class = "ctx-label", "Session"),
      selectInput("cal_session", NULL, choices = NULL, selectize = FALSE, width = "275px"),
      uiOutput("cal_ctx_session", inline = TRUE))),
    uiOutput("cal_ctx_quality", class = "ctx-slot"),
    uiOutput("cal_ctx_ear", class = "ctx-slot"),
    div(class = "ctx-action", uiOutput("example_label_cal", inline = TRUE),
        actionButton("reload_cal", "Reload data", class = "btn-lab"))),
  div(class = "lab-content",
    uiOutput("cal_empty"),
    div(class = "cal-grid",
      div(h2(class = "section-heading", "Your eyes vs. everyone else"),
          div(class = "strip", plotOutput("cal_ear", height = "340px")),
          p(class = "caption", paste("Histogram of the 23-second set-up with the two weighted Gaussian",
                                     "curves (mclust). The solid line is where they cross (your personal",
                                     "cut-off); the dashed line is the population fallback."))),
      div(h2(class = "section-heading", "Your normal head target"),
          div(class = "strip", plotOutput("cal_head", height = "340px")),
          p(class = "caption", paste("10-second look-forward angles with your personal 95% confidence",
                                     "oval and safe box (teal) compared with the population safe box (dashed).")))),
    h2(class = "section-heading", "What if we used everyone's rule on this session?"),
    uiOutput("cal_counterfactual")))
results_tab <- div(class = "lab-page",                     # guide Phase 6 Step 2, in the DESIGN.md layout
  div(class = "context-bar", h1(class = "page-title", "Results"),
      uiOutput("results_ctx", class = "ctx-slots"),
      div(class = "ctx-action", uiOutput("results_label", inline = TRUE))),
  div(class = "lab-content",
    uiOutput("results_body"),
    h2(class = "section-heading", "Professor Challenge"),
    textOutput("challenge_text", container = p),
    plotOutput("challenge_curve", height = "260px")))

theme <- bs_theme(version = 5, bg = "#F4F6F9", fg = "#121A26", primary = "#121A26",
                  base_font = font_collection("Inter", "Segoe UI", "system-ui", "sans-serif"),
                  code_font = font_collection("Roboto Mono", "Consolas", "monospace"),
                  "border-radius" = "0", "enable-rounded" = FALSE, "enable-shadows" = FALSE)

ui <- page(theme = theme, title = "Blink Lab", lang = "en",
  useBusyIndicators(spinners = FALSE, pulse = TRUE),
  tags$head(tags$link(rel = "stylesheet", href = paste0("blink.css?v=", as.integer(file.mtime(file.path(root, "r/shiny/www/blink.css"))))),
            tags$script(HTML(paste0(
              "$(document).on('click', '.lab-nav-link', function () {",
              "  $('.lab-nav-link').removeClass('active'); $(this).addClass('active'); });")))),
  div(class = "lab",
    tags$aside(class = "lab-nav",
      div(class = "wordmark", WORDMARK, span(class = "wm-blink", "Blink"), span(class = "wm-lab", "Lab")),
      tags$nav(nav_link("go_live", "Live", "activity", active = TRUE),
               nav_link("go_analysis", "Analysis", "chart-column"),
               actionLink("go_blackbox", "Black Box", class = "lab-nav-link lab-nav-sub"),
               actionLink("go_calibration", "Calibration", class = "lab-nav-link lab-nav-sub"),
               nav_link("go_results", "Results", "target")),
      div(class = "lab-nav-foot", div(class = "mono", basename(db_path)), div("read only"))),
    tags$main(class = "lab-main",
      navset_hidden(id = "page",
        nav_panel_hidden("live", live_tab),
        nav_panel_hidden("analysis", analysis_tab),
        nav_panel_hidden("blackbox", blackbox_tab),
        nav_panel_hidden("calibration", calibration_tab),
        nav_panel_hidden("results", results_tab)))))

server <- function(input, output, session) {
  observeEvent(input$go_live, nav_select("page", "live"))
  observeEvent(input$go_analysis, nav_select("page", "analysis"))
  observeEvent(input$go_results, nav_select("page", "results"))
  observeEvent(input$go_blackbox, nav_select("page", "blackbox"))
  observeEvent(input$go_calibration, nav_select("page", "calibration"))

  # One cheap check a second. The Live tab redraws only when the database really changed.
  db_sig <- reactivePoll(1000, session,
    checkFunc = function() {
      if (!file.exists(db_path)) return("no database")
      wal <- paste0(db_path, "-wal")
      finfo <- file.info(c(db_path, wal))
      stamp <- paste(ifelse(is.na(finfo$size), -1, finfo$size),
                     ifelse(is.na(finfo$mtime), -1, as.numeric(finfo$mtime)), collapse = ":")
      paste(c(stamp, unlist(query(paste(
        "SELECT (SELECT MAX(observation_id) FROM observations) AS o,",
        "(SELECT COUNT(*) || ':' || IFNULL(MAX(event_id), 0) || ':' ||",
        " IFNULL(SUM(end_t_ms IS NULL), 0) || ':' || IFNULL(SUM(end_t_ms), 0) || ':' ||",
        " IFNULL(SUM(alert_acknowledged), 0) || ':' || IFNULL(SUM(sound_played), 0) || ':' ||",
        " IFNULL(ROUND(SUM(peak_prob), 4), 0) FROM events) AS e,",
        "(SELECT group_concat(alert_level) FROM events WHERE end_t_ms IS NULL) AS a,",
        "(SELECT group_concat(session_id || IFNULL(ended_utc, '-') || IFNULL(params_version, '-'))",
        " FROM sessions) AS s,",
        "(SELECT COUNT(*) || ':' || IFNULL(group_concat(quality), '-') FROM calibrations) AS c")))),
        collapse = "|")
    },
    valueFunc = function() Sys.time())
  latest <- reactive({
    db_sig()
    query("SELECT * FROM observations ORDER BY observation_id DESC LIMIT 1")
  })
  sessions <- reactive({
    db_sig()
    query("SELECT * FROM sessions ORDER BY started_utc DESC, session_id DESC")
  })
  known_ids <- reactiveVal(character())
  observe({                                                   # only when the list changes
    ids <- sessions()$session_id
    if (identical(ids, isolate(known_ids()))) return()
    known_ids(ids)
    keep <- isolate(input$live_session)
    labels <- sprintf("%s · %s", ids, sessions()$session_type)
    updateSelectInput(session, "live_session",
                      choices = c("Follow live (newest)" = "", setNames(ids, labels)),
                      selected = if (!is.null(keep) && keep %in% ids) keep else "")
  })
  shown_id <- reactive({
    if (!is.null(input$live_session) && nzchar(input$live_session)) input$live_session else latest()$session_id[1]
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
    db_sig()
    query("SELECT * FROM calibrations WHERE session_id = ? ORDER BY calibration_id DESC LIMIT 1",
          params = list(shown_id() %||% ""))
  })
  events <- reactive({
    db_sig()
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
        p(strong("No rows saved yet."), " Start Blink Live and press S, or build example data with ",
          tags$code("make demo"), " and open Blink Lab with ",
          tags$code("BLINK_DB=data/demo/study.sqlite"), "."))
  })

  # ---- Context bar ----
  output$ctx_session <- renderUI({
    s <- this_session()
    if (is.na(s$session_id)) return(field("Session", dash))
    running <- is.na(s$ended_utc)
    last_ms <- if (nrow(rows())) max(rows()$t_ms) else 0
    mins <- round(last_ms / 60000)
    last_row <- utc_time(s$started_utc) + last_ms / 1000
    quiet_s <- as.numeric(difftime(Sys.time(), last_row, units = "secs"))
    stale <- running && isTRUE(quiet_s > 60)                  # never ended, but no rows for a minute
    pill <- if (stale) "not ended" else if (running) "recording" else "ended"
    field("Session",
          tagList(span(class = "mono", s$session_id),
                  span(class = paste("pill", if (running && !stale) "pill-live" else "pill-ended"), pill)),
          if (stale) {
            sprintf("%s · started %s · no rows since %s", s$session_type, local_clock(s$started_utc),
                    clock(last_row))
          } else {
            sprintf("%s · started %s · %s %d min", s$session_type, local_clock(s$started_utc),
                    if (running) "running" else "lasted", mins)
          })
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
    meta <- if (calibrated()) {
      "personal values"
    } else if (is_simulated_model(v)) {
      "simulated data · UNCALIBRATED"
    } else if (!is.na(v) && grepl("-uncalibrated$", v)) {
      "reliability check not passed · UNCALIBRATED"
    } else {
      "UNCALIBRATED"
    }
    field("Params", span(class = "mono", if (is.na(v)) dash else v), meta,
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
  output$state <- renderText({
    s <- rows()$primary_state[1]
    if (length(s) == 0 || is.na(s)) "No rows yet" else s
  })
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
      detail <- if (setup_accepted(setup())) {
        sprintf("personal set-up accepted · params %s", if (is.na(v)) dash else v)
      } else {
        sprintf("params %s · population values", if (is.na(v)) dash else v)
      }
      div(class = "calibration", span(class = "badge badge-warn", "UNCALIBRATED"), span(detail))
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
        tags$td(key_mark(e$behavior),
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
  }, res = 110, bg = "#FFFFFF")
  # ---- Analysis and Black Box (guide Phase 2 Step 4) ----
  data <- eventReactive(list(input$reload, input$reload_cal), {
    if (file.exists(db_path)) return(load_blink(db_path))
    tables <- c("participants", "sessions", "observations", "events", "trials", "kss",
                "calibrations", "challenge")
    setNames(lapply(tables, function(table) query(paste("SELECT * FROM", table))), tables)
  }, ignoreNULL = FALSE)  # once, and on Reload
  scope_types <- reactive({                                   # study sessions, or every type
    types <- unique(stats::na.omit(data()$sessions$session_type))
    if (identical(input$scope, "all") || !"study" %in% types) types else "study"
  })
  observe({                                                   # no study yet: start on "All sessions"
    if (!"study" %in% data()$sessions$session_type) {
      updateSelectInput(session, "scope", selected = "all")
    }
  })
  session_choices <- function(ss, n_events) {
    ss <- ss[order(ss$started_utc, ss$session_id, decreasing = TRUE), ]
    setNames(ss$session_id, sprintf("%s · %s · %d events", ss$session_id, ss$session_type,
                                    as.integer(n_events[ss$session_id] %|NA|% 0L)))
  }
  observe({                                                   # newest first; Reload keeps the choice
    d <- data()
    n <- table(d$events$session_id)
    choices <- session_choices(d$sessions, n)
    keep <- isolate(input$session)
    updateSelectInput(session, "session", choices = choices,
                      selected = if (!is.null(keep) && keep %in% choices) keep else unname(choices[1]))
    with_events <- choices[choices %in% names(n)]
    keep_bb <- isolate(input$bb_session)
    updateSelectInput(session, "bb_session", choices = choices,
                      selected = if (!is.null(keep_bb) && keep_bb %in% choices) keep_bb
                                 else unname(c(with_events, choices)[1]))
    setup_ids <- unique(c(
      d$calibrations$session_id,
      d$observations$session_id[!is.na(d$observations$setup_step) & nzchar(d$observations$setup_step)]
    ))
    with_setup <- choices[choices %in% setup_ids]
    keep_cal <- isolate(input$cal_session)
    updateSelectInput(session, "cal_session", choices = choices,
                      selected = if (!is.null(keep_cal) && keep_cal %in% choices) keep_cal
                                 else unname(c(with_setup, choices)[1]))
  })
  default_bb_session <- reactive({
    s <- data()$sessions
    if (nrow(s) == 0) return(character(0))
    ev_counts <- table(data()$events$session_id)[s$session_id]
    with_events <- s$session_id[!is.na(ev_counts) & ev_counts > 0]
    unname(c(with_events, s$session_id)[1])
  })
  bb_session_id <- reactive({
    if (!is.null(input$bb_session) && nzchar(input$bb_session)) input$bb_session else default_bb_session()
  })
  session_events <- reactive({                                # the Black Box session's events, newest first
    ev <- data()$events
    ev <- ev[ev$session_id %in% bb_session_id(), ]
    ev[order(-ev$start_t_ms), ]
  })
  observe({
    ev <- session_events()
    labels <- lapply(seq_len(nrow(ev)), function(i) tagList(
      span(class = "mono bb-time", local_clock(ev$start_utc[i])),
      key_mark(ev$behavior[i]),
      span(class = "bb-behaviour", ev$behavior[i]),
      span(class = "mono bb-length", if (is.na(ev$duration_ms[i])) "open" else fmt_s(ev$duration_ms[i]))))
    updateRadioButtons(session, "event", choiceNames = labels, choiceValues = ev$event_id,
                       selected = if (nrow(ev)) ev$event_id[1] else character(0))
  })
  simulated <- reactive(any(data()$sessions$session_type %in% "synthetic") ||
                          any(data()$sessions$params_version %in% "simulated"))
  example_label <- function() {
    if (simulated()) {
      span(class = "example-label", "Includes simulated data")
    } else if (any(is_simulated_model(data()$sessions$params_version))) {
      span(class = "example-label", "Includes sessions scored with a simulated model")
    }
  }
  output$example_label <- renderUI(example_label())
  output$example_label_bb <- renderUI(example_label())
  output$example_label_cal <- renderUI(example_label())
  scope_line <- reactive({
    ss <- data()$sessions
    ss <- ss[ss$session_type %in% scope_types(), , drop = FALSE]
    sprintf("%d sessions · %d people · %.1f valid hours", nrow(ss),
            length(unique(stats::na.omit(ss$participant_code))), sum(ss$valid_seconds, na.rm = TRUE) / 3600)
  })
  output$ctx_data <- renderUI(field("Data", if (simulated()) "Simulated sessions" else "All sessions",
                                    scope_line()))
  output$ctx_lighting <- renderUI({
    l <- table(data()$sessions$lighting)
    field("Lighting", if (length(l) > 1) "Both" else or_dash(names(l)[1]),
          paste(sprintf("%s %d", names(l), as.vector(l)), collapse = " · "))
  })

  brief_time <- reactive({
    d <- data()
    brief_time_summary(d$observations, d$events[!is.na(d$events$end_t_ms), ], d$sessions,
                       session_type = scope_types())
  })
  output$time_share <- renderTable({
    d <- brief_time()$shares
    validate(need(NROW(d) > 0, "No visible observations saved yet."))
    data.frame(Behaviour = d$behavior, Percent = 100 * d$share,
               Lower = 100 * d$left, Upper = 100 * d$right,
               Sessions = d$n_sessions, People = d$n_people)
  }, digits = 1)
  output$risk_minutes <- renderPlot({
    d <- brief_time()$risky_minutes
    validate(need(NROW(d) > 0, "No visible observations saved yet."))
    plot_risky_minutes(d) + theme_blink(12)
  }, res = 110)
  output$confidence_by_behaviour <- renderPlot({
    d <- brief_time()$confidence
    validate(need(NROW(d) > 0, "No finished events with probabilities yet."))
    plot_event_confidence(d)
  }, res = 110)
  built_pdfs <- character()
  session$onSessionEnded(function() unlink(built_pdfs))
  report_task <- ExtendedTask$new(function(session_id) {
    render_session_report_async(root, db_path, session_id)
  })
  observeEvent(input$prepare_report, {
    req(has_quarto, input$session %in% data()$sessions$session_id)
    report_task$invoke(input$session)
  })
  output$report_action <- renderUI({
    req(input$session %in% data()$sessions$session_id)
    if (!has_quarto) {
      return(tags$button(class = "btn btn-lab", disabled = NA, type = "button",
                         title = "Needs Quarto on this computer (quarto.org), then restart Blink Lab",
                         "Download session PDF"))
    }
    st <- report_task$status()
    if (identical(st, "running")) {
      return(tags$button(class = "btn btn-lab", disabled = NA, type = "button",
                         "Building session PDF…"))
    }
    if (identical(st, "success")) {
      res <- report_task$result()
      if (identical(res$session_id, input$session) && file.exists(res$path)) {
        built_pdfs <<- unique(c(built_pdfs, res$path))
        return(downloadButton("session_report", "Save session PDF", class = "btn-lab"))
      }
    }
    actionButton("prepare_report", "Download session PDF", class = "btn-lab")
  })
  output$export_csv <- downloadHandler(
    filename = function() "blink-event-log.csv",
    content = function(file) utils::write.csv(query("SELECT * FROM brief_export"), file,
                                              row.names = FALSE, na = ""),
    contentType = "text/csv"
  )
  output$session_report <- downloadHandler(
    filename = function() paste0("blink-", input$session, ".pdf"),
    content = function(file) {
      req(identical(report_task$status(), "success"))
      res <- report_task$result()
      req(identical(res$session_id, input$session), file.exists(res$path))
      file.copy(res$path, file, overwrite = TRUE)
    },
    contentType = "application/pdf"
  )

  output$episodes <- renderTable({
    req(input$session)
    d <- data()
    ev <- d$events[d$events$session_id == input$session, ]
    ev <- ev[!is.na(ev$duration_ms), ]                         # open events have no length yet
    ss <- d$sessions[d$sessions$session_id == input$session, ]
    obs <- d$observations[d$observations$session_id == input$session, ]
    s <- if (nrow(ev)) episode_summary(ev, ss, obs, session_type = ss$session_type) else NULL
    validate(need(NROW(s) > 0, "No ended episodes in this session."))
    data.frame(Session = s$session_id, Behaviour = s$behavior, Episodes = s$n,
               "Median (s)" = s$median_s, "Q1 (s)" = s$q1_s, "Q3 (s)" = s$q3_s, check.names = FALSE)
  }, digits = 1, align = "llrrrr")

  output$episodes_caption <- renderText({
    req(input$session)
    ev <- data()$events[data()$events$session_id == input$session, ]
    open <- sum(is.na(ev$duration_ms))
    paste0("Count and length of each behaviour's ended episodes in the chosen session, from the ",
           "events table: median and quartiles.",
           if (open > 0) sprintf(" %d still open, left out until it ends.", open) else "")
  })

  interval_row <- function(label, n, est, lo, hi, axis_max, value_text, ref = NULL) {
    pos <- function(x) sprintf("%.2f%%", 100 * min(max(x / axis_max, 0), 1))
    colour <- BEHAVIOUR_COLOURS[[label]]
    div(class = "interval-row",
        span(class = "ir-name", key_mark(label), label),
        span(class = "ir-n mono", n),
        div(class = "ir-axis",
            if (!is.null(ref)) div(class = "ir-ref", style = sprintf("left:%s", pos(ref))),
            div(class = "ir-whisker", style = sprintf("left:%s;width:calc(%s - %s);background:%s",
                                                     pos(lo), pos(hi), pos(lo), colour)),
            div(class = "ir-point", style = sprintf("left:%s;background:%s", pos(est), colour))),
        span(class = "ir-value mono", value_text))
  }
  output$rates <- renderUI({
    ev <- data()$events
    r <- rates_by_behaviour(ev, data()$sessions, data()$observations, session_type = scope_types())
    validate(need(NROW(r) > 0L, "No sessions of this scope with recorded valid time."))
    r <- r[order(match(r$behavior, BLINK_STATES)), ]
    axis_max <- max(1, ceiling(max(r$upper)))
    tagList(
      div(class = "interval-row interval-head", span("Behaviour"), span(class = "ir-n", "Episodes"),
          span(sprintf("Per valid hour, 95%% interval (axis 0–%d)", axis_max)), span()),
      lapply(seq_len(nrow(r)), function(i) interval_row(
        r$behavior[i], r$n[i], r$rate[i], r$lower[i], r$upper[i], axis_max,
        sprintf("%.1f  [%.1f, %.1f]", r$rate[i], r$lower[i], r$upper[i]))))
  })
  output$rates_caption <- renderText(paste0(
    "Episodes counted once from the events table. Rate: episodes per valid hour with the exact ",
    "Poisson interval (poisson.test). ", scope_line(), "."))

  output$compare <- renderUI({
    d <- data()
    validate(need(any(d$sessions$session_type %in% "study"),
                  "Needs study sessions: each one has a dim and a bright block."))
    r <- suppressWarnings(compare_lighting(d$events, d$sessions, d$trials, d$observations))
    r <- r[is.finite(r$rate_ratio), , drop = FALSE]
    validate(need(nrow(r) > 0, "No behaviour has enough events in both lights to compare."))
    axis_max <- 3                                             # as the still: marks past 3 run to the edge
    tagList(
      div(class = "interval-row interval-head", span("Behaviour"), span(class = "ir-n", "People"),
          span(sprintf("Rate ratio dim ÷ bright, 95%% interval (axis 0–%d)", axis_max)),
          span()),
      lapply(seq_len(nrow(r)), function(i) interval_row(
        r$behaviour[i], r$n_people[i], r$rate_ratio[i], r$lower[i], r$upper[i], axis_max,
        sprintf("%s  [%s, %s]", fmt_num(r$rate_ratio[i], 1), fmt_num(r$lower[i], 1),
                if (is.finite(r$upper[i])) fmt_num(r$upper[i], 1) else "∞"), ref = 1)))
  })

  chosen_event <- reactive({                                  # never an all-NA row or another session's event
    req(input$event)
    ev <- session_events()
    e <- ev[ev$event_id %in% input$event, ]
    req(nrow(e) > 0)
    e[1, ]
  })
  output$bb_list_meta <- renderText({
    req(input$bb_session)
    sprintf("%d events · newest first", nrow(session_events()))
  })
  output$bb_empty <- renderUI({
    if (is.null(input$bb_session) || nrow(session_events()) > 0) return(NULL)
    div(class = "empty-note", p(strong("No events in this session."),
                                " Pick a session that lists events, or record one with Blink Live."))
  })
  output$blackbox <- renderPlot({
    e <- chosen_event()
    black_box_plot(data()$observations, e)
  }, res = 110, bg = "#FFFFFF")
  output$bb_ctx_session <- renderUI({
    s <- data()$sessions[data()$sessions$session_id %in% input$bb_session, ][1, ]
    div(class = "ctx-meta", sprintf("%s · %s · params %s", or_dash(s$session_type),
                                    or_dash(s$participant_code), or_dash(s$params_version)))
  })
  output$bb_ctx_event <- renderUI({
    e <- chosen_event()
    field("Event", sprintf("%s · %s", e$behavior, local_clock(e$start_utc)),
          if (is.na(e$end_t_ms)) "still open" else paste("lasted", fmt_s(e$duration_ms)))
  })
  output$bb_ctx_alert <- renderUI({
    e <- chosen_event()
    if (e$alert_level == "OFF") return(field("Alert", "None", "no warning for this event"))
    field("Alert", e$alert_level,
          paste(if (e$alert_acknowledged == 1) "acknowledged" else "not acknowledged",
                if (e$sound_played == 1) "sound played" else "no sound", sep = " · "),
          "warn-text")
  })
  output$bb_reason <- renderUI({
    e <- chosen_event()
    item <- function(label, value, mono = FALSE) {
      div(class = "bb-fact", div(class = "ctx-label", label),
          div(class = paste("bb-fact-value", if (mono) "mono"), value))
    }
    w <- event_window(data()$observations, e)
    tagList(
      div(class = "bb-facts",
          item("Reason", if (is.na(e$reason) || !nzchar(e$reason)) dash else e$reason),
          item("Peak probability", fmt_num(e$peak_prob), TRUE),
          item("Lowest EAR", fmt_num(e$ear_min), TRUE),
          item("Head pose", or_dash(e$head_pose)),
          item("Length", if (is.na(e$end_t_ms)) "open" else fmt_s(e$duration_ms), TRUE),
          item("Sound", if (e$sound_played == 1) "played" else "off")),
      if (all(is.na(w$p_normal))) {
        p(class = "caption", "No probabilities saved around this event (simulated data).")
      })
  })
  # ---- Personal Calibration Lab (specs/030-calibration-lab-and-hud) ----
  default_cal_session <- reactive({
    d <- data()
    s <- d$sessions
    if (nrow(s) == 0) return(character(0))
    s <- s[order(s$started_utc, s$session_id, decreasing = TRUE), ]
    setup_ids <- unique(c(
      d$calibrations$session_id,
      d$observations$session_id[!is.na(d$observations$setup_step) & nzchar(d$observations$setup_step)]
    ))
    with_setup <- s$session_id[s$session_id %in% setup_ids]
    unname(c(with_setup, s$session_id)[1])
  })
  cal_session_id <- reactive({
    if (!is.null(input$cal_session) && nzchar(input$cal_session)) input$cal_session else default_cal_session()
  })
  cal_session_row <- reactive({
    sid <- cal_session_id()
    if (length(sid) == 0 || is.na(sid)) return(data()$sessions[0, ])
    data()$sessions[data()$sessions$session_id %in% sid, ][1, ]
  })
  cal_params <- reactive({
    s <- cal_session_row()
    ver <- if (nrow(s) > 0) s$params_version[1] else NULL
    load_blink_params(root, ver)
  })
  cal_data <- reactive({
    sid <- cal_session_id()
    if (length(sid) == 0 || is.na(sid)) return(NULL)
    d <- data()
    obs <- d$observations[d$observations$session_id %in% sid, , drop = FALSE]
    cal_row <- d$calibrations[d$calibrations$session_id %in% sid, , drop = FALSE]
    calibration_summary(obs, cal_row, cal_params())
  })
  output$cal_ctx_session <- renderUI({
    s <- cal_session_row()
    if (nrow(s) == 0) return(NULL)
    div(class = "ctx-meta", sprintf("%s · %s · params %s", or_dash(s$session_type),
                                    or_dash(s$participant_code), or_dash(s$params_version)))
  })
  output$cal_ctx_quality <- renderUI({
    cal <- cal_data()
    if (is.null(cal)) return(field("Set-up", "None", "no session selected"))
    pill <- switch(cal$quality,
      accepted = span(class = "pill pill-live", "Accepted"),
      insufficient = span(class = "pill pill-warn", "Insufficient"),
      span(class = "pill pill-ended", "Not run"))
    meta <- if (cal$n_setup_frames > 0) {
      sprintf("%d set-up frames · %d forward", cal$n_setup_frames, cal$n_forward)
    } else {
      "press C in Blink Live (23 s)"
    }
    field("Set-up quality", pill, meta)
  })
  output$cal_ctx_ear <- renderUI({
    cal <- cal_data()
    if (is.null(cal)) return(field("EAR cut-off", dash, "population vs personal"))
    pop_cut <- cal$population$ear_threshold
    if (!is.finite(cal$ear_threshold)) {
      return(field("EAR cut-off", span(class = "mono", sprintf("%s vs %.3f pop", dash, pop_cut)),
                   "using population fallback"))
    }
    shift <- sprintf("%+.3f EAR vs population", cal$ear_shift)
    field("EAR cut-off", span(class = "mono", sprintf("%.3f vs %.3f pop", cal$ear_threshold, pop_cut)),
          shift)
  })
  output$cal_empty <- renderUI({
    cal <- cal_data()
    if (is.null(cal)) {
      return(div(class = "empty-note",
        p(strong("No calibrated sessions yet."),
          " Start Blink Live, press ", tags$code("S"), " then ", tags$code("C"),
          " for the 23-second personal set-up, or run ", tags$code("make demo"), ".")))
    }
    if (cal$n_setup_frames == 0L) {
      return(div(class = "empty-note",
        p(strong("No set-up recorded in this session."),
          " Pick a session with a 23-second personal set-up, or press ", tags$code("C"),
          " during a live Blink Live session and click Reload data.")))
    }
    NULL
  })
  output$cal_ear <- renderPlot({
    cal <- cal_data()
    validate(need(!is.null(cal) && cal$n_ear > 0L,
                  "No set-up eye-openness rows in this session yet."))
    plot_calibration_ear(cal)
  }, res = 110, bg = "#FFFFFF")
  output$cal_head <- renderPlot({
    cal <- cal_data()
    validate(need(!is.null(cal) && cal$n_forward > 0L,
                  "No look-forward head-pose rows in this session yet."))
    plot_calibration_head(cal)
  }, res = 110, bg = "#FFFFFF")
  output$cal_counterfactual <- renderUI({
    cal <- cal_data()
    if (is.null(cal) || cal$quality != "accepted") {
      return(div(class = "empty-note",
        p(strong("Counterfactual replay needs an accepted personal set-up."),
          " Complete the 23-second set-up (press ", tags$code("C"),
          " in Blink Live) to compare events under your personal curves versus the population rule.")))
    }
    sid <- cal_session_id()
    obs <- data()$observations[data()$observations$session_id %in% sid, , drop = FALSE]
    personal <- list(
      ear_threshold = cal$ear_threshold, ear_open_mu = cal$ear_open_mu, ear_open_sd = cal$ear_open_sd,
      yaw_mu = cal$yaw_mu, yaw_sd = cal$yaw_sd, pitch_mu = cal$pitch_mu, pitch_sd = cal$pitch_sd
    )
    cf <- counterfactual_calibration_replay(obs, personal, cal_params())
    if (!cf$has_monitoring) {
      return(div(class = "empty-note",
        p(strong("Record a few seconds after set-up to compare rules."),
          " This session has set-up frames, but no monitoring window after set-up yet.")))
    }
    tbl <- cf$by_behaviour
    delta_label <- if (cf$delta_total < 0) {
      sprintf("%d fewer alerts with personal curves", abs(cf$delta_total))
    } else if (cf$delta_total > 0) {
      sprintf("+%d more alerts with personal curves", cf$delta_total)
    } else {
      "Same total alerts under both rules"
    }
    delta_cls <- if (cf$delta_total < 0) "cf-delta cf-good" else "cf-delta"
    rows_ui <- lapply(seq_len(nrow(tbl)), function(i) {
      d <- tbl$difference[i]
      tags$tr(
        tags$td(key_mark(tbl$behaviour[i]), tbl$behaviour[i]),
        tags$td(class = "num mono", tbl$population[i]),
        tags$td(class = "num mono", tbl$personal[i]),
        tags$td(class = "num mono", if (d == 0) "0" else sprintf("%+d", d))
      )
    })
    tagList(
      div(class = "cf-strip",
        div(class = "cf-box",
            div(class = "ctx-label", "Population rule"),
            div(class = "cf-num mono", cf$population_total),
            div(class = "ctx-meta", sprintf("risky events · %.1f valid min", cf$valid_minutes))),
        div(class = "cf-box cf-personal",
            div(class = "ctx-label", "Personal curves"),
            div(class = "cf-num mono", cf$personal_total),
            div(class = delta_cls, delta_label))),
      div(class = "table-scroll",
          tags$table(class = "lab-table",
            tags$thead(tags$tr(tags$th("Behaviour"), tags$th(class = "num", "Population rule"),
                               tags$th(class = "num", "Personal curves"), tags$th(class = "num", "Change"))),
            tags$tbody(rows_ui))),
      p(class = "caption", paste("R replayed this session's exact monitoring observations twice through",
                                 "the exported multinomial logistic model and event rule — once with",
                                 "population values and once with this person's fitted set-up (H1).")))
  })
  # ---- Results (guide Phase 6 Step 2) ----
  result_file <- reactivePoll(2000, session,
    checkFunc = function() file.info(results_path)$mtime,
    valueFunc = function() if (file.exists(results_path)) readRDS(results_path))
  results <- reactive({
    req(!is.null(result_file()))
    result_file()
  })
  output$results_ctx <- renderUI({
    r <- result_file()
    if (is.null(r)) {
      return(tagList(field("Tested on", "Not run yet", "nothing tested yet"),
                     field("Unit", "Trial", "no trials yet"),
                     field("Model", "Multinomial logistic", "six states, one row per state")))
    }
    tagList(field("Tested on", sprintf("%d people", r$n_people), "leave-one-person-out"),
            field("Unit", "Trial", sprintf("%d trials", r$n_trials)),
            field("Model", "Multinomial logistic",
                  if (isTRUE(r$simulated)) "simulated study" else "study data"))
  })
  output$results_label <- renderUI({
    if (isTRUE(result_file()$simulated)) span(class = "example-label", "Example data, not a result")
  })
  output$results_body <- renderUI({
    if (is.null(result_file())) {
      return(div(class = "empty-state",
        lucide("info", 28, "#647184"),
        h2("No results yet"),
        p("Results are computed once, in R, by make_results.R and saved next to the database",
          "(results.rds). This tab only reads that file."),
        tags$pre(class = "empty-command", "make demo        # simulated example\nRscript r/blinkstats/inst/scripts/make_results.R --db=data/blink.sqlite"),
        p(class = "caption", "Accuracy is only shown when it comes from leave-one-person-out testing.")))
    }
    tagList(
      div(class = "analysis-grid",
        div(h2(class = "section-heading", "Accuracy (leave-one-person-out)"),
            uiOutput("accuracy"),
            div(class = "table-scroll", tableOutput("by_state")),
            p(class = "caption", textOutput("accuracy_caption", inline = TRUE))),
        div(h2(class = "section-heading", "Is 80% really 80%?"),
            plotOutput("reliability", height = "320px"),
            p(class = "caption", textOutput("brier", inline = TRUE)))),
      h2(class = "section-heading", "Confusion matrix"),
      p(class = "caption caption-top", "Rows: what the person acted. Columns: what Blink said. One count per trial."),
      div(class = "table-scroll", tableOutput("confusion")),
      h2(class = "section-heading", "Accuracy by lighting"),
      div(class = "table-scroll", tableOutput("conditions")),
      uiOutput("condition_details"),
      div(class = "analysis-grid",
        div(h2(class = "section-heading", "Personal versus population set-up (H1)"),
            p(class = "result-text", textOutput("h1", inline = TRUE))),
        div(h2(class = "section-heading", "Outside test"),
            p(class = "result-text", textOutput("outside", inline = TRUE)))),
      h2(class = "section-heading", "Eye closure and sleepiness (H2)"),
      p(class = "result-text", textOutput("h2", inline = TRUE)),
      plotOutput("fatigue", height = "300px"))
  })
  output$accuracy <- renderUI({
    r <- results()
    ci <- r$accuracy_ci
    div(class = "key-numbers",
        div(class = "key-number", div(class = "mono", fmt_num(r$accuracy$accuracy)),
            div(class = "key-label", "accuracy")),
        div(class = "key-number", div(class = "mono", sprintf("%s–%s", fmt_num(ci[[1]]), fmt_num(ci[[2]]))),
            div(class = "key-label", "95% interval (people resampled)")),
        div(class = "key-number", div(class = "mono", r$n_people), div(class = "key-label", "people")),
        div(class = "key-number", div(class = "mono", r$n_trials), div(class = "key-label", "trials")))
  })
  output$accuracy_caption <- renderText(paste(
    "Each person is tested on a model fitted without them; the interval is a cluster bootstrap",
    "over people, never over frames."))
  output$reliability <- renderPlot(plot_reliability(results()$reliability) + theme_blink(12),
                                   res = 110, bg = "#FFFFFF")
  output$brier <- renderText({
    r <- results()
    sprintf("Brier score %.3f · no-skill reference %.3f · %d trials with usable scores",
            r$brier, r$brier_no_skill, r$n_trials - r$n_unknown)
  })
  output$confusion <- renderTable(as.matrix(unclass(results()$accuracy$confusion)), rownames = TRUE,
                                  na = dash)
  output$by_state <- renderTable(pretty_names(as.data.frame(results()$accuracy$by_state)),
                                 digits = 2, na = dash)
  output$conditions <- renderTable({
    d <- results()$conditions$by_light
    validate(need(!is.null(d), "Lighting results are unavailable."))
    pretty_names(as.data.frame(d))
  }, digits = 2, na = dash)
  output$condition_details <- renderUI({
    d <- results()$conditions$misses
    if (is.null(d) || !nrow(d)) return(NULL)
    tags$details(tags$summary(sprintf("%d missed eating or drinking trials", nrow(d))),
                 tags$ul(lapply(seq_len(nrow(d)), function(i)
                   tags$li(paste(d$trial_id[i], d$lighting[i], d$instructed[i], "→", d$predicted[i])))))
  })
  output$h1 <- renderText({
    h <- results()$h1
    sprintf(paste("%d people (%d zero differences). Personal minus population:",
                  "%.2f false alarms per Normal hour (95%% interval %.2f to %.2f);",
                  "recall difference 95%% interval %.2f to %.2f. %s"),
            h$n_people, h$n_zero, h$mean_false_diff, h$false_diff_ci[1], h$false_diff_ci[2],
            h$recall_diff_ci[1], h$recall_diff_ci[2], h1_test_note(h))
  })
  output$h2 <- renderText({
    h <- results()$h2
    if (is.null(h) || !is.finite(h$r)) return("Not enough drive ratings for H2.")
    sprintf(paste("Within-person correlation %.2f (95%% interval %.2f to %.2f, p = %.3g),",
                  "%d ratings from %d people, %d ratings left out. Time on task can raise both."),
            h$r, h$ci[1], h$ci[2], h$p, h$n_ratings, h$n_people, h$n_dropped)
  })
  output$fatigue <- renderPlot({
    h <- results()$h2
    validate(need(!is.null(h) && is.finite(h$r), "No H2 plot available."))
    plot_fatigue(h) + theme_blink(12)
  }, res = 110, bg = "#FFFFFF")
  output$outside <- renderText({
    o <- results()$outside
    if (is.null(o)) return("The outside test has not been measured.")
    sprintf(paste("%d videos from %d people. AUC %.2f (95%% interval %.2f to %.2f).",
                  "Drowsy videos with a Drowsy event %.1f%%; alert videos %.1f%%."),
            o$n_videos, o$n_people, o$auc, o$auc_ci[1], o$auc_ci[2],
            100 * o$recall_drowsy, 100 * o$alert_event_share)
  })
  latest_challenge <- paste("(SELECT session_id FROM sessions WHERE session_type = 'challenge'",
                            "ORDER BY started_utc DESC, session_id DESC LIMIT 1)")
  challenge_scope <- paste("FROM challenge WHERE session_id IS", latest_challenge)
  tries <- reactivePoll(1000, session,
    checkFunc = function() query(paste("SELECT MAX(try_id) AS id", challenge_scope))$id,
    valueFunc = function() query(paste("SELECT *", challenge_scope, "ORDER BY try_id")))
  output$challenge_text <- renderText({
    t <- tries()
    if (nrow(t) == 0) {
      return("No tries yet. Start Blink Live with --session-type challenge and label each try with 1–6.")
    }
    s <- challenge_score(t$instructed == t$predicted)
    sprintf("%d of %d right (%.0f%%); 95%% interval %.0f%% to %.0f%%",
            sum(t$instructed == t$predicted), nrow(t), 100 * s$accuracy,
            100 * s$exact_ci[1], 100 * s$exact_ci[2])
  })
  output$challenge_curve <- renderPlot({
    t <- tries()
    req(nrow(t) > 0)
    s <- challenge_score(t$instructed == t$predicted)
    a <- s$posterior[["a"]]
    b <- s$posterior[["b"]]
    d <- data.frame(x = seq(0, 1, length.out = 401))
    d$y <- stats::dbeta(d$x, a, b)
    ci <- stats::qbeta(c(0.025, 0.975), a, b)
    ggplot2::ggplot(d, ggplot2::aes(x, y)) +
      ggplot2::geom_area(data = d[d$x >= ci[1] & d$x <= ci[2], ], fill = "#121A26", alpha = 0.08) +
      ggplot2::geom_line(colour = "#121A26", linewidth = 0.8) +
      ggplot2::geom_vline(xintercept = s$accuracy, colour = "#647184", linetype = "dashed") +
      ggplot2::scale_x_continuous(labels = function(x) paste0(round(100 * x), "%")) +
      ggplot2::labs(x = "Blink's accuracy on the professor's tries",
                    y = "Belief (Beta posterior, flat prior)") +
      theme_blink(12)
  }, res = 110, bg = "#FFFFFF")
}  # end of server

shinyApp(ui, server)
