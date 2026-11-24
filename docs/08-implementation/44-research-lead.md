# Implementation Guide — Research & Reporting Lead

| | |
|---|---|
| Document ID | BLK-DOC-44 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, whole team |
| Related | [Start here](40-implementation-guide.md), [Statistics lead guide](43-statistics-lead.md), [Study Protocol](../05-research/27-study-protocol.md), [Ethics Pack](../05-research/30-ethics-pack.md), [Annotation Guidelines](../05-research/31-annotation-guidelines.md), [UI/UX Design](../04-design/24-ui-ux-design-specification.md), [Demo Plan](../07-delivery/38-demo-plan.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First version |

---

## What you own

You make sure the project is **done properly and shown well**:

- **The study:** ethics approval, consent, recruiting volunteers, running sessions, labelling what really happened.
- **The team's organisation:** the project board, the weekly meeting, the open questions.
- **Blink Lab**, the R Shiny dashboard: live view and every analysis on screen.
- **The paper, the trip reports and the website**, in Quarto, rebuilt from the data with one command.
- **The demo** and the final hand-in.

**Your folders:** `r/shiny/`, `r/quarto/`, `DESIGN.md`, and the documents in `docs/05-research/` and `docs/07-delivery/`.

**Read first (about 2 hours):**
1. [Start here](40-implementation-guide.md), sections 0–7.
2. [Study Protocol](../05-research/27-study-protocol.md) and [Ethics Pack](../05-research/30-ethics-pack.md): you run these.
3. [Project Plan §6–§7](../PROJECT_PLAN.md#6-the-study): the study and the screens.
4. [UI/UX Design Spec](../04-design/24-ui-ux-design-specification.md): the dashboard wireframes.
5. [Demo Plan](../07-delivery/38-demo-plan.md).

> ⚠️ **Your rules** ([RULES.md §3](../../RULES.md#3-statistical-integrity-and-participant-privacy)):
> - **No session before ethics approval** and written consent.
> - **No names** anywhere: participants are `P01`, `P02`… The list linking codes to names (if any) is on paper or in one encrypted file, never in the repository or the database.
> - **No video** unless that person consented in writing for that session; clips are kept outside the repository and deleted at the end.
> - **Seated and stationary only.** Blink is never described as a safety device.
> - **The dashboard and the paper compute no statistics of their own.** They display what `blinkstats` functions return, so every number on screen is tested code.

## Your phases at a glance

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Organisation and ethics | 1–6 | 1–2 | [ ] |
| 2 Blink Lab v1 on simulated data | 1–4 | 2–6 | [ ] |
| 3 Group T sessions | 1–3 | 6–8 | [ ] |
| 5 Pre-registration | 1 | 10–11 | [ ] |
| 6 Group E sessions | 1–3 | 11–13 | [ ] |
| 7 Outputs: dashboard, paper, website | 1–5 | 14–15 | [ ] |
| 8 Demo and close-out | 1–4 | 15–16 | [ ] |

---

## Phase 0 — Organisation and ethics

### Phase 0 · Step 1 — Set up your laptop

Do [Start here §3](40-implementation-guide.md#3-phase-0-for-everyone-set-up-your-laptop) completely. Then install the packages for your job in the RStudio console:

```r
install.packages(c("shiny", "bslib", "plotly", "DT", "DBI", "RSQLite", "dplyr", "ggplot2",
  "quarto", "rmarkdown", "knitr", "pkgload"))
```

- [ ] Setup done

### Phase 0 · Step 2 — The project board and the weekly meeting

1. On GitHub, open the repository → **Projects** → **New project** → **Board**. Name it "Blink".
2. Make four columns: **To do**, **Doing**, **Review**, **Done**.
3. Add one card per step from the four worker guides (title = step title, plus a link to it). Label each card with the owner's role and phase.
4. Agree a fixed weekly meeting time (30 minutes). Agenda: each person says done / doing / blocked; risks that changed; decisions needed. Write short notes in `docs/meetings/YYYY-MM-DD.md` ([Communication Plan](../02-planning/09-communication-plan.md)).

✅ **Done when** the board exists, every step has a card, and the first meeting is held.

- [ ] Board and meetings set up

### Phase 0 · Step 3 — Ask for ethics approval (do this in week 1)

This is the **slowest** thing in the project, and nothing with volunteers can start before it ([OQ-09](../00-open-questions.md)).

> 💡 **New idea: research ethics and a DPIA.** Recording people's faces is **biometric data**, which data-protection law treats as especially sensitive. Universities therefore review studies with human participants. A **DPIA** (data protection impact assessment) is a document that lists what personal data we collect, why, the risks, and how we reduce them. Ours is drafted in the [Ethics Pack](../05-research/30-ethics-pack.md).

1. Email the course instructor: describe the study in three sentences, attach the Ethics Pack, and ask which ethics route applies to a student project with volunteers.
2. Follow that route. Fill in the university's forms using the Ethics Pack.
3. Record the answer and the date in the Ethics Pack and close OQ-09 with a decision in [decisions.md](../decisions.md).

✅ **Done when** the request is sent (week 1). Approval itself may take weeks: track it at every meeting.

- [ ] Ethics request sent
- [ ] Ethics approval received (date: ________)

### Phase 0 · Step 4 — Finalise the participant materials

From the [Ethics Pack](../05-research/30-ethics-pack.md), finalise: the information sheet, the consent form (with a separate, optional box for video clips), the debrief text, and the session risk assessment. Decide the language with the team ([OQ-11](../00-open-questions.md)).

✅ **Done when** the instructor (or ethics office) has seen the final versions.

- [ ] Materials final

### Phase 0 · Step 5 — Recruitment plan and props

1. Recruitment: where you will ask (classmates, other courses), who is eligible ([Study Protocol](../05-research/27-study-protocol.md) inclusion and exclusion), how many for Group T (about 6) and Group E (set by the power analysis, about 10–12).
2. Props: a phone, a cup, a water bottle, simple dry snacks, plain glasses, a desk lamp for "dim", tape to mark positions.
3. The boring-drive video: decide its source ([OQ-08](../00-open-questions.md)).

> ⚠️ **Group T and Group E are different people** (rule 4). Keep one list of codes with their group, and never reuse a person.

- [ ] Recruitment plan and props ready

### Phase 0 · Step 6 — Lead the document review

Go through the [open questions](../00-open-questions.md) with the team, one meeting at a time. For each: read the recommendation, decide, write the decision in [decisions.md](../decisions.md) with the next `D-` number, and mark the question closed. Ask each owner to review their documents and change their status from *Draft* to *Reviewed*.

✅ **Done when** every open question that blocks Phase 1 or 2 has a decision (at least OQ-03, OQ-04, OQ-17, OQ-19, OQ-20).

- [ ] Blocking open questions decided

---

## Phase 2 — Blink Lab v1 on simulated data

You build the dashboard **before** real data exist, on the simulated database from the Statistics lead (`data/sim.sqlite`, made by `write_sim_db()`).

> 💡 **New idea: Shiny.** An R package that turns R code into an interactive web page, with no web programming. You describe the page (the **UI**: tabs, boxes, plots) and what to compute (the **server**). When an input changes, Shiny recomputes only what depends on it.

> 💡 **New idea: reactivity.** In Shiny, outputs automatically update when what they depend on changes, like spreadsheet cells. `reactivePoll` checks the database every second and, only when new rows have arrived, re-reads them; everything that uses that data then updates by itself.

### Phase 2 · Step 1 — Design first

**Builds:** DASHBOARD · **About:** 2 days

Design comes before code ([RULES.md §8](../../RULES.md#8-design)). Start from the wireframes in the [UI/UX Design Spec](../04-design/24-ui-ux-design-specification.md). The first design task writes `DESIGN.md` (colours, fonts, spacing, how warnings look) for **both** Blink Live and Blink Lab, so they look like one product. Show the team still images of the Live and Sessions tabs and get agreement before writing code.

✅ **Done when** `DESIGN.md` is merged and the stills are approved by the team.

🤝 **Hand-off:** the App lead uses `DESIGN.md` for the live window.

- [ ] Design approved

### Phase 2 · Step 2 — The Shiny app skeleton

**Branch:** `task/research-shiny-skeleton` · **Builds:** DASHBOARD · **About:** 1–2 days

```
r/shiny/
  app.R               # starts the app: loads blinkstats, builds the tabs
  modules/
    live.R            # one file per tab (a Shiny "module")
    sessions.R
```

> 💡 **New idea: a Shiny module.** A tab packaged as a small, separate piece (its own UI function and server function), so seven tabs do not become one giant file.

**Starter code:**

```r
# r/shiny/app.R — run from the project folder with: Rscript -e 'shiny::runApp("r/shiny")'
library(shiny)
library(bslib)
pkgload::load_all("r/blinkstats")                         # our functions, without installing
db_path <- Sys.getenv("BLINK_DB", "data/sim.sqlite")      # real DB later: BLINK_DB=data/blink.sqlite

ui <- page_navbar(
  title = "Blink Lab",
  nav_panel("Live", live_ui("live")),
  nav_panel("Sessions", sessions_ui("sessions"))
)

server <- function(input, output, session) {
  live_server("live", db_path)
  sessions_server("sessions", db_path)
}

shinyApp(ui, server)
```

**Task description:**

```text
Build the Blink Lab skeleton in r/shiny for DASHBOARD, following Phase 2 Step 2
of docs/08-implementation/44-research-lead.md and the approved DESIGN.md: app.R with bslib
page_navbar, modules/live.R and modules/sessions.R as empty modules, the database path from the
BLINK_DB environment variable, read-only access through blinkstats::blink_connect(). No
statistics computed in the app. Use shiny::testServer for a module test.
```

✅ **Done when** `Rscript -e 'shiny::runApp("r/shiny")'` opens the app with two empty tabs.

- [ ] Step 2 merged

### Phase 2 · Step 3 — The Live tab

**Branch:** `task/research-shiny-live` · **Builds:** DASHBOARD, SPEED-DASHBOARD · **About:** 2–3 days

Shows the current state, the six probabilities, recent events and whether a warning is on, updating every second.

```r
# inside live_server(): re-read only when a new observation row exists
latest <- reactivePoll(
  intervalMillis = 1000, session = session,
  checkFunc = function() {                        # cheap: just the newest row number
    con <- blink_connect(db_path); on.exit(DBI::dbDisconnect(con))
    DBI::dbGetQuery(con, "SELECT MAX(observation_id) AS id FROM observations")$id
  },
  valueFunc = function() {                        # only runs when checkFunc's answer changed
    con <- blink_connect(db_path); on.exit(DBI::dbDisconnect(con))
    DBI::dbGetQuery(con, "SELECT * FROM observations ORDER BY observation_id DESC LIMIT 600")
  }
)
output$state <- renderText(latest()$primary_state[1])
```

To test it "live" without the Python app, ask the Statistics lead for a small script that appends simulated rows to `data/sim.sqlite` every 100 ms.

✅ **Done when** the tab updates within 1 second of a new row (`SPEED-DASHBOARD`): measure it and put the number in the pull request with screenshots.

- [ ] Step 3 merged

### Phase 2 · Step 4 — The Sessions tab

**Branch:** `task/research-shiny-sessions` · **Builds:** DASHBOARD, ANALYSIS · **Needs:** Statistics lead P2 Steps 3–9 · **About:** 3 days

Every analysis the brief asks for, with filters (session, participant, behaviour): frequencies and shares with intervals, episodes and durations, rates per valid hour, the minute-by-minute heat map, confidence per behaviour, the session comparison, and the accuracy table. **Each plot calls a `blinkstats` function**; the tab only arranges and draws.

✅ **Done when** every brief analysis appears on simulated data, screenshots are in the pull request, and a `testServer` test checks the tab calls the functions.

- [ ] Step 4 merged — **Phase 2 complete: dashboard v1 works on simulated data**

---

## Phase 3 — Group T sessions

Only after ethics approval.

### Phase 3 · Step 1 — The session-day checklist

Write `docs/05-research/session-checklist.md` from the [Study Protocol](../05-research/27-study-protocol.md): a one-page list to follow every time.

- **Before:** room and lighting ready, camera position taped, laptop charged, app on the frozen version, params file loaded, consent forms printed, props ready, participant code assigned.
- **During:** read the information script, sign consent, explain the right to stop at any time, set-up, trials, (for Group E: the boring drive, KSS, PVT), debrief.
- **After:** check the session saved, note any problem by session code (never by name), store the consent form safely, end the session in the app.

- [ ] Checklist merged

### Phase 3 · Step 2 — Run the Group T sessions

Run about 6 Group T sessions with the App and Vision leads. Each is shorter than Group E: set-up plus prompted trials of every behaviour, so the Statistics lead has labelled data to train on.

✅ **Done when** each session is in the database with its trials, and the consent forms are stored.

🤝 **Hand-off:** tell the Statistics lead each time a session is complete (by code).

- [ ] Group T sessions done (count: ___)

### Phase 3 · Step 3 — Practise labelling

> 💡 **New idea: ground truth and annotation.** To score Blink, we need to know what **really** happened in each trial: the **ground truth**. The prompt says "drink now", but the person may have been slow or done something else. Two team members (annotators) label each trial independently, following the [Annotation Guidelines](../05-research/31-annotation-guidelines.md); disagreements are settled by discussion (**adjudication**).

1. Read the Annotation Guidelines with the second annotator.
2. Both label the Group T trials independently using the App lead's annotation form.
3. Compare and discuss every disagreement; improve the guidelines where they were unclear.

✅ **Done when** both annotators have labelled the Group T trials and the guidelines are updated.

- [ ] Labelling practised

---

## Phase 5 — Pre-registration

### Phase 5 · Step 1 — Co-write and freeze the analysis plan

With the Statistics lead ([Statistics lead guide, Phase 5](43-statistics-lead.md#phase-5--power-analysis-and-pre-registration)): complete the [Statistical Analysis Plan](../05-research/28-statistical-analysis-plan.md), get a second review, merge it, and tag it **before** the first Group E session:

```bash
git switch main && git pull && git tag prereg-v1.0 && git push origin prereg-v1.0
```

> 💡 **New idea: why freeze before the data?** If we chose the analysis after seeing the results, we could (even without meaning to) pick the version that looks best. The tag proves the plan existed first. Anything decided later is labelled exploratory.

- [ ] `prereg-v1.0` tag pushed (date: ________)

---

## Phase 6 — Group E sessions

### Phase 6 · Step 1 — Recruit Group E

Recruit the number set by the power analysis. **Nobody from Group T.** Book about 55 minutes each, ideally after lunch (the fatigue block works better then).

- [ ] Group E recruited (count: ___)

### Phase 6 · Step 2 — Run the sessions

Follow the checklist exactly, every time. The app and params are frozen (`v0.9-study`): report problems, do not let anyone change code mid-study without a team decision.

> ⚠️ **If a participant feels unwell or wants to stop**, stop immediately, without asking why. Their data so far is kept only if they agree.

- [ ] Group E sessions done (count: ___)

### Phase 6 · Step 3 — Two-annotator labelling and agreement

Both annotators label every Group E trial independently, **without seeing Blink's predictions** (blind). Then adjudicate disagreements into `true_label`. The Statistics lead computes Cohen's κ.

✅ **Done when** every trial has `label_a`, `label_b` and `true_label`, and κ is computed.

- [ ] Labelling complete; κ = ____

---

## Phase 7 — Outputs: dashboard, paper, website

### Phase 7 · Step 1 — The remaining dashboard tabs

**Builds:** DASHBOARD, BLACK-BOX, CHALLENGE · Add the tabs from [Project Plan §7](../PROJECT_PLAN.md#7-the-screens): Black Box (replay of any event), Model Lab (ROC curves, confusion matrices, reliability chart, personal versus fixed), Fatigue Study, Simulator (sliders and the power curve), Challenge (live scoreboard and accuracy curve, from `challenge_update()`). Design each one (stills, team agreement) before coding it.

- [ ] Step 1 merged

### Phase 7 · Step 2 — The paper

**Branch:** `task/research-paper` · **Builds:** ANALYSIS, ACCURACY, SPEED-REPORT · **About:** 1–2 weeks with the Statistics lead

> 💡 **New idea: Quarto and reproducible documents.** A Quarto file (`.qmd`) mixes text with R code chunks. `quarto render` runs the code and puts the results (numbers, tables, figures) into the document. Change the data, render again, and every number updates. **Nothing is pasted by hand** (rule from [AGENTS.md](../../AGENTS.md)): that is what makes the results trustworthy.

**Starter code:**

````markdown
---
title: "Blink: every alert is a statistical decision"
format: pdf
execute:
  echo: false
---

```{r setup}
pkgload::load_all("../blinkstats")
d <- load_blink("../../data/blink.sqlite")
acc <- evaluate_trials(d$trials, d$predictions)
```

Blink classified `r nrow(d$trials)` trials from `r length(unique(d$sessions$participant_code))`
participants with an accuracy of `r round(100 * acc$accuracy)`%
(95% CI `r round(100 * acc$ci[1])`–`r round(100 * acc$ci[2])`%).
````

Structure: introduction, methods (from the documents), results (one section per hypothesis, from the Statistics lead's functions), limitations (honest: where it fails, CONDITIONS), conclusion. Render with `quarto render r/quarto/paper.qmd`.

✅ **Done when** the whole paper rebuilds from the database with one command, in under 5 minutes (`SPEED-REPORT`; time it).

- [ ] Paper renders

### Phase 7 · Step 3 — The trip report

A **parameterised** Quarto report: one PDF per session (states over time, events with their Black Box evidence, warnings, KSS and PVT if present).

```bash
quarto render r/quarto/trip_report.qmd -P session_id:S0007
```

> 💡 **New idea: a parameterised report.** One template, many reports: the `-P session_id:S0007` value is passed into the document, which then shows that session only.

- [ ] Trip report renders for any session

### Phase 7 · Step 4 — The project website

A Quarto website (`r/quarto/_quarto.yml`) linking the paper, an example trip report, screenshots of both apps, and the documentation. Keep the repository private unless the team decides otherwise; the website can be shared as a folder or a PDF.

- [ ] Website renders

### Phase 7 · Step 5 — The datasheet

Complete the datasheet half of the [Model Card and Datasheet](../05-research/32-model-card-and-datasheet.md): how the data were collected, who is in it (in aggregate), consent, what it must not be used for.

- [ ] Datasheet complete

---

## Phase 8 — Demo and close-out

### Phase 8 · Step 1 — The demo script

Turn the [Demo Plan](../07-delivery/38-demo-plan.md) into a minute-by-minute script with who says and does what, and the backup for each moment (replay mode if the camera fails, screenshots if the laptop fails).

- [ ] Script final

### Phase 8 · Step 2 — Two full rehearsals

Rehearse the whole 10 minutes twice, on the demo laptop, with Wi-Fi off, timing each part. Practise the likely examiner questions in the Demo Plan; every team member should be able to explain the boundary rule and one statistical method in their own words.

- [ ] Rehearsal 1
- [ ] Rehearsal 2

### Phase 8 · Step 3 — The Word documentation pack

```bash
make docs
```

This builds `docs/build/out/Blink-Documentation-Pack.docx` with every document and diagram (it needs Node.js and pandoc). Check the table of contents and that the diagrams appear.

- [ ] Word pack built and checked

### Phase 8 · Step 4 — Close-out

1. All final pull requests merged; tag `v1.0`.
2. Hand in the paper and the Word pack.
3. Delete identifiable material as the [Data Management Plan](../05-research/29-data-management-plan.md) says (video clips, the code–name list); record the date.
4. Write `docs/lessons-learned.md` with the team: what went well, what you would do differently.

- [ ] Project closed

Sources: [Mastering Shiny, Wickham](https://mastering-shiny.org/), [shiny::reactivePoll](https://shiny.posit.co/r/reference/shiny/latest/reactivepoll.html), [bslib](https://rstudio.github.io/bslib/), [Quarto: computations with R](https://quarto.org/docs/computations/r.html), [Quarto parameters](https://quarto.org/docs/computations/parameters.html), [Quarto websites](https://quarto.org/docs/websites/), [UK ICO guidance on biometric data](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/biometric-data-guidance-biometric-recognition/).
