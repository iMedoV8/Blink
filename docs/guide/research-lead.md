# Build Guide — Research & Reporting Lead

You make sure the project is **done properly and shown well**: the study (ethics, volunteers, sessions), the team's organisation (board, meetings, open questions), **Blink Lab** (the Shiny dashboard), the **paper and session reports** (Quarto), and the **demo**.

**Your folders:** `r/shiny/`, `r/quarto/`, `DESIGN.md`, and [study.md](../study.md) and [team-plan.md](../team-plan.md).

**Read first (about an hour):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [study.md](../study.md); [design.md §7](../design.md#7-the-screens); [team-plan.md §8](../team-plan.md#8-the-demo-10-minutes).

> ⚠️ **Your rules:** no session before ethics approval and written consent; no names (codes only; the code–name list on paper); no video; seated only; never call Blink a safety device. The dashboard and paper **compute no statistics of their own**: they show what `blinkstats` functions return.

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Organisation and ethics | 1–3 | 1–2 | [ ] |
| 2 Dashboard on simulated data | 1–3 | 3–5 | [ ] |
| 3 Pilot | 1 | 6 | [ ] |
| 4 Freeze the analysis plan | 1 | 7 | [ ] |
| 5 Sessions | 1 | 7–9 | [ ] |
| 6 Results, paper, report | 1–3 | 10–11 | [ ] |
| 7 Demo and close-out | 1–2 | 12 | [ ] |

> 💡 **How to read the code blocks.** The first line names the file. `# r/shiny/app.R` means "create this file"; `# add to ...` means "add this at the end"; `# replace analysis_tab in r/shiny/app.R` means "replace the line that starts with `analysis_tab <-`"; `# add inside server (r/shiny/app.R)` means "add this inside the `server` function, above the line `}  # end of server`". The R and Shiny blocks with a file name were run and their tests pass; the Quarto templates were not rendered when this guide was written (Quarto was not installed on that laptop), so check them on yours.

---

## Phase 0 — Organisation and ethics

### Phase 0 · Step 1 — Set-up, board and meetings

1. Do [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day), then in RStudio:

   ```r
   install.packages(c("shiny", "bslib", "DBI", "RSQLite", "ggplot2", "quarto", "rmarkdown",
                      "knitr", "pkgload"))
   ```

2. On GitHub: repository → **Projects** → **New project** → Board "Blink", columns To do / Doing / Review / Done; one card per guide step, labelled with the owner. (Or from the terminal, after `gh auth refresh -s project`: `gh project create --owner iMedoV8 --title "Blink"`.)
3. A fixed 30-minute weekly meeting ([team-plan.md §3](../team-plan.md#3-how-we-work)), with the same agenda every time:

   ```text
   Blink weekly meeting — <date> — 30 minutes
   1. Board: what moved to Done, what is stuck (5 min)
   2. Each person: done / next / blocked (10 min)
   3. One open question from docs/00-open-questions.md: decide and record it (10 min)
   4. Who reviews which pull request this week (5 min)
   ```

> ☕ **In Java terms.** The board is the Jira or Trello board of a Spring team; one card per guide step is one ticket.

- [ ] Board and meetings set up

### Phase 0 · Step 2 — Ask for ethics approval (week 1)

The slowest thing in the project; no volunteer before it ([OQ-09](../00-open-questions.md)).

> 💡 **New idea: research ethics.** Face measurements are sensitive (biometric) personal data, so universities review studies with volunteers. Our study, information sheet, consent form and data handling are in [study.md](../study.md).

Email the course instructor (adapt the words; attach [study.md](../study.md)):

```text
Subject: Ethics process for our Advanced Statistics project (Blink)

Dear <instructor>,

Our team is building Blink, a webcam prototype that detects drowsiness and distraction for the
Advanced Statistics project. We would like to test it with 10-12 student volunteers: each sits at a
desk for about 35 minutes (no driving), acts short behaviours such as drinking or looking at a
phone, and watches a calm driving video. We store numbers only (eye openness, head angles), never
video, and identify people only by a code such as P07.

The full study description, information sheet and consent form are attached. Which ethics process
applies to us, and what should we send?

Kind regards,
<names>
```

Follow the process you are told. Record the answer as a decision and close OQ-09.

- [ ] Request sent (week 1)
- [ ] Approval received (date: ________)

### Phase 0 · Step 3 — Materials, recruitment, props

Finalise the information sheet and consent form ([study.md §6–7](../study.md#6-information-sheet-hand-to-each-volunteer)); decide the language ([OQ-11](../00-open-questions.md)) and the drive video ([OQ-08](../00-open-questions.md)); plan recruitment (10–12 people, not team members); collect props (phone, bottles, snack, side marker, desk lamp for dim light, tape). Lead the team through the [open questions](../00-open-questions.md), one meeting at a time. Each answer goes into [decisions.md](../decisions.md) with the next free number, in this shape:

```markdown
## D-0NN — Study language (closes OQ-11)

- **Date:** <date> · **Decided by:** the team, weekly meeting
- **Decision:** <what the team agreed, in one or two sentences>
- **Why:** <the reason, in one sentence>
```

Then move OQ-11 to the "Closed" part of `00-open-questions.md` with "Closed by D-0NN".

- [ ] Materials and recruitment ready

---

## Phase 2 — Dashboard on simulated data

You build Blink Lab **before** real data exist, on `data/sim.sqlite` from the Statistics lead (Statistics P2 Step 1; anyone can make it with `write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")`).

> 💡 **New idea: Shiny.** An R package that turns R code into an interactive web page. You describe the page (the **UI**: tabs, tables, plots) and what to compute (the **server**). When something changes, Shiny recomputes only what depends on it (**reactivity**), like spreadsheet cells.

> ☕ **In Java terms.** The UI is the template (like a Thymeleaf page) and the server is the controller, but both run in one R process and talk over a websocket, so the page updates without reloading. A **reactive** value is an observable: everything that read it is recomputed when it changes (the observer pattern, done for you). `output$state <- renderText(...)` binds a page element to code, a bit like a model attribute that refreshes itself.

### Phase 2 · Step 1 — Design first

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

### Phase 2 · Step 2 — The app and the Live tab

**Branch:** `task/research-shiny-live` · **Builds:** DASHBOARD · **About:** 2–3 days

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
Build r/shiny/app.R for DASHBOARD (TEST-DASHBOARD-1) as in Phase 2 Step 2 of
docs/guide/research-lead.md: bslib page_navbar with Live, Analysis and Results tabs; the Live tab
polls the database every second with reactivePoll (path from BLINK_DB) and shows the current state,
the six probabilities, the latest rows and the warning level, following DESIGN.md. No statistics
computed in the app. A shiny::testServer test for the Live tab on a simulated database.
```

✅ **Done when** the test passes and the Live tab updates within about a second of a new row; screenshots in the pull request.

- [ ] Step 2 merged

### Phase 2 · Step 3 — The Analysis tab and the Black Box

**Branch:** `task/research-shiny-analysis` · **Builds:** DASHBOARD, ANALYSIS, BLACK-BOX · **Needs:** Statistics lead P2 Step 2 · **About:** 3 days

Every analysis from the Statistics lead's functions, with a session filter, and the **Black Box**: pick an event to see its chart (eye openness, head angles and probabilities, 10 seconds either side, the event shaded). The chart is a function in `blinkstats`, so the session report (Phase 6) draws exactly the same picture.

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

- [ ] Step 3 merged

---

## Phase 3 — Pilot

### Phase 3 · Step 1 — Two pilot sessions

With the App and Vision leads, two team members each do a full session following [study.md §2 and §5](../study.md#2-the-session-35-minutes-seated-no-driving): set-up, 24 trials, a short drive with ratings. Check everything is saved, fix the checklist, and note timing problems. Pilot data are not study data. A check to run after each session:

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

For a 35-minute session expect about 21,000 observations, 24 trials and 4 ratings (at 0, 5, 10 and 15 minutes of the drive).

- [ ] Pilot done; checklist updated

---

## Phase 4 — Freeze the analysis plan

### Phase 4 · Step 1 — Tag `prereg-v1.0`

With the Statistics lead: [statistics.md](../statistics.md) is complete (including the precision table) and reviewed by a teammate. Then, **before the first volunteer**:

```bash
git switch main && git pull && git tag prereg-v1.0 && git push origin prereg-v1.0
```

Anyone can later check the plan came first: `git log -1 --format=%ci prereg-v1.0` prints the tag's date, which must be before the first session's date.

> 💡 **New idea: why freeze first?** If we chose the analysis after seeing results, we could pick the version that looks best without meaning to. The tag proves the plan came first.

- [ ] Tag pushed (date: ________)

---

## Phase 5 — Sessions

### Phase 5 · Step 1 — Recruit and run the sessions

Recruit 10–12 volunteers (not team members). For each, follow the checklist in [study.md §5](../study.md#5-session-day-checklist) exactly. The app and params are frozen: report problems, change nothing without a team decision. Keep a paper log per session (**no names**; the code–name list stays on paper, locked away):

```text
Session S______ · Participant P__ · Date ________ · Operator initials ___
Lighting order: bright -> dim / dim -> bright        Glasses: yes / no
Set-up result shown by the app: accepted / insufficient / error
Problems (time on the app's clock, what happened):
Trials flagged with X (number and reason):
check_session(): observations ______ trials ___ ratings ___
```

> ⚠️ If a volunteer feels unwell or wants to stop, stop immediately without asking why.

- [ ] Sessions done (count: ___); flagged trials noted

---

## Phase 6 — Results, paper, report

### Phase 6 · Step 1 — The Results tab

**Builds:** DASHBOARD, ACCURACY, CONFIDENCE, FATIGUE-STUDY, CHALLENGE · The Statistics lead's `make_results.R` saves every result to `data/results.rds`; the tab only reads it. The Challenge score updates live from the `challenge` table.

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
    validate(need(file.exists(path), "No results yet: the Statistics lead runs make_results.R"))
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

- [ ] Step 1 merged

### Phase 6 · Step 2 — The paper

**Branch:** `task/research-paper` · **Builds:** ANALYSIS, ACCURACY · **About:** 1–2 weeks with the Statistics lead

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

Sections: introduction; methods (from [design.md](../design.md) and [statistics.md](../statistics.md)); results (one section per analysis and hypothesis); limitations, honestly (where it fails; [statistics.md §11](../statistics.md#11-limits-we-will-state)); conclusion. Render with:

```bash
quarto render r/quarto/paper.qmd
```

> ☕ **In Java terms.** A Quarto file is like a Thymeleaf or JSP template, but it is filled in once at build time instead of on every request: `` `r round(100 * x)` `` is `${...}` in a template.

✅ **Done when** the whole paper rebuilds from the database with one command.

- [ ] Paper renders

### Phase 6 · Step 3 — The session report (one click)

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

## Phase 7 — Demo and close-out

### Phase 7 · Step 1 — Script and rehearsals

Turn [team-plan.md §8](../team-plan.md#8-the-demo-10-minutes) into a minute-by-minute script with a backup for each part, for example:

```text
Min  Who     What                                          If it fails
0-1  Lead    The question and the one-line answer          -
1-4  App     Live: set-up, then drink, phone, look away    Replay mode (App P7 Step 2)
4-6  Stats   Accuracy with its interval, reliability       Screenshot in the slides
6-8  All     Professor Challenge: 5 tries, curve narrows   Run it on replay
8-10 Lead    Limits, then questions                        -
```

Rehearse the whole demo **twice** on the demo laptop with Wi-Fi off. Everyone practises the likely questions.

- [ ] Rehearsal 1
- [ ] Rehearsal 2

### Phase 7 · Step 2 — Hand-in and close-out

1. Build and check the Word documentation pack:

   ```bash
   make docs
   ```

   (It writes `docs/build/out/Blink-Documentation-Pack.docx`.)
2. Final pull requests merged; tag the hand-in version:

   ```bash
   git switch main && git pull && git tag v1.0 && git push origin v1.0
   ```

3. Delete identifiable material as in [study.md §9](../study.md#9-data-handling-privacy) (the paper code–name list, and the database if the retention period says so); note the date.
4. Write `docs/lessons-learned.md` together.

- [ ] Project closed

Sources: [Mastering Shiny](https://mastering-shiny.org/), [reactivePoll](https://shiny.posit.co/r/reference/shiny/latest/reactivepoll.html), [testServer](https://shiny.posit.co/r/reference/shiny/latest/testserver.html), [bslib](https://rstudio.github.io/bslib/), [Quarto with R](https://quarto.org/docs/computations/r.html), [Quarto parameters](https://quarto.org/docs/computations/parameters.html), [Quarto Typst](https://quarto.org/docs/output-formats/typst.html).
