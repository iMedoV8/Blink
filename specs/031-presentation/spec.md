# Feature Specification: The team presentation deck

**Feature Branch**: `task/lead-presentation` · **Feature folder**: `specs/031-presentation` · **Created**: 2026-12-12 · **Status**: Draft

**Input**: "A presentation for the project with stunning animations and good visuals, in HTML with Three.js, split across four speakers (the team lead gives the introduction), with real statistics content for the doctor."

**The team lead's decisions, 2026-12-12** (from the planning interview, recorded before any code):
1. **Numbers are simulated and say so.** The study has not run yet. Every number in the deck is computed by R from the simulated study in `data/demo/` and carries the stamp "Simulated: shows the method, not a result". When real results exist, one export command replaces them.
2. **Speakers, about 15 minutes, in the arc Brain → Eyes → Voice → Trial.** Ahmed (team lead) gives the introduction and then the model (about 4.5 min). Ammar covers the measurements (about 3 min) and Yasmine the live app (about 3 min). Omar covers fair testing and the hypotheses (about 4 min, including the Challenge). Ahmed closes (about 0.5 min).
3. **Intuition first, few formulas.** A formula appears only as a small caption; the full formulas are on a backup slide.
4. **The Challenge is the one live moment.** The doctor acts out behaviours in front of Blink Live, and the deck shows Blink Lab's Challenge panel, computed by R. If the panel does not answer within 4 seconds, a labelled replay plays. Every other demo moment is a replay inside the deck.
5. **The look (chosen 12 Dec from the sampler, after three rounds): Night Recording light, the lit face, the open frame** ([DESIGN.md](../../DESIGN.md), "The presentation deck"). Motion must be outstanding and carry meaning (the team lead's words: "mind-blowing, we want to impress everyone"). The sampler:  Three directions (Night Recording, Cinematic Aurora, Lab Paper), each in light and dark, are drawn on the title and the mixture slide. The team picks one before the slides are built (RULES §8).
6. **Format:** one offline HTML deck (GSAP and Three.js, shipped in the folder) plus a one-page-per-slide PDF backup. No PowerPoint.
7. **Who builds:** Claude does the design, the choreography, the 3-D set pieces and the review. Codex builds the engine, the export and the flat chart slides to Claude's spec. Gemini (Antigravity) writes the research brief with sources.

## In short

An animated deck the team presents from one laptop with Wi-Fi off. It follows one number, a driver's personal eye-openness cut-off: it is born in R, travels in `params_vN.json` to Python, becomes one event, and is finally judged by the doctor. Done means the whole talk can be given twice in a row from the deck alone in 14–16 minutes, with the live Challenge as the climax.

## User Scenarios & Testing *(mandatory)*

### Story 1: give the whole talk from the deck (P1)
The presenter opens `presentation/index.html` offline and steps through 19 slides with one key, in beats. The six backup slides are reached from the overview.

**Independent test**: a full run-through on the demo laptop with Wi-Fi off; all slides play; 14–16 minutes.

1. **Given** the deck is open, **When** the presenter presses next, **Then** the next beat plays; at the end of a slide the next slide opens; back returns.
2. **Given** a speaker change, **When** the next act opens, **Then** the blink transition shows the new speaker's name.

### Story 2: every number comes from R, and is labelled (P1)
**Independent test**: `Rscript presentation/tools/export_numbers.R` rebuilds `presentation/data/numbers.js`. A test fails if a slide shows a number that is not in `numbers.js`, or if the simulated stamp is missing.

1. **Given** the data is simulated, **Then** every slide showing a number carries the simulated stamp.
2. **Given** a value R cannot produce, **Then** the slide says "not measured yet", never a guessed number.

### Story 3: the live Challenge (P2)
**Independent test**: open slide 18 with Blink Lab running, then with it stopped.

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
| CHALLENGE | [docs/requirements.md](../../docs/requirements.md) | Slide 18 shows Blink Lab's live score; fallback replay test |
| SIMULATOR | [docs/requirements.md](../../docs/requirements.md) | Every number comes from the simulated study through `export_numbers.R` and is labelled |
| SAFETY | [docs/requirements.md](../../docs/requirements.md) | The close slide states the limits; nothing claims a safety device |

**Decisions relied on**: D-002 (every statistic in R: the deck computes none; it only draws R's output), D-009 (simplest honest form), D-011 (the model and cut-offs shown are the ones Blink uses), D-019 (the outside data named on the backup slide).

**Plan phase**: 7, Challenge and demo ([PROJECT_PLAN.md §11](../../docs/PROJECT_PLAN.md)). The exit evidence is "Two full dry runs done".

### Rules of RULES.md §3 touched
- **Python measures, R decides; every statistic in R:** `numbers.js` is written only by R; the test checks that no slide hard-codes a number.
- **Report honestly:** every number is labelled simulated, with its denominator and number of people.
- **No video, no names, no real participant data:** faces are MediaPipe's canonical face mesh (Apache-2.0) or drawn avatars; the live Challenge stores no video (Blink never does).
- **Nothing claims a safety device:** the close slide says so.

Speed targets: none affected (the deck is separate from Blink Live).

### Gaps found
- `docs/PROJECT_PLAN.md` §13 plans a 10-minute live demo. Decision 4 makes the deck the default and the Challenge the only live part; §13 is updated in this PR.

## Success Criteria *(mandatory)*

- **SC-001** Two run-throughs in a row from the deck alone, Wi-Fi off, each 14–16 minutes, no stalls, no console errors, zero network requests.
- **SC-002** Every number shown is in `numbers.js`, made by R, and stamped simulated (export test).
- **SC-003** Every slide reads from the back of the room in normal or bright-room mode.
- **SC-004** The PDF has one page per slide; the deck runs on a second laptop.
- **SC-005** `make check` and `make security` pass.

## Assumptions
- The demo laptop runs Chrome; the projector is 16:9 or 16:10.
- The talk date is not fixed; the build order (title and blink transition, mixture, fair testing, feature cloud, then the flat slides) is also the cut order.
- Blink Lab runs on the same laptop for the Challenge.

## Out of scope
Running the study, real results (the export refreshes them later), PowerPoint, and changes to Blink Live or Blink Lab.
