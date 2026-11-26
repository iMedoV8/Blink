# Open questions

Questions only the team can answer. Each has a **recommended answer first**. When the team decides, add the decision to [decisions.md](decisions.md) with the next `D-` number, update the affected documents, and move the question to "Closed" below.

## Still open

| ID | Question | Recommendation | Status |
|---|---|---|---|
| OQ-03 | **Normal rows in the brief's export.** The brief's example table includes a `Normal` row with `Alert = OFF`; our `events` table only records risky episodes. | Add the **Normal intervals** (the gaps between risky events) to the export, so it matches the brief's example. | Open |
| OQ-04 | **Timestamp format in the export.** The brief shows time of day (`08:15:32`); we store UTC. | Keep UTC in the database. Export `Timestamp` as local time `HH:MM:SS` (the brief's format) plus an extra `Timestamp_UTC` column. | Open |
| OQ-08 | **The boring-drive video.** Where does the 15-minute motorway video come from? | Download a free stock clip filmed from the driver's seat ([Pexels](https://www.pexels.com/license/), [Mixkit](https://mixkit.co/free-stock-video/car-driving/) or [Coverr](https://coverr.co/stock-video-footage/driving); check the clip's licence), or record our own from a passenger seat (no faces, no number plates in focus). Write the source in [study.md](study.md). | Open |
| OQ-10 | **Who holds which role.** | Fill in the four roles in [team-plan.md](team-plan.md) at the first meeting. `[TEAM TO FILL]` | Open |
| OQ-11 | **Language of participant materials.** | Use the language participants read best; translate the KSS wording carefully if needed. `[TEAM TO FILL]` | Open |
| OQ-12 | **The demo and study laptop.** The speed targets depend on it. | Choose one laptop for the study and the demo; measure FPS on it in the first week. `[TEAM TO FILL]` | Open |
| OQ-23 | **Outside driver datasets.** Do we use public datasets (UTA-RLDD, DMD, Open Images) on top of our own study? The list and their licences are in [design.md §11](design.md#11-ready-made-models-and-outside-datasets). | Proposed **D-019**: keep the vision models as they are and train and test the main model only on our own volunteers. Use UTA-RLDD (and DMD if its form is approved) as an **outside check**, written into [statistics.md](statistics.md) before `prereg-v1.0` or else labelled exploratory. Fine-tune YOLO on Open Images or Roboflow data only if the pilot shows it misses phones, cups or food. Downloads stay outside the repository. Decide before the tag. | Open |

## Closed

| ID | Question | Closed by |
|---|---|---|
| OQ-01 | Reaction-test lapse threshold | D-010 (no reaction test) |
| OQ-02 | Fixed eye-openness comparator for H1 | D-011 (population values from pooled data) |
| OQ-05 | Head-pose categories for the export | D-011 (z-score cut-offs from R; see [design.md](design.md)) |
| OQ-06 | How trials are labelled | D-010 (prompt window plus operator flag) |
| OQ-07 | Sleepiness ratings during the drive | D-010 (asked out loud) |
| OQ-09 | Ethics route | D-016 (no ethics request) |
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
