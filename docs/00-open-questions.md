# Open Questions

| | |
|---|---|
| Document ID | BLK-DOC-00b |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [requirements.md](requirements.md), [decisions.md](decisions.md), [PROJECT_PLAN.md](PROJECT_PLAN.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | Questions found while writing the documentation suite |

---

Every gap or contradiction found while writing the documents is listed here instead of being decided silently (AGENTS.md). Each has a **recommended answer first**. When the team decides, record the decision in `decisions.md`, update the affected documents, and mark the question *Closed* with the D-number.

| ID | Question | Found in | Recommendation | Status |
|---|---|---|---|---|
| OQ-01 | **PVT lapse threshold.** `PROJECT_PLAN.md` §4 defines a lapse as a reaction time over 500 ms. The 3-minute brief PVT (PVT-B) validated by Basner, Mollicone & Dinges (2011) uses 355 ms; 500 ms belongs to the standard 10-minute PVT. | Literature review; plan §4 | Use the 3-minute PVT-B with a **355 ms** lapse threshold. Store raw reaction times only (the schema already does) and compute lapses in R, so the threshold is a parameter, not data. | Open |
| OQ-02 | **Fixed EAR comparator for H1.** The plan compares personal thresholds against a fixed EAR of 0.21. EAR values depend on the landmark model: published thresholds come from dlib's 68-point model; MediaPipe's 478-point mesh gives a different scale. | Plan §6; literature review | Derive the fixed comparator from **pooled Group T data** (one population threshold estimated in R), not a literature constant. H1 then compares "one threshold for everyone" with "one per person" fairly. | Open |
| OQ-03 | **Normal intervals in the brief's export.** The brief's example table includes a `Normal` row with `Alert = OFF`. Our `events` table only records risky episodes, so `brief_export` never outputs Normal rows. | Brief p.2; `schema.sql` | Extend `brief_export` to include **Normal intervals** (the gaps between risky events, with their own confidence), so the export matches the brief's example. | Open |
| OQ-04 | **Timestamp format in the export.** The brief shows time of day (`08:15:32`); we store ISO-8601 UTC. | Brief p.2; `schema.sql` | Keep UTC in the database. Export `Timestamp` as local time of day `HH:MM:SS` (the brief's format), and add an extra `Timestamp_UTC` column (the brief allows extra variables). | Open |
| OQ-05 | **Head_Pose categories.** The brief uses categories (`Forward`, `Down/Side`). How angles become categories is not defined, and fixed angle cut-offs would be hand-tuned numbers (D-002). | Brief p.2; D-002 | Category boundaries come from R: the personal forward-pose distribution from calibration, with the same χ² rule as distraction. R exports them in `params_vX.json`. | Open |
| OQ-06 | **How annotators see trials.** The plan says annotators label from "a numeric replay or a consented clip". Eating and drinking are hard to judge from numbers alone, and storing video conflicts with the privacy rules unless consented. | Plan §6; RULES §3 | Ground truth for staged trials comes from the **prompted trial window plus a live observer** (annotator A) who notes deviations in real time. A second annotator labels from short **consented clips stored offline** and deleted at project end. Without consent, the trial uses only annotator A, and κ is computed on the consented subset. | Open |
| OQ-07 | **KSS during the fatigue block.** Tapping a screen every 5 minutes may wake participants and bias the very fatigue we want to measure. | Plan §6 | The operator asks for the KSS **verbally** and records it; the participant keeps their eyes on the video. Note the possible alerting effect as a limitation. | Open |
| OQ-08 | **Source and licence of the monotonous drive video.** | Plan §6 | Record our own 25-minute highway video from a passenger seat (no faces, no number plates in focus), or use a video under a licence that allows this use. Record the source in the study protocol. | Open |
| OQ-09 | **Ethics approval route.** Webcam images of faces are biometric, special-category data in most data-protection laws. The university's ethics and data-protection process is unknown. | Ethics pack | Ask the course instructor which ethics route applies to student projects with human participants **before recruiting anyone**. Recruitment waits for that answer. `[TEAM TO FILL]` | Open |
| OQ-10 | **Team names and role assignment.** Four roles are defined (vision, app, statistics, research & reporting); who holds which is not recorded. | Charter, RACI | Fill in the RACI and the stakeholder register at the first team meeting. `[TEAM TO FILL]` | Open |
| OQ-11 | **Language of participant materials.** Information sheet, consent form, prompts and KSS wording: English only, or also Arabic or another language? | Ethics pack, study protocol | Use the language participants read best. If more than one, translate the validated KSS wording carefully and note it as a limitation. `[TEAM TO FILL]` | Open |
| OQ-12 | **The demo and study laptop.** Performance targets (NFR-PERF-01) depend on the hardware. | Feasibility, NFR | Name one laptop for the study and the demo, and measure FPS on it in the first spike. `[TEAM TO FILL]` | Open |
| OQ-13 | **Group sizes.** Group T ≈ 6 and Group E ≈ 10–12 are proposals; the final N comes from the simulation-based power analysis (phase 5). Recruitment capacity is unknown. | Plan §6; SAP | Run the power analysis first; if the needed N exceeds what the team can recruit, reduce the claims (H1 primary only) rather than run an underpowered study. | Open |
| OQ-14 | **Missing team structure for fewer than four people.** The plan says three people merge App and Vision. | Plan §12 | Keep the four roles in documents; with three people one person holds two roles. | Open |
| OQ-16 | **Which classifier is deployed in the app.** The plan compares multinomial logistic regression with a random forest. A logistic model exports cleanly to `params_vX.json` as coefficients, but a random forest does not: Python would need the full tree structure, or would have to call R per frame, which breaks D-001. | SRS F05.2, F06.2; ICD | **Deploy the multinomial logistic model** (interpretable, exportable). Report the random forest as a benchmark in the paper. Only if the forest is clearly better on LOPO-CV, export it as a tree list in a separate params section (more work). | Open |
| OQ-17 | **Schema v2.** Writing the database design found 13 gaps between `schema.sql` v1 and the SRS. Examples: blinks are too short for 10 Hz observations; state flags, PERCLOS, the calibration used and video consent are not stored; `brief_export` lacks Normal intervals. | [Database Design §5](04-design/20-database-design.md#5-gaps-between-schema-v1-and-the-srs-proposed-schema-v2) | Accept gaps G1–G13 as **schema v2**. Implement them as the first storage task, with a migration and tests, before any real session is recorded. | Open |
| OQ-18 | **Staged block size and session length.** The plan says 6 behaviours × 3 repetitions (18 trials) and ~45 minutes. Balancing both lighting levels and both camera angles *within* each participant (for H4) needs 4 blocks × 6 trials = 24 trials, making Group E sessions ~55 minutes. | [Study Protocol §6](05-research/27-study-protocol.md#6-staged-block); plan §6 | **Use 4 × 6 = 24 trials** with a Williams square for behaviour order and a 4×4 Latin square for conditions. It gives a cleaner H4 and balanced carry-over for 10 extra minutes. If sessions are too long, drop the PVT practice and shorten the fatigue block to 20 minutes rather than the conditions. | Open |
| OQ-15 | **Data retention period.** How long consent forms and anonymised data are kept after the project. | DMP | Delete identifiable material (consent forms aside) at the end of the course; keep consent forms as long as the university requires `[TEAM TO FILL]`; keep the anonymised analysis export for reproducibility. | Open |
