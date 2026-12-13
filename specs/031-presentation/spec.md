# Feature Specification: The team presentation deck

**Feature Branch**: `task/lead-presentation` · **Feature folder**: `specs/031-presentation` · **Created**: 2026-12-12 · **Status**: Draft

**Input**: "A presentation for the project with stunning animations and good visuals, in HTML with Three.js, split across four speakers (the team lead gives the introduction), with real statistics content for the doctor."

**The team lead's decisions, 2026-12-12** (from the planning interview, recorded before any code):
1. **Numbers are simulated and say so.** The study has not run yet. Every number in the deck is computed by R from the simulated study in `data/demo/` and carries the stamp "Simulated: shows the method, not a result". When real results exist, one export command replaces them.
2. **Speakers, about 15 minutes, in the arc Brain → Eyes → Alarm → Trial.** Ahmed (team lead) gives the introduction and then the model (about 4.5 min). Ammar covers the measurements (about 3 min) and Yasmine the live app (about 3 min). Omar covers fair testing and the hypotheses (about 4 min, including the Challenge). Ahmed closes (about 0.5 min).
3. **Intuition first, few formulas.** A formula appears only as a small caption; the full formulas are on a backup slide.
4. **The Challenge is the one live moment.** The doctor acts out behaviours in front of Blink Live, and the deck shows Blink Lab's Challenge panel, computed by R. If the panel does not answer within 4 seconds, a labelled replay plays. Every other demo moment is a replay inside the deck.
5. **The look (chosen 12 Dec from the sampler, after three rounds): Night Recording light, the lit face, the open frame** ([DESIGN.md](../../DESIGN.md), "The presentation deck"). Motion must be outstanding and carry meaning (the team lead's words: "mind-blowing, we want to impress everyone"). The sampler:  Three directions (Night Recording, Cinematic Aurora, Lab Paper), each in light and dark, are drawn on the title and the mixture slide. The team picks one before the slides are built (RULES §8).
6. **Format:** one offline HTML deck (GSAP and Three.js, shipped in the folder) plus a one-page-per-slide PDF backup. No PowerPoint.
7. **Who builds:** Claude does the design, the choreography, the 3-D set pieces and the review. Codex builds the engine, the export and the flat chart slides to Claude's spec. Gemini (Antigravity) writes the research brief with sources.

**The team lead's decisions, 2026-12-13** (after reviewing the built deck: "the info on some slides is not presented well"):
8. **Picture-first rework.** Each slide's idea must read from its picture alone: one takeaway headline, at most one short line under it, the rest in the speaker notes. Type floor on the 1600×900 stage (about 1.2× on a 1080p projector): labels 17 px or more, body 26 px, key numbers 44 px. No two text boxes may overlap at a slide's final frame (`presentation/tools/check_layout.js`). The engine, look, arc and speakers stay.
9. **Slide 17 splits into H1 and H2** (20 main slides). Slides 5 and 9 stay single slides, redesigned.
10. **H1 is shown as counts with their denominators.** Checked in R: the simulated study gives each person 18 seconds of Normal time, so one person's 4 false alarms read as 800 per hour. That is a tiny denominator, not a bug in `event_scores()`; the export now adds each person's Normal seconds and false-alarm counts, computed in R.
11. **Slide 2 states the problem with data, not a claim.** R compares each simulated person's open-eye frames with the commonly copied 0.25 cut-off (a counter-example, never a Blink setting) and with their own fitted cut-off.
12. **No "simulated" label on the slides (team lead, 13 Dec).** The per-slide stamp and the word are removed from what the audience sees. The numbers are still R's output from the simulated study in `data/demo/`, `numbers.js` still carries `simulated: true` and its label, and the speaker notes say so. Decision 13 later removed the close slide's limits list; the speaker notes keep the statement that the study has not run.
13. **Three more changes (team lead, 13 Dec).** A new slide 2 says what Blink is before the problem; the close is a goodbye ("Thank you", the line, the team) with the face, and no longer lists what we can and cannot claim; the params slide no longer deletes the file. The speakers say that the study has not run if asked (speaker notes).

**The team lead's decisions, 2026-12-13, later** (the deck was "so tech dense"; grilling with a recommended answer for each):
14. **Wide, then deep.** The talk first shows what Blink is and what the app looks like, then one map of how it works, then the deep dives. The deep dives are pruned rather than rebuilt; the Python/R boundary slide becomes the map's two rows.
15. **The parts are plain questions.** Part 0 "What is Blink?" (Ahmed), then 1 "How does Blink get to know you?" (Ahmed: set-up, model, rulebook file), 2 "What does Blink see?" (Ammar), 3 "When does Blink warn you?" (Yasmine), 4 "Can you trust Blink?" (Omar). Ahmed's model part follows the intro, because he presents both. This replaces decision 2's arc; the talk may run up to about 20 minutes (planned 16.5).
16. **Keep only the statistical names used everywhere,** each explained where it first appears with a plain line and a picture, its name as a small "statistician's name" chip: the personal cut-off (Gaussian mixture), EAR, the model's chances (multinomial logistic model), two cut-offs (hysteresis), leave-one-person-out and the bootstrap interval. Other names (softmax, Brier score, Wilcoxon, rmcorr) stay in the notes and backups.
17. **The app tour is drawn in the deck's style,** not screenshots (the screenshots carry "simulated" and "UNCALIBRATED" labels). Three slides: the set-up, the live window replaying one Drowsy episode from R's export, and Blink Lab's Black Box on R's replayed session.
18. **The map is shown once, in Part 0, as the overview of the talk** (team lead, 13 Dec: "we don't need to repeat it between every part"). It is built in four clicks, 1 → 2 → 3 → 4: each lights one part's boxes, its question and a pill with the presenter's name. The bottom row is R, the statistical engine, drawn as a chip with R inside; the Decision box sits in R's row (team lead: "the decision must be in R, not in Python"), fed by R's rulebook file. The measurements dip down into it and the chance comes back up to the warning. The notes say plainly that the app runs R's rules live from the rulebook file; R itself is not running in the car. The blink card between speakers shows the part's question.
20. **The Challenge slide speaks plainly (team lead, 13 Dec: "I don't understand this slide").** It shows the score ("7 of 8 right so far"), one sentence ("Blink is right somewhere between 47 % and 100 % of the time"), one 95 % range bar and the curve. The words exact, Bayesian, Clopper–Pearson and Beta move to the notes and the formulas backup.
19. **Calibration, H1 and H2 share one "honest checks" slide,** in three panels. "Ten frames become one row" moves to the backups.
21. **A summary replaces the Challenge in the talk (team lead, 13 Dec: "I don't like this slide").** Slide 21 is "Four questions, four answers" (Ahmed): four cards, one per click, each with its presenter, the question, one number from R and one line, then the closing rule ("the app measures; R decides every rule and checks it"). The Challenge slide stays as an optional backup, reached from the overview, for the live demo if the doctor asks. This supersedes decision 4.
22. **Yasmine and Ammar swap parts (team lead, 13 Dec).** Yasmine explains Part 2, "What does Blink see?"; Ammar explains Part 3, "When does Blink warn you?".

## In short

An animated deck the team presents from one laptop with Wi-Fi off. It follows one number, a driver's personal eye-openness cut-off: it is born in R, travels in `params_vN.json` to Python, becomes one event, and is finally judged by the doctor. Done means the whole talk can be given twice in a row from the deck alone in 14–20 minutes (decision 15), ending on a four-answer summary (decision 21).

## User Scenarios & Testing *(mandatory)*

### Story 1: give the whole talk from the deck (P1)
The presenter opens `presentation/index.html` offline and steps through 22 slides with one key, in beats. The eight backup slides are reached from the overview.

**Independent test**: a full run-through on the demo laptop with Wi-Fi off; all slides play; 14–20 minutes.

1. **Given** the deck is open, **When** the presenter presses next, **Then** the next beat plays; at the end of a slide the next slide opens; back returns.
2. **Given** a speaker change, **When** the next act opens, **Then** the blink transition shows the new speaker's name.

### Story 2: every number comes from R, and is labelled (P1)
**Independent test**: `Rscript presentation/tools/export_numbers.R` rebuilds `presentation/data/numbers.js`. A test fails if a slide shows a number that is not in `numbers.js`, or if the simulated stamp is missing.

1. **Given** the data is simulated, **Then** `numbers.js` says so, and the speaker notes say so, including that the study has not run (decisions 12, 13).
2. **Given** a value R cannot produce, **Then** the slide says "not measured yet", never a guessed number.

### Story 3: the live Challenge, optional (P2)
**Independent test**: open the Challenge backup slide from the overview with Blink Lab running, then with it stopped.

1. **Given** Blink Lab does not answer within 4 seconds, **Then** the slide plays its labelled replay and says so quietly.

### Story 4: presenter tools and backups (P2)
A presenter window (notes, next slide, timer, speaker and time budget), notes, overview, fullscreen, replay, a bright-room switch, a print view and a PDF.

### Edge cases
- Projector at 1280×720: the 16:9 stage scales; nothing is cut off.
- Reduced motion: each slide shows its final frame.
- No WebGL or `?nogl`: each 3-D slide keeps a 2-D drawing.
- A slow laptop: the 3-D quality steps down; the deck never freezes.

## Requirements *(mandatory)*

### Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CHALLENGE | [docs/requirements.md](../../docs/requirements.md) | Slide 20 shows Blink Lab's live score; fallback replay test |
| SIMULATOR | [docs/requirements.md](../../docs/requirements.md) | Every number comes from the simulated study through `export_numbers.R` and is flagged simulated in `numbers.js` |
| SAFETY | [docs/requirements.md](../../docs/requirements.md) | Nothing on the slides claims a safety device |

**Decisions relied on**: D-002 (every statistic in R: the deck computes none; it only draws R's output), D-009 (simplest honest form), D-011 (the model and cut-offs shown are the ones Blink uses), D-019 (the outside data named on the backup slide).

**Plan phase**: 7, Challenge and demo ([PROJECT_PLAN.md §11](../../docs/PROJECT_PLAN.md)). The exit evidence is "Two full dry runs done".

### Rules of RULES.md §3 touched
- **Python measures, R decides; every statistic in R:** `numbers.js` is written only by R; the test checks that no slide hard-codes a number.
- **Report honestly:** every number shows its denominator and number of people; the speakers say the study has not run if asked (decisions 12, 13).
- **No video, no names, no real participant data:** faces are MediaPipe's canonical face mesh (Apache-2.0) or drawn avatars; the live Challenge stores no video (Blink never does).
- **Nothing claims a safety device:** no slide makes that claim.

Speed targets: none affected (the deck is separate from Blink Live).

### Gaps found
- `docs/PROJECT_PLAN.md` §13 plans a 10-minute live demo. Decision 4 makes the deck the default and the Challenge the only live part; §13 is updated in this PR.

## Success Criteria *(mandatory)*

- **SC-001** Two run-throughs in a row from the deck alone, Wi-Fi off, each 14–20 minutes, no stalls, no console errors, zero network requests.
- **SC-002** Every number shown is in `numbers.js`, made by R, and flagged simulated in the file (export test).
- **SC-003** Every slide reads from the back of the room in normal or bright-room mode.
- **SC-004** The PDF has one page per slide; the deck runs on a second laptop.
- **SC-005** `make check` and `make security` pass.

## Assumptions
- The demo laptop runs Chrome; the projector is 16:9 or 16:10.
- The talk date is not fixed; the build order (title and blink transition, mixture, fair testing, feature cloud, then the flat slides) is also the cut order.
- Blink Lab runs on the same laptop for the Challenge.

## Out of scope
Running the study, real results (the export refreshes them later), PowerPoint, and changes to Blink Live or Blink Lab.
