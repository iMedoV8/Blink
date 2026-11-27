# Spec 001: The Blink UI design (the reference every screen is built from)

**Branch:** `task/design-ui-system` · **Status:** Draft · **Created:** 2026-11-26

## What it does

Draws every Blink screen once, as the single reference the team builds from, and writes the rules down in `DESIGN.md` (RULES.md §8). Nothing here is code: the output is a design file, still images and one document.

| Output | Where | Who uses it |
|---|---|---|
| The design file (all screens and reusable parts) | `design/blink.pen` (open it in pen.dev) | The designer |
| One PNG per screen | `design/stills/` | Everyone; no tool needed |
| The written rules: colours (hex), fonts, sizes, warning behaviour, every screen, how to build each part in PySide6, Shiny and Quarto | `DESIGN.md` (repository root) | App, Vision and Analysis leads |
| Product facts the design follows | `PRODUCT.md` (repository root) | Anyone changing the design later |

**Surfaces:** Blink Live (the PySide6 window and all its states, including the study screens), Blink Lab (the Shiny dashboard, three tabs and the Black Box), the Quarto paper and session report.

## Requirements covered

The design must make each of these possible to build; it does not make them pass on its own (their tests stay in `docs/testing.md`).

| Requirement | Defined in | Shown in the design by |
|---|---|---|
| CLASSIFY | docs/requirements.md §1 | A face-lost still that shows `Unknown` in grey, never Normal |
| SCREEN-WARNING | docs/requirements.md §1 | Stills of INFO, WARNING and CRITICAL; the escalation rules in DESIGN.md |
| SOUND-ALERT | docs/requirements.md §1 | Sound state and mute (M) on the window |
| DASHBOARD | docs/requirements.md §1 | The Blink Lab Live tab still |
| ANALYSIS | docs/requirements.md §1 | The Analysis tab still: every brief analysis with its interval and number of people |
| ACCURACY | docs/requirements.md §1 | The Results tab still: confusion matrix and figures per trial, with intervals |
| SAFETY | docs/requirements.md §1 | The start-up disclaimer still; no screen looks like a safety device |
| STAT-MODELS | docs/requirements.md §2 | Params version and `UNCALIBRATED` badge on every Live state |
| CONFIDENCE | docs/requirements.md §2 | Reliability chart and Brier score in the Results still |
| CALIBRATION | docs/requirements.md §2 | The personal set-up stills, including accepted, insufficient and error |
| BLACK-BOX | docs/requirements.md §2 | The Black Box still (20 seconds around an event) and the session-report page |
| CHALLENGE | docs/requirements.md §2 | The Challenge Mode still and the Challenge score in Results |

**Decisions relied on:** D-002 (no numbers decided in Python: the design shows the params version, never a hand-set threshold), D-009 (simplest honest form), D-011 (one model, probabilities shown as they are), D-012 (one PySide6 window), D-018 (review optional, CI is the gate).

**Rules of RULES.md §3 touched:** no video and no faces (the camera picture in the stills is a labelled synthetic placeholder, never a real person); never invent results (every number in a still is labelled example data); missing is `Unknown`; fail closed (`UNCALIBRATED`); nothing claims to be a safety device.

**Speed targets:** none changed. DESIGN.md asks for nothing that would put work on the window thread (SPEED-FPS, SPEED-ALERT).

## How it is tested

1. Each still is checked against this list: every state shows its name and an icon (colour is never the only signal); `Unknown` is never green; the params version and any `UNCALIBRATED` badge are visible; no real face; no number without an "example data" label; text contrast at least 4.5:1; the CRITICAL pulse is slower than one cycle per second and never a flash; the seven behaviour colours stay distinct for colour-blind viewers.
2. The team looks at the stills and agrees (RULES.md §8). The agreement is recorded in `docs/decisions.md` with the next free number.
3. `make check` and `make security` pass on the branch.

## Gaps found

- **NEEDS TEAM DECISION:** the volunteer may see the Live window, warnings included, during the 15-minute boring drive. That could wake them and bias H2. Proposed open question: record for each session whether the screen faced the volunteer.

## Assumptions

- Frames are drawn at 1920×1080. Blink Live is dark (it adds little light to the volunteer's face in the dim condition); Blink Lab and the reports are light.
- All text is in English, with the KSS question in its original wording ([D-021](../../docs/decisions.md)); the volunteer-facing text is listed in DESIGN.md.
- Fonts are free (SIL Open Font License) and saved with the project, because the demo runs with Wi-Fi off.
