# Open questions

Questions only the team can answer. Each has a **recommended answer first**. When the team decides, add the decision to [decisions.md](decisions.md) with the next `D-` number, update the affected documents, and move the question to "Closed" below.

## Still open

| ID | Question | Recommendation | Status |
|---|---|---|---|
| OQ-12 | **The demo and study laptop.** The speed targets depend on it. | Choose one laptop for the study and the demo; measure FPS on it in the first week. `[TEAM TO FILL]` | Open |
| OQ-24 | **The look of every screen.** Do we build Blink Live, Blink Lab and the reports exactly as drawn in [DESIGN.md](../DESIGN.md) and [design/README.md](../design/README.md)? | Agree it as the next free **D-** number: the "Sleep lab" look; Blink Live dark with the full-camera layout (C); Blink Lab light with a left navigation column (layout 2); square corners, no cards or shadows; the CRITICAL band fades at 0.8 Hz and never flashes. After that, a change to the look is a team decision with before-and-after stills. | Open |
| OQ-25 | **Can the volunteer see the warnings?** The volunteer may see the Live window, warnings included, during the 15-minute boring drive. A warning could wake them and bias H2. | Record for each session whether the screen faced the volunteer (a `sessions` column, App lead), and report H2 with and without those sessions as an exploratory check; or turn the screen away during the drive. Decide before `prereg-v1.0`. | Open |
| OQ-26 | **How long is the personal set-up?** Ten documents call it "the 30-second set-up" (requirements CALIBRATION, D-010, D-011, study.md), but `settings.yml` sets 10 s forward + 10 s blink + 3 s eyes closed = 23 s, and the app follows `settings.yml` (`timing.setup_ms`). | Keep 23 s and say "about 25-second set-up" in the documents; or lengthen the blink step to 17 s so it is 30 s (more open-eye data for the mixture). The code needs no change either way. Decide before `prereg-v1.0`. | Open |
| OQ-27 | **Where does SPEED-ALERT stop the clock?** requirements.md: "from the moment the evidence crosses the cut-off to the warning on screen". | Start when the event rule is met (probability ≥ `enter_prob` for `min_event_ms`) and stop at the first, quiet **INFO** banner (SCREEN-WARNING: "the banner appears and escalates calmly"; still live-02). The rule's durations are decisions, not delay. `make perf` prints the bound `step_ms + 1000 / observation_hz + p95 + one screen refresh` (about 650 ms with `params_v0`). See [testing.md §4](testing.md#4-speed-checks). | Open |
| OQ-28 | **The outside test's "Drowsy recall" ([statistics.md §11](statistics.md#11-the-outside-test-uta-rldd)).** The old wording ("the recall at the share our own study's cut-offs give") could be read two ways. | The share of drowsy UTA-RLDD videos in which the deployed event rule opens at least one Drowsy event, reported next to the same share on alert videos (already written into §11 and `outside_test()`). Confirm before `prereg-v1.0`. | Open |

## Closed

| ID | Question | Closed by |
|---|---|---|
| OQ-01 | Reaction-test lapse threshold | D-010 (no reaction test) |
| OQ-02 | Fixed eye-openness comparator for H1 | D-011 (population values from pooled data) |
| OQ-03 | Normal rows in the brief's export | D-022 (Normal intervals added, `Alert = OFF`) |
| OQ-04 | Timestamp format in the export | D-022 (local `HH:MM:SS` plus `Timestamp_UTC`) |
| OQ-05 | Head-pose categories for the export | D-011 (z-score cut-offs from R; see [design.md](design.md)) |
| OQ-06 | How trials are labelled | D-010 (prompt window plus operator flag) |
| OQ-07 | Sleepiness ratings during the drive | D-010 (asked out loud) |
| OQ-08 | The boring-drive video | D-021 (a long online driving video, licence checked; our own recording only if none fits) |
| OQ-09 | Ethics route | D-016 (no ethics request) |
| OQ-10 | Who holds which role | Settled at the kickoff (`team-kickoff.md`); each person writes their name in [team-plan.md](team-plan.md) §1 in their practice pull request |
| OQ-11 | Language of participant materials | D-021 (English) |
| OQ-13 | Number of volunteers | D-010 (about 10–12; CI-width simulation in [statistics.md](statistics.md)) |
| OQ-14 | A team of three | [team-plan.md](team-plan.md) (one person holds Vision and App) |
| OQ-15 | How long data is kept after the project | D-017 (deleted at the end of the course; no retention rules) |
| OQ-16 | Which classifier the app uses | D-011 (multinomial logistic only) |
| OQ-17 | Schema v2 | D-009 (simpler schema instead) |
| OQ-18 | Number of acted trials | D-010 (24 trials) |
| OQ-19 | Numbers for the first, uncalibrated rules | D-011 (`params_v0` from simulated data) |
| OQ-20 | Sound library | D-012 (`QSoundEffect`) |
| OQ-21 | Python version and OpenCV packages | D-001, D-012 |
| OQ-22 | Spec-kit for team members without AI | D-014 |
| OQ-23 | Outside driver datasets | D-019 (DMD in training, UTA-RLDD as the outside test) |
