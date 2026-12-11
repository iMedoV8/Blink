# Discussion polish: correct statistics, finished screens, blink rate

**Branch** `task/lead-discussion-polish` · **Created** 2026-12-11 · Decisions [D-026 to D-030](../../docs/decisions.md)

One spec for the whole polish branch, a one-time exception (D-030). The study stays unrun: every number on screen comes from simulated data or the lead's own demo sessions, and says so.

## User scenarios and testing

**A. Statistics (r/blinkstats)**
- An examiner opens the lighting comparison. Each person's dim-light event rate is compared with their own bright-light rate, block by block (D-028). Session starting light is never used as "the lighting".
- `params_v1.json` says `calibrated: true` only after the reliability check in `statistics.md` passes. Simulated data never counts as calibrated.
- Event rates and time shares come from study sessions only, without set-up frames. A behaviour with no events shows the rate 0 with its exact interval; it is not left out.
- The simulator produces overlapping, noisy people. Accuracy on simulated data is realistic (not 1.00), and the known truth stays available to the tests.
- Blink rate is the eleventh feature (D-029). R uses it in the model and the Drowsy rule and exports it.
- `make demo` builds the simulated database, params v1 and results, so every Blink Lab tab is full and labelled "Example data".

**B. Blink Live logic (python_app)**
- The banner names the open event's behaviour (for example "WARNING: Drowsy"), even when the face is lost.
- The video keeps moving while R fits the personal set-up.
- Camera lost, vision models failed and no params file each give their own message; no stale bars stay on screen.
- Keys: S starts the session from the Ready screen, Space acknowledges, M mutes, ? shows help. A key that does nothing says why.
- Python counts blinks per window against the person's eye-closed cut-off from params. Python and R agree on the shared feature fixture.
- `make export` writes the brief's 7-column event log as a CSV.

**C. Screens**
- Blink Live matches the agreed stills and adapts to any window size. The video is letterboxed and sharp on Retina. The fonts are bundled. It also has the live face points, smooth bars and banner, a Ready screen, a help overlay and the sound state (D-026, D-027).
- Blink Lab works from 1024 to 1920 px and on a tablet.
  - No grey flicker, no blank gaps, no "NA".
  - Empty states as in stills lab-07 and lab-08.
  - The Black Box has its own session picker.
  - The page stays live while heavy work runs.
  - The PDF button appears only when Quarto is installed.
  - It has an "Export event log (CSV)" button.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DROWSINESS | [Requirements](../../docs/requirements.md) | Blink-counter tests on hand-made EAR series; R model test with the blink feature |
| SCREEN-WARNING, SOUND-ALERT | [Requirements](../../docs/requirements.md) | Banner text tests (face lost, state back to Normal); TEST-SOUND-ALERT-1 (sound at CRITICAL, never when muted) |
| EVENT-LOG | [Requirements](../../docs/requirements.md) | `make export` test; Blink Lab export test |
| ANALYSIS, CONDITIONS | [Requirements](../../docs/requirements.md) | Within-person lighting comparison on simulated data with a known effect; zero-event rate test |
| CONFIDENCE, STAT-MODELS | [Requirements](../../docs/requirements.md) | Calibrated-flag test; Python–R agreement on 11 features |
| DASHBOARD, BLACK-BOX | [Requirements](../../docs/requirements.md) | testServer tests (missing DB, empty session, stale event after Reload, full Results); browser checks at 768, 1024, 1440 and 1920 px |
| SAFETY | [Requirements](../../docs/requirements.md) | No-network test (sockets blocked during a pipeline run) |
| SPEED-FPS, SPEED-ALERT | [Requirements](../../docs/requirements.md) | `make perf` on the demo Mac; numbers in `docs/testing.md` §4 |

## Rules of RULES.md §3 touched

- **D-002:** the blink cut-off and every new number come from params.
- **Unit is the person:** the lighting comparison is paired within person.
- **Calibrated only after the check.**
- **Missing is NULL and `Unknown`:** missing values are shown as "—".
- **No video stored:** the face points are drawn live and never saved.
- **Events counted once, from the events table.**

## Success criteria

- `make check`, the slow R tests and `make security` pass.
- Every screen state has a still in `docs/screens/`.
- Blink Lab shows no layout break at the four widths.
- Speed numbers are measured and recorded.
