# Build Guide — Analysis Lead

You turn Blink's logs into **answers**: every analysis the university brief asks for (how often, how long, when, how confident, which sessions differ), the fatigue hypothesis (H2), the conditions check, the Professor Challenge statistics, and you **show** them: Blink Lab (the Shiny dashboard), the session reports and the paper's results.

**Your folders:** `r/blinkstats/` (your files: `analysis.R`, `fatigue.R`, `challenge.R`, `black_box.R`, `checks.R` and their tests), `r/shiny/`, `r/quarto/`, `DESIGN.md`. The Model lead works in the same package (model, params, accuracy): agree who owns which file.

**Read first (about an hour):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [statistics.md](../statistics.md) §7–8 and §10–11 (your specification); [design.md §7](../design.md#7-the-screens); [study.md](../study.md).

> ⚠️ **Your rules:** episodes are counted from the `events` table, never from rows of measurements; rates are per **valid** hour; every number comes with its interval and its denominator; the dashboard and the paper compute nothing by hand: they call `blinkstats` functions, and every number in the paper is rebuilt by `quarto render`.

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Set-up | 1 | 1 | [ ] |
| 2 The brief's analyses and the dashboard | 1–4 | 2–5 | [ ] |
| 3 Check the pilot | 1 | 6 | [ ] |
| 4 Freeze the analysis plan | 1 | 7 | [ ] |
| 6 Fatigue, results, paper, reports | 1–4 | 8–11 | [ ] |
| 7 Challenge statistics and the demo | 1–3 | 11–12 | [ ] |

You also take your turn in the shared jobs ([team-plan.md §1](../team-plan.md#1-roles)): you coordinate the paper and run sessions on the rota.

> 💡 **How to read the code blocks.** The first line names the file. `# r/blinkstats/R/analysis.R` means "create this file"; `# add to ...` means "add this at the end"; `# replace analysis_tab in r/shiny/app.R` means "replace the line that starts with `analysis_tab <-`"; `# add inside server (r/shiny/app.R)` means "add this inside the `server` function, above the line `}  # end of server`". The R and Shiny blocks with a file name were run and their tests pass; the Quarto templates were not rendered when this guide was written (Quarto was not installed on that laptop), so check them on yours.

---

## Phase 0 — Set-up

### Phase 0 · Step 1 — Set up R and practise

Do [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day). Then in the RStudio console:

```r
install.packages(c("devtools", "testthat", "DBI", "RSQLite", "ggplot2", "jsonlite", "rmcorr",
                   "yaml", "pkgload", "shiny", "bslib", "quarto", "rmarkdown", "knitr"))
```

Practise on the simulator, the same way the Model lead does (their [Phase 0 Step 2](model-lead.md#phase-0--step-2--practise-on-the-existing-code)):

```r
devtools::load_all("r/blinkstats")
sim <- simulate_study(3, duration_s = 300, seed = 1)
head(sim$events)                       # one row per episode: what you will count and time
table(sim$events$behavior)             # how many episodes of each behaviour
tapply(sim$events$duration_ms / 1000, sim$events$behavior, median)   # median seconds
```

> ☕ **In Java terms.** `tapply(x, group, median)` is `Collectors.groupingBy(group, mapping(x, median))` in one call. A data frame is a table you can treat column by column (`sim$events$behavior`).

✅ You can say what each column of `sim$events` means.

- [ ] Set-up done

---

## Phase 2 — The brief's analyses and the dashboard

You build the analyses and Blink Lab **before** real data exist, on `data/sim.sqlite` from the Model lead (their P2 Step 1; anyone can make it with `write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")`).

**Order in practice:** the simulated database arrives in week 3, so in **week 2 do Step 2 (design) first**, then Step 1.

### Phase 2 · Step 1 — The brief's analyses

**Branch:** `task/analysis-brief` · **Builds:** ANALYSIS, BLACK-BOX · **Needs:** the Model lead's simulated database (their P2 Step 1) · **About:** 4 days

One function per row of [statistics.md §8](../statistics.md#8-what-the-brief-asks-for-analysis), plus `event_window()` for the Black Box chart (the 10 seconds before and after an event).

> 💡 **New idea: a confidence interval.** A range showing how sure we are: "phone uses 3.0 per hour (95% CI 1.1 to 6.5)". More data, narrower range. Every number we report has one.

> 💡 **New idea: the Poisson interval.** Counts of rare events in a fixed time follow a Poisson distribution. With n events in T hours, `poisson.test(n, T)$conf.int` gives an **exact** interval, honest even for small counts.

> 💡 **New idea: Poisson regression with an offset.** To compare sessions fairly, model the event **count** with `offset(log(valid_hours))`, so the model compares **rates**. If the counts vary more than Poisson allows (dispersion above 1), use `quasipoisson`. `exp(coef(fit))` reads as "×1.8 as many events per hour in dim light".

```r
# r/blinkstats/R/analysis.R
# The analyses the brief asks for (statistics.md section 8). Episodes ALWAYS come from `events`.

#' Events per valid hour with an exact Poisson 95% interval
rate_per_hour <- function(n_events, valid_hours) {
  ci <- stats::poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(n = n_events, hours = valid_hours, rate = n_events / valid_hours,
             lower = ci[1], upper = ci[2])
}

#' Count and median duration (with quartiles) per session and behaviour
episode_summary <- function(events) {
  groups <- split(events, list(events$session_id, events$behavior), drop = TRUE)
  do.call(rbind, lapply(groups, function(g) data.frame(
    session_id = g$session_id[1], behavior = g$behavior[1], n = nrow(g),
    median_s = stats::median(g$duration_ms) / 1000,
    q1_s = stats::quantile(g$duration_ms, 0.25, names = FALSE) / 1000,
    q3_s = stats::quantile(g$duration_ms, 0.75, names = FALSE) / 1000)))
}

#' Episodes per valid hour for each behaviour, over all sessions
rates_by_behaviour <- function(events, sessions) {
  hours <- sum(sessions$valid_seconds) / 3600
  do.call(rbind, lapply(split(events, events$behavior), function(g)
    cbind(behavior = g$behavior[1], rate_per_hour(nrow(g), hours))))
}

#' Do sessions in dim light have more events per hour? Poisson regression with exposure
compare_sessions <- function(events, sessions, behavior) {
  n <- table(factor(events$session_id[events$behavior == behavior], levels = sessions$session_id))
  d <- data.frame(sessions, n = as.vector(n))
  fit <- stats::glm(n ~ lighting + offset(log(valid_seconds / 3600)),
                    family = stats::poisson, data = d)
  dispersion <- sum(stats::residuals(fit, type = "pearson")^2) / stats::df.residual(fit)
  if (is.finite(dispersion) && dispersion > 1) {
    fit <- stats::update(fit, family = stats::quasipoisson)   # more spread than Poisson allows
  }
  list(fit = fit, dispersion = dispersion,
       rate_ratios = exp(cbind(ratio = stats::coef(fit), stats::confint.default(fit))))
}

#' The Black Box: the measurements from `seconds` before an event to `seconds` after it
event_window <- function(obs, event, seconds = 10) {
  pad <- seconds * 1000
  end <- if (is.na(event$end_t_ms)) max(obs$t_ms) else event$end_t_ms
  obs[obs$session_id == event$session_id &
        obs$t_ms >= event$start_t_ms - pad & obs$t_ms <= end + pad, ]
}
```

```r
# r/blinkstats/tests/testthat/test-analysis.R
events <- data.frame(session_id = c("S1", "S1", "S1", "S2"),
                     behavior = c("Drowsy", "Drowsy", "Using Phone", "Drowsy"),
                     start_t_ms = c(0, 10000, 20000, 0), end_t_ms = c(2000, 14000, 30000, 3000),
                     duration_ms = c(2000, 4000, 10000, 3000))

test_that("ANALYSIS: episodes are counted from events with their median duration", {
  s <- episode_summary(events)
  s1 <- s[s$session_id == "S1" & s$behavior == "Drowsy", ]
  expect_equal(s1$n, 2)
  expect_equal(s1$median_s, 3)
})

test_that("ANALYSIS: rate per valid hour with an exact Poisson interval", {
  r <- rate_per_hour(6, 2)
  expect_equal(r$rate, 3)
  expect_equal(c(r$lower, r$upper), poisson.test(6, 2)$conf.int[1:2])
})

test_that("ANALYSIS: dim light with twice the rate gives a rate ratio near 2", {
  set.seed(4)
  sessions <- data.frame(session_id = sprintf("S%02d", 1:40), valid_seconds = 3600,
                         lighting = rep(c("bright", "dim"), 20))
  n <- rpois(40, ifelse(sessions$lighting == "dim", 20, 10))
  ev <- data.frame(session_id = rep(sessions$session_id, n), behavior = "Using Phone")
  rr <- compare_sessions(ev, sessions, "Using Phone")$rate_ratios
  expect_equal(unname(rr["lightingdim", "ratio"]), 2, tolerance = 0.2)
})

test_that("BLACK-BOX: the event window covers 10 s either side", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 60000, by = 1000))
  w <- event_window(obs, events[2, ])                 # event from 10 s to 14 s
  expect_equal(range(w$t_ms), c(0, 24000))
})
```

> ☕ **In Java terms.** `split(events, list(session, behaviour))` then `lapply` is `Collectors.groupingBy(e -> key)` followed by a map over the groups. `glm(...)` fits a whole regression in one line, something Java has no standard library for. Formulas such as `n ~ lighting + offset(...)` are a small language for "count explained by lighting", read by the model function.

**Task description:**

```text
Build the brief's analyses in r/blinkstats/R/analysis.R for ANALYSIS and BLACK-BOX (TEST-ANALYSIS-1
to -3, TEST-BLACK-BOX-1) as in Phase 2 Step 1 of docs/guide/analysis-lead.md, one function per row
of docs/statistics.md section 8, plus event_window(). Episodes only from the events table; rates per
valid hour with exact Poisson intervals; session comparison by Poisson regression with an offset.
Tests on hand-made rows and simulated counts with a known answer.
```

✅ **Done when** every analysis returns the known counts, durations and rates.

- [ ] Step 1 merged

### Phase 2 · Step 2 — Design first

**Builds:** DASHBOARD · **About:** 1–2 days

Design comes before code ([RULES.md §8](../../RULES.md#8-design)). Sketch the three tabs from [design.md §7](../design.md#7-the-screens), and write `DESIGN.md` for **both** Blink Live and Blink Lab. Show the team still images; agree. A skeleton to fill in (the values are only examples):

```markdown
# Blink design

## State colours (Blink Live and Blink Lab)
| State | Colour | Text on it |
|---|---|---|
| Normal | #2E7D32 (green) | white |
| Eating, Drinking | #F9A825 (amber) | black |
| Drowsy, Distracted, Using Phone | #C62828 (red) | white |
| Unknown | #757575 (grey) | white |

## Warnings
- INFO: a small amber line under the state card; no sound.
- WARNING: an amber banner across the top with the behaviour and an Acknowledge button.
- CRITICAL: a red banner and one beep; it stays until acknowledged or cleared.

## Type
- A system font (no download needed, so the offline demo looks the same).
- State card 32 pt bold; everything else 14 pt.

## Light and dark
Both modes; check the colours keep enough contrast in each.
```

The dashboard uses the same colours through a bslib theme (put it at the top of `app.R` in Step 2, with your agreed values):

```r
theme <- bs_theme(version = 5, primary = "#1F6FEB", success = "#2E7D32", warning = "#F9A825",
                  danger = "#C62828", base_font = font_collection("system-ui", "sans-serif"))
```

🤝 The App lead uses `DESIGN.md` for the live window.

- [ ] Design approved

### Phase 2 · Step 3 — The app and the Live tab

**Branch:** `task/analysis-shiny-live` · **Builds:** DASHBOARD · **About:** 2–3 days

> 💡 **New idea: Shiny.** An R package that turns R code into an interactive web page. You describe the page (the **UI**: tabs, tables, plots) and what to compute (the **server**). When something changes, Shiny recomputes only what depends on it (**reactivity**), like spreadsheet cells.

> ☕ **In Java terms.** The UI is the template (like a Thymeleaf page) and the server is the controller, but both run in one R process and talk over a websocket, so the page updates without reloading. A **reactive** value is an observable: everything that read it is recomputed when it changes (the observer pattern, done for you). `output$state <- renderText(...)` binds a page element to code, a bit like a model attribute that refreshes itself.

```r
# r/shiny/app.R
# Blink Lab. Run from the project folder: Rscript -e 'shiny::runApp("r/shiny")'
library(shiny)
library(bslib)
root <- Sys.getenv("BLINK_ROOT", ".")                         # the project folder (tests set it)
pkgload::load_all(file.path(root, "r/blinkstats"), quiet = TRUE)
db_path <- Sys.getenv("BLINK_DB", file.path(root, "data/sim.sqlite"))   # later: data/blink.sqlite
P_COLUMNS <- c("p_normal", "p_drowsy", "p_distracted", "p_phone", "p_eating", "p_drinking")

query <- function(sql) {                                     # open, ask, close (read-only)
  con <- blink_connect(db_path)
  on.exit(DBI::dbDisconnect(con))
  DBI::dbGetQuery(con, sql)
}

live_tab <- nav_panel("Live",
  layout_columns(
    card(card_header("Now"), textOutput("state"), textOutput("alert")),
    card(card_header("Probabilities"), tableOutput("probs"))),
  card(card_header("Latest rows"), tableOutput("recent")))
analysis_tab <- nav_panel("Analysis", "Coming in Step 3")
results_tab <- nav_panel("Results", "Coming in Phase 6")

ui <- page_navbar(title = "Blink Lab", live_tab, analysis_tab, results_tab)

server <- function(input, output, session) {
  latest <- reactivePoll(1000, session,                      # check every second
    checkFunc = function() query("SELECT MAX(observation_id) AS id FROM observations")$id,
    valueFunc = function() query("SELECT * FROM observations ORDER BY observation_id DESC LIMIT 600"))
  output$state <- renderText(latest()$primary_state[1])
  output$alert <- renderText(paste("Warning level:", latest()$alert_level[1]))
  output$probs <- renderTable(data.frame(state = BLINK_STATES,
                                         probability = unlist(latest()[1, P_COLUMNS])))
  output$recent <- renderTable(head(latest()[c("t_ms", "primary_state", "ear_avg", "alert_level")],
                                    10))
}  # end of server

shinyApp(ui, server)
```

> 💡 **New idea: `reactivePoll`.** Every second it runs the cheap `checkFunc` (the newest row number); only when that number changes does it run the expensive `valueFunc` and update the page. On simulated data the probabilities are empty (`NA`): only the live app writes them.

The tests share one small simulated database. testthat runs files named `setup*.R` before the tests:

```r
# r/shiny/tests/testthat/setup.R
# Run the dashboard tests from the project folder:
#   Rscript -e 'testthat::test_dir("r/shiny/tests/testthat")'
root <- normalizePath("../../../..")                         # tests run in r/shiny/tests/testthat
Sys.setenv(BLINK_ROOT = root)
pkgload::load_all(file.path(root, "r/blinkstats"), quiet = TRUE)
db <- tempfile(fileext = ".sqlite")
write_sim_db(simulate_study(2, duration_s = 60, seed = 1), db,
             file.path(root, "python_app/storage/schema.sql"))
Sys.setenv(BLINK_DB = db)
```

```r
# r/shiny/tests/testthat/test-live.R
test_that("DASHBOARD: the Live tab shows the newest saved state", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  newest <- DBI::dbGetQuery(con, "SELECT primary_state FROM observations
                                  ORDER BY observation_id DESC LIMIT 1")$primary_state
  DBI::dbDisconnect(con)
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_equal(output$state, newest)
  })
})
```

To watch the Live tab move without the Python app, run this in a second terminal while the dashboard is open; it adds one simulated row every 100 ms:

```r
# r/shiny/dev/feed_sim.R — Rscript r/shiny/dev/feed_sim.R   (stop with Ctrl + C)
pkgload::load_all("r/blinkstats", quiet = TRUE)
rows <- simulate_session(600, session_id = "SIM01-S01", seed = 3)$observations
rows$primary_state <- rows$true_state
rows$true_state <- NULL
con <- DBI::dbConnect(RSQLite::SQLite(), "data/sim.sqlite")
for (i in seq_len(nrow(rows))) {
  DBI::dbAppendTable(con, "observations", rows[i, ])
  Sys.sleep(0.1)
}
```

> ☕ **In Java terms.** `reactivePoll` is like a `@Scheduled(fixedRate = 1000)` job that first checks a cheap version number (like an HTTP `ETag`) and only reloads the data when it changed. `on.exit(DBI::dbDisconnect(con))` is `finally { con.close(); }`. `Sys.getenv("BLINK_DB", default)` is `System.getenv()` with a default.

**Task description:**

```text
Build r/shiny/app.R for DASHBOARD (TEST-DASHBOARD-1) as in Phase 2 Step 3 of
docs/guide/analysis-lead.md: bslib page_navbar with Live, Analysis and Results tabs; the Live tab
polls the database every second with reactivePoll (path from BLINK_DB) and shows the current state,
the six probabilities, the latest rows and the warning level, following DESIGN.md. No statistics
computed in the app. A shiny::testServer test for the Live tab on a simulated database.
```

✅ **Done when** the test passes and the Live tab updates within about a second of a new row; screenshots in the pull request.

- [ ] Step 3 merged

### Phase 2 · Step 4 — The Analysis tab and the Black Box

**Branch:** `task/analysis-shiny-tab` · **Builds:** DASHBOARD, ANALYSIS, BLACK-BOX · **Needs:** your Step 1 · **About:** 3 days

Every analysis from your Step 1 functions, with a session filter, and the **Black Box**: pick an event to see its chart (eye openness, head angles and probabilities, 10 seconds either side, the event shaded). The chart is a function in `blinkstats`, so the session report (Phase 6) draws exactly the same picture.

```r
# r/blinkstats/R/black_box.R
#' The Black Box chart of one event: measurements and probabilities around it, the event shaded
black_box_plot <- function(obs, event, seconds = 10) {
  w <- event_window(obs, event, seconds)
  what <- c(ear_avg = "Eye openness", yaw_deg = "Yaw (degrees)", pitch_deg = "Pitch (degrees)",
            p_drowsy = "P(Drowsy)", p_distracted = "P(Distracted)", p_phone = "P(Using Phone)")
  long <- do.call(rbind, lapply(names(what), function(k)
    data.frame(t_s = w$t_ms / 1000, value = w[[k]], what = what[[k]])))
  end <- if (is.na(event$end_t_ms)) max(w$t_ms) else event$end_t_ms
  ggplot2::ggplot(long, ggplot2::aes(t_s, value)) +
    ggplot2::annotate("rect", xmin = event$start_t_ms / 1000, xmax = end / 1000,
                      ymin = -Inf, ymax = Inf, alpha = 0.15, fill = "red") +
    ggplot2::geom_line(na.rm = TRUE) +
    ggplot2::facet_wrap(~what, ncol = 1, scales = "free_y") +
    ggplot2::labs(x = "Seconds into the session", y = NULL,
                  title = paste(event$behavior, "event", event$event_id))
}
```

```r
# replace analysis_tab in r/shiny/app.R
analysis_tab <- nav_panel("Analysis",
  layout_sidebar(
    sidebar = sidebar(selectInput("session", "Session", choices = NULL),
                      selectInput("event", "Event for the Black Box", choices = NULL),
                      actionButton("reload", "Reload data")),
    card(card_header("Episodes per session (from the events table)"), tableOutput("episodes")),
    card(card_header("Episodes per valid hour, all sessions"), tableOutput("rates")),
    card(card_header("Black Box"), plotOutput("blackbox", height = 600))))
```

```r
# add inside server (r/shiny/app.R)
  data <- eventReactive(input$reload, load_blink(db_path), ignoreNULL = FALSE)  # once, and on Reload
  observe(updateSelectInput(session, "session", choices = data()$sessions$session_id))
  observe({
    ev <- data()$events
    updateSelectInput(session, "event", choices = ev$event_id[ev$session_id == input$session])
  })
  output$episodes <- renderTable({
    req(input$session)
    episode_summary(data()$events[data()$events$session_id == input$session, ])
  })
  output$rates <- renderTable(rates_by_behaviour(data()$events, data()$sessions))
  output$blackbox <- renderPlot({
    req(input$event)
    d <- data()
    black_box_plot(d$observations, d$events[d$events$event_id == input$event, ])
  })
```

```r
# r/shiny/tests/testthat/test-analysis.R
test_that("DASHBOARD: the Analysis tab lists episodes and draws the Black Box", {
  shiny::testServer(file.path(root, "r/shiny"), {
    session$setInputs(session = "SIM01-S01")
    expect_match(output$episodes, "SIM01-S01")
    session$setInputs(event = data()$events$event_id[1])
    expect_false(is.null(output$blackbox$src))       # a picture was drawn
  })
})
```

> ☕ **In Java terms.** `eventReactive(input$reload, ...)` recomputes only when the button is pressed (an event listener with a cached result). `observe(...)` is a side effect that reruns whenever what it reads changes, like an `@EventListener` that updates the drop-down. `req(input$event)` stops quietly while nothing is chosen, a guard clause like `if (event == null) return;`.

✅ **Done when** the tests pass and every brief analysis and the Black Box chart work on simulated data; screenshots in the pull request.

- [ ] Step 4 merged

---

## Phase 3 — Check the pilot

### Phase 3 · Step 1 — Check the pilot sessions

Two team members each do a full pilot session (the Vision lead sets up the camera) following [study.md §2 and §5](../study.md#2-the-session-about-39-minutes-seated-no-driving): set-up, the two Normal blocks and 24 trials, a short drive with ratings. Your job is to prove the data are complete: check every table was filled, then run your analyses and the Model lead's set-up fit on the pilot data. Pilot data are not study data. A check to run after each session (and after every study session):

```r
# r/blinkstats/R/checks.R
#' How many rows one session saved in each table (for the pilot and session-day checks)
check_session <- function(db, session_id) {
  con <- blink_connect(db)
  on.exit(DBI::dbDisconnect(con))
  count <- function(sql) DBI::dbGetQuery(con, sql, params = list(session_id))[[1]]
  c(observations = count("SELECT COUNT(*) FROM observations WHERE session_id = ?"),
    setup_rows = count("SELECT COUNT(*) FROM observations WHERE session_id = ? AND setup_step IS NOT NULL"),
    events = count("SELECT COUNT(*) FROM events WHERE session_id = ?"),
    trials = count("SELECT COUNT(*) FROM trials WHERE session_id = ?"),
    excluded = count("SELECT COUNT(*) FROM trials WHERE session_id = ? AND excluded = 1"),
    ratings = count("SELECT COUNT(*) FROM kss WHERE session_id = ?"))
}
```

```r
# r/blinkstats/tests/testthat/test-checks.R
test_that("EXPERIMENT: check_session counts one session's rows", {
  schema <- "../../../../python_app/storage/schema.sql"
  skip_if_not(file.exists(schema))
  path <- tempfile(fileext = ".sqlite")
  write_sim_db(simulate_study(2, duration_s = 30, seed = 2), path, schema)
  n <- check_session(path, "SIM01-S01")
  expect_equal(n[["observations"]], 300)              # 30 s at 10 rows per second
  expect_equal(n[["trials"]], 0)
})
```

```r
check_session("data/blink.sqlite", "S20270301101500")
```

For a 39-minute session expect about 23,000 observations, 26 `trials` rows (24 acted trials plus 2 Normal blocks, `note = "normal block"`) and 4 ratings (at 0, 5, 10 and 15 minutes of the drive).

- [ ] Pilot done; checklist updated

---

## Phase 4 — Freeze the analysis plan

### Phase 4 · Step 1 — Tag `prereg-v1.0`

With the Model lead: [statistics.md](../statistics.md) is complete (including the precision table); ask a teammate to read it if you can. Then, **before the first volunteer**:

```bash
git switch main && git pull && git tag prereg-v1.0 && git push origin prereg-v1.0
```

Anyone can later check the plan came first: `git log -1 --format=%ci prereg-v1.0` prints the tag's date, which must be before the first session's date.

> 💡 **New idea: why freeze first?** If we chose the analysis after seeing results, we could pick the version that looks best without meaning to. The tag proves the plan came first.

- [ ] Tag pushed (date: ________)

---

## Phase 6 — Fatigue, results, paper, reports

### Phase 6 · Step 1 — H2 (fatigue) and conditions

**Branch:** `task/analysis-fatigue` · **Builds:** FATIGUE-STUDY, CONDITIONS · **About:** 2–3 days

**H2** asks whether eye closure rises with sleepiness **within each person**. For each sleepiness rating, take the share of frames with the eyes below that person's cut-off in the 5 minutes before it, then the repeated-measures correlation. **Count only the drive:** the 5 minutes before the first rating are the acted trials (including acted Drowsy with closed eyes), so frames before the drive starts (the end of the last trial) are left out, and the rating at the start of the drive has no frames and drops out. **Conditions:** accuracy per lighting level, from the Model lead's trial predictions.

```r
# r/blinkstats/R/fatigue.R
#' H2: eye closure (share of frames below the person's cut-off) in the minutes before each rating,
#' counting only the drive (frames after drive_start_by_session), never the acted trials before it
eye_closure_before <- function(obs, kss, threshold_by_session, drive_start_by_session,
                               minutes = 5) {
  kss$eye_closure <- vapply(seq_len(nrow(kss)), function(i) {
    s <- kss$session_id[i]
    end <- kss$t_min[i] * 60000
    start <- max(end - minutes * 60000, drive_start_by_session[[s]])
    e <- obs$ear_avg[obs$session_id == s & obs$t_ms > start & obs$t_ms <= end]
    if (all(is.na(e))) return(NA_real_)          # no drive frames yet (the first rating)
    mean(e < threshold_by_session[[s]], na.rm = TRUE)
  }, numeric(1))
  kss
}
```

```r
# r/blinkstats/tests/testthat/test-fatigue.R
test_that("FATIGUE-STUDY: eye closure is measured in the 5 minutes before each rating", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 600000, by = 1000),
                    ear_avg = c(rep(0.3, 301), rep(0.1, 300)))   # eyes closed after 5 minutes
  kss <- data.frame(session_id = "S1", t_min = c(5, 10), score = c(3, 7))
  out <- eye_closure_before(obs, kss, c(S1 = 0.2), c(S1 = 0))
  expect_equal(out$eye_closure, c(0, 1))
})

test_that("FATIGUE-STUDY: eye closure counts only the drive, never the acted trials before it", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 600000, by = 1000),
                    ear_avg = c(rep(0.1, 121), rep(0.3, 180), rep(0.1, 300)))  # trials: eyes shut
  kss <- data.frame(session_id = "S1", t_min = c(2, 5, 10), score = c(2, 3, 7))
  out <- eye_closure_before(obs, kss, c(S1 = 0.2), c(S1 = 120000))   # the drive starts at 2 min
  expect_equal(out$eye_closure, c(NA, 0, 1))         # the rating at the drive's start drops out
})
```

> 💡 **New idea: within-person correlation.** People with small eyes might always look "more closed" without being sleepier. Repeated-measures correlation asks the real question: when **this** person gets sleepier, does **their** eye closure rise?

> ⚠️ **Time is a hidden third variable.** Sleepiness ratings and eye closure may both rise just because the drive goes on (tired eyes, boredom), so `rmcorr` alone cannot say that sleepiness causes the eye closure. The pre-registered H2 is still `rmcorr`; the paper states this limit, and one **exploratory** mixed model adds the minute (`nlme`, which comes with R). If every person's rating rises exactly in step with time, the model cannot separate the two: say so rather than reading its numbers. ☕ Like two metrics that both climb with uptime: correlated, but uptime may drive both.

Run it on the study data at the end of the Model lead's `make_results.R` (it defines `d`, `study`, `obs`, `pop` and `pred`; `setup_values()` is in their `setup_fit.R`):

```r
thresholds <- sapply(study$session_id,
                     function(s) setup_values(d$calibrations, s, pop)$ear_threshold)
drive_start <- sapply(study$session_id,                     # the drive starts after the last trial
                      function(s) max(d$trials$end_t_ms[d$trials$session_id == s]))
k <- eye_closure_before(obs, d$kss[d$kss$session_id %in% study$session_id, ], thresholds,
                        drive_start)
k <- k[!is.na(k$eye_closure), ]                             # report how many ratings dropped out
k$participant_code <- factor(study$participant_code[match(k$session_id, study$session_id)])
h2 <- rmcorr::rmcorr(participant = participant_code, measure1 = eye_closure, measure2 = score,
                     dataset = k)
h2$r; h2$CI; h2$p

# Exploratory (D-020): sleepiness and eye closure can both rise just because time passes.
# Does sleepiness still go with eye closure once the minute is in the model?
h2_time <- nlme::lme(eye_closure ~ score + t_min, random = ~ 1 | participant_code, data = k)
summary(h2_time)$tTable                                     # label it exploratory in the paper

by_light <- split(pred, pred$lighting)                      # lighting comes from the trials table
lapply(by_light, function(x) c(accuracy = mean(x$instructed == x$predicted),
                               cluster_boot_ci(x, function(y) mean(y$instructed == y$predicted))))
```

```r
# add to r/blinkstats/tests/testthat/test-fatigue.R
test_that("FATIGUE-STUDY: rmcorr finds a within-person rise hidden by people's differences", {
  set.seed(6)
  k <- do.call(rbind, lapply(1:8, function(p) {
    score <- 2:5 + p                                 # sleepier people rate higher overall...
    data.frame(participant_code = factor(p, levels = 1:8), score = score,
               eye_closure = 0.5 - 0.05 * p + 0.03 * (score - p) + rnorm(4, 0, 0.005))
  }))
  fit <- rmcorr::rmcorr(participant = participant_code, measure1 = eye_closure, measure2 = score,
                        dataset = k)
  expect_gt(fit$r, 0.8)                              # ...but within each person closure rises
})
```

Also list where eating and drinking fail (which trials, which light), honestly.

- [ ] Step 1 merged (TEST-FATIGUE-STUDY-2, TEST-CONDITIONS-1)

---

### Phase 6 · Step 2 — The Results tab

**Builds:** DASHBOARD, ACCURACY, CONFIDENCE, FATIGUE-STUDY, CHALLENGE · The Model lead's `make_results.R` (with your H2 and conditions added) saves every result to `data/results.rds`; the tab only reads it. The Challenge score updates live from the `challenge` table.

```r
# replace results_tab in r/shiny/app.R
results_tab <- nav_panel("Results",
  layout_columns(
    card(card_header("Accuracy (leave-one-person-out)"), tableOutput("accuracy")),
    card(card_header("Is 80% really 80%?"), plotOutput("reliability"))),
  card(card_header("Professor Challenge"), textOutput("challenge_text"),
       plotOutput("challenge_curve", height = 250)))
```

```r
# add inside server (r/shiny/app.R)
  results <- reactive({
    path <- file.path(root, "data/results.rds")
    validate(need(file.exists(path), "No results yet: run make_results.R"))
    readRDS(path)
  })
  output$accuracy <- renderTable({
    r <- results()
    data.frame(trials = r$n_trials, people = r$n_people, accuracy = r$accuracy$accuracy,
               lower_95 = r$accuracy_ci[[1]], upper_95 = r$accuracy_ci[[2]])
  })
  output$reliability <- renderPlot(plot_reliability(results()$reliability))
  tries <- reactivePoll(1000, session,
    checkFunc = function() query("SELECT COUNT(*) AS n FROM challenge")$n,
    valueFunc = function() query("SELECT * FROM challenge ORDER BY try_id"))
  output$challenge_text <- renderText({
    t <- tries()
    req(nrow(t) > 0)
    s <- challenge_score(t$instructed == t$predicted)
    sprintf("%d of %d right (%.0f%%); 95%% interval %.0f%% to %.0f%%",
            sum(t$instructed == t$predicted), nrow(t), 100 * s$accuracy,
            100 * s$exact_ci[1], 100 * s$exact_ci[2])
  })
  output$challenge_curve <- renderPlot({
    t <- tries()
    req(nrow(t) > 0)
    s <- challenge_score(t$instructed == t$predicted)
    curve(dbeta(x, s$posterior[["a"]], s$posterior[["b"]]), 0, 1, lwd = 2,
          xlab = "Blink's accuracy", ylab = "How much we believe it")
  })
```

```r
# r/shiny/tests/testthat/test-results.R
test_that("CHALLENGE: the Results tab counts the professor's tries live", {
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  DBI::dbAppendTable(con, "challenge", data.frame(
    t_ms = 1:4, instructed = c("Drinking", "Eating", "Normal", "Drowsy"),
    predicted = c("Drinking", "Eating", "Normal", "Normal")))
  DBI::dbDisconnect(con)
  shiny::testServer(file.path(root, "r/shiny"), {
    expect_match(output$challenge_text, "^3 of 4 right")
  })
})
```

Add the H1 and H2 results the same way once `make_results.R` saves them.

- [ ] Step 2 merged

### Phase 6 · Step 3 — The paper

**Branch:** `task/analysis-paper` · **Builds:** ANALYSIS, ACCURACY · **About:** 1–2 weeks

You write the results and put the paper together; each teammate writes the methods of what they built (Vision: measurements; App: the live app; Model: the model and fair accuracy).

> 💡 **New idea: Quarto.** A `.qmd` file mixes text with R code. `quarto render` runs the code and puts the numbers, tables and figures into the document. Change the data, render again, every number updates. **Nothing is typed in by hand.**

`format: typst` makes a PDF with the typesetter built into Quarto (no LaTeX to install); use `format: pdf` only if the course asks for LaTeX.

````markdown
---
title: "Blink: every alert is a statistical decision"
format: typst
execute:
  echo: false
  warning: false
---

```{r setup}
pkgload::load_all("../blinkstats", quiet = TRUE)     # paths are relative to r/quarto/
d <- load_blink("../../data/blink.sqlite")
res <- readRDS("../../data/results.rds")             # made by make_results.R
```

Blink classified `r res$n_trials` acted trials from `r res$n_people` volunteers, each judged
by a model that had never seen that person, with an accuracy of
`r round(100 * res$accuracy$accuracy)`% (95% interval
`r round(100 * res$accuracy_ci[[1]])`% to `r round(100 * res$accuracy_ci[[2]])`%).

```{r fig-reliability}
#| fig-cap: "Reliability of Blink's probabilities (leave-one-person-out)."
plot_reliability(res$reliability)
```
````

Sections: introduction; methods (from [design.md](../design.md) and [statistics.md](../statistics.md)); results (one section per analysis and hypothesis); limitations, honestly (where it fails; [statistics.md §12](../statistics.md#12-limits-we-will-state)); conclusion. Render with:

```bash
quarto render r/quarto/paper.qmd
```

> ☕ **In Java terms.** A Quarto file is like a Thymeleaf or JSP template, but it is filled in once at build time instead of on every request: `` `r round(100 * x)` `` is `${...}` in a template.

✅ **Done when** the whole paper rebuilds from the database with one command.

- [ ] Paper renders

### Phase 6 · Step 4 — The session report (one click)

**Builds:** BLACK-BOX · `r/quarto/session_report.qmd`, one PDF per session: states over time, the events with their Black Box charts, warnings, sleepiness ratings.

````markdown
---
title: "Blink session report"
format: typst
params:
  session_id: "SIM01-S01"
  db: "../../data/sim.sqlite"
execute:
  echo: false
  warning: false
---

```{r setup}
pkgload::load_all("../blinkstats", quiet = TRUE)
d <- load_blink(params$db)
s <- params$session_id
obs <- d$observations[d$observations$session_id == s, ]
ev <- d$events[d$events$session_id == s, ]
```

**Session `r s`**: `r nrow(ev)` events in `r round(max(obs$t_ms) / 60000, 1)` minutes.

```{r states}
#| fig-cap: "State over time"
ggplot2::ggplot(obs, ggplot2::aes(t_ms / 60000, primary_state)) +
  ggplot2::geom_point(size = 0.4) + ggplot2::labs(x = "Minutes", y = NULL)
```

```{r events}
knitr::kable(ev[c("behavior", "start_utc", "duration_ms", "peak_prob", "alert_level")])
```

```{r black-boxes}
for (i in seq_len(nrow(ev))) print(black_box_plot(d$observations, ev[i, ]))
```
````

```bash
quarto render r/quarto/session_report.qmd -P session_id:S20270301101500 -P db:../../data/blink.sqlite
```

> 💡 **New idea: a parameterised report.** One template, many reports: `-P session_id:...` makes it show that session.

- [ ] Report renders for any session (TEST-BLACK-BOX-2)

---

## Phase 7 — Challenge statistics and the demo

### Phase 7 · Step 1 — `challenge_score()`

**Branch:** `task/analysis-challenge` · **Builds:** CHALLENGE · **About:** 1 day

> 💡 **New idea: Bayesian updating.** Start with a belief about the accuracy, a Beta curve. We start **flat**, Beta(1, 1): every accuracy is equally likely, so our own study gives the curve no head start ([D-020](../decisions.md)). After x right out of n tries, Beta(1, 1) becomes Beta(1 + x, 1 + n − x). The curve narrows with every try, so the audience watches the evidence build up.

```r
# r/blinkstats/R/challenge.R
#' Challenge Mode: accuracy with its exact interval and the Beta posterior
challenge_score <- function(correct, prior_a = 1, prior_b = 1) {   # flat prior (D-020): keep 1, 1
  x <- sum(correct); n <- length(correct)
  list(accuracy = x / n,
       exact_ci = stats::binom.test(x, n)$conf.int,                 # Clopper-Pearson
       posterior = c(a = prior_a + x, b = prior_b + n - x),
       credible = stats::qbeta(c(0.025, 0.975), prior_a + x, prior_b + n - x))
}
```

```r
# r/blinkstats/tests/testthat/test-challenge.R
test_that("CHALLENGE: 8 right of 10 gives the exact interval and Beta(9, 3)", {
  s <- challenge_score(c(rep(TRUE, 8), rep(FALSE, 2)))
  expect_equal(s$accuracy, 0.8)
  expect_equal(unname(s$posterior), c(9, 3))
  expect_equal(s$exact_ci[1:2], binom.test(8, 10)$conf.int[1:2])
  expect_equal(s$credible, qbeta(c(0.025, 0.975), 9, 3))
})
```

The curve for the dashboard: `curve(dbeta(x, s$posterior["a"], s$posterior["b"]), 0, 1)`.

- [ ] Step 1 merged (TEST-CHALLENGE-1)

### Phase 7 · Step 2 — The demo script and rehearsals (with everyone)

Turn [team-plan.md §8](../team-plan.md#8-the-demo-10-minutes) into a minute-by-minute script with a backup for each part (the times and roles below are §8's):

```text
Time        Who                What                                            If it fails
0:00-0:45   Analysis           Hook: every decision was calculated in R        -
0:45-1:45   App                Personal set-up: a volunteer's cut-off appears  Pre-recorded set-up
1:45-3:45   Vision             Live: drink, phone, look away; one calm warning Replay mode (App P7 Step 2)
3:45-4:45   Analysis           Black Box: pick the warning, see the evidence   Screenshot
4:45-7:15   Model, Analysis    Accuracy, H1, reliability (Model); H2 (Analysis) The paper's figures
7:15-9:15   All                Professor Challenge: the curve narrows          Run it on replay
9:15-10:00  Analysis           The one-click report; our limits                PDF ready
```

Rehearse the whole demo **twice** on the demo laptop with Wi-Fi off. Everyone practises the likely questions.

- [ ] Rehearsal 1
- [ ] Rehearsal 2

### Phase 7 · Step 3 — Hand-in

1. Build and check the Word documentation pack:

   ```bash
   make docs
   ```

   (It writes `docs/build/out/Blink-Documentation-Pack.docx`.)
2. Final pull requests merged; tag the hand-in version:

   ```bash
   git switch main && git pull && git tag v1.0 && git push origin v1.0
   ```

3. Delete the study database and the paper code–name list; note the date.
4. Write `docs/lessons-learned.md` together (everyone).

- [ ] Project closed

Sources: [Mastering Shiny](https://mastering-shiny.org/), [reactivePoll](https://shiny.posit.co/r/reference/shiny/latest/reactivepoll.html), [testServer](https://shiny.posit.co/r/reference/shiny/latest/testserver.html), [bslib](https://rstudio.github.io/bslib/), [Quarto with R](https://quarto.org/docs/computations/r.html), [Quarto parameters](https://quarto.org/docs/computations/parameters.html), [rmcorr](https://cran.r-project.org/package=rmcorr), [Bakdash & Marusich 2017](https://doi.org/10.3389/fpsyg.2017.00456).
