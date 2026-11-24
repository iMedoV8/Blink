# UI/UX Design Specification

| | |
|---|---|
| Document ID | BLK-DOC-24 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | App lead, whole team |
| Related | [SRS](../03-requirements/13-software-requirements-specification.md), [Use cases](../03-requirements/14-use-case-model.md), [NFR](../03-requirements/16-non-functional-requirements.md) §3.6–3.7, [RULES.md](../../RULES.md) §8 |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | Screen inventory, flows, low-fidelity wireframes, alert design |

---

## 1. Scope and process

This document fixes **what each screen contains and how users move between them**. It does not fix the visual style. Per RULES §8, the visual design is created with the `impeccable` skill, shown to the team as stills, and recorded in `DESIGN.md` before any screen is built. The wireframes below are low-fidelity layout sketches only.

## 2. Users and design principles

| User | Context | Implication |
|---|---|---|
| Participant | Seated ~0.6–1 m from the screen; may be tired; not trained | Large, plain warnings; no jargon; nothing flashing |
| Operator | Running a protocol under time pressure | Clear session status, big primary actions, checklists, undo for mistakes |
| Annotator | Labelling many trials | Keyboard shortcuts; blind to predictions |
| Professor | Watching a demo | Visible evidence: probabilities, thresholds, uncertainty |

**Principles:**
1. **Evidence over verdicts.** Show the probability bars and the reason, not only a label.
2. **Calm by default.** Escalate once; no repeated beeping (SCREEN-WARNING-3); never flash faster than 3 Hz (SAFETY-3).
3. **Colour is never the only signal.** Every state has a text label and an icon shape as well as a colour.
4. **Honest states.** `Unknown` and `UNCALIBRATED` are shown plainly, never hidden.
5. **Participant-facing text** lives in `ui/strings.py` for translation (OQ-11).

## 3. Screen inventory

| ID | Screen | App | Users | Requirements | UC |
|---|---|---|---|---|---|
| S-01 | Session setup | Blink Live | Operator | MONITORING-2 | UC-01 |
| S-02 | Live monitor | Blink Live | Operator, participant, professor | MONITORING-6, CLASSIFY, SCREEN-WARNING, DASHBOARD | UC-01 |
| S-03 | Calibration wizard | Blink Live | Participant | CALIBRATION | UC-02 |
| S-04 | Study runner (staged block) | Blink Live | Operator, participant | EXPERIMENT-1 | UC-03 |
| S-05 | Fatigue block | Blink Live | Participant, operator | FATIGUE-STUDY-1, FATIGUE-STUDY-2 | UC-04 |
| S-06 | PVT-B | Blink Live | Participant | FATIGUE-STUDY-3 | UC-05 |
| S-07 | Annotation form | Blink Live | Annotator | EXPERIMENT-2 | UC-06 |
| S-08 | Black Box | Blink Live + Blink Lab | Operator, professor | BLACK-BOX | UC-09 |
| S-09 | Challenge Mode | Blink Live + Blink Lab | Professor, operator | CHALLENGE | UC-10 |
| S-10 | Settings / about | Blink Live | Operator | SAFETY-2 | — |
| L-01…L-07 | Blink Lab tabs: Live, Sessions, Black Box, Model Lab, Fatigue Study, Simulator, Challenge | Shiny | All | ANALYSIS, ACCURACY, DASHBOARD, CONFIDENCE, FATIGUE-STUDY, EXPERIMENT, SIMULATOR, CALIBRATION, BLACK-BOX, CHALLENGE | UC-08, UC-13 |

## 4. Navigation

```mermaid
flowchart LR
  ST[Start-up<br/>disclaimer] --> S01[S-01 Session setup]
  S01 --> S02[S-02 Live monitor]
  S02 --> S03[S-03 Calibration]
  S03 --> S02
  S02 --> S04[S-04 Study runner]
  S04 --> S06a[S-06 PVT pre]
  S06a --> S05[S-05 Fatigue block]
  S05 --> S06b[S-06 PVT post]
  S06b --> S02
  S02 --> S08[S-08 Black Box]
  S02 --> S09[S-09 Challenge Mode]
  S02 --> S10[S-10 Settings]
  S02 --> S07[S-07 Annotation]
```

The study order (PVT pre → calibration → staged → fatigue → PVT post) is fixed by the [Study Protocol](../05-research/27-study-protocol.md); the Study Runner guides the operator through it.

## 5. Low-fidelity wireframes

### S-02 Live monitor

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Blink Live  ·  Session S0007  ·  P03  ·  staged · dim · side   ● REC 12:41 │
│ params v1  ·  personal calibration ✓          [Calibrate] [Stop session]  │
├───────────────────────────────────────────┬──────────────────────────────┤
│                                           │  STATE                        │
│                                           │  ┌──────────────────────────┐ │
│          live video                       │  │  ◆ DROWSY                │ │
│          (landmarks / boxes toggle)       │  │  eyes closed 2.4 s       │ │
│                                           │  └──────────────────────────┘ │
│                                           │  Normal      ▏░░            .08│
│                                           │  Drowsy      ▏██████████    .81│
│                                           │  Distracted  ▏░             .04│
│                                           │  Using Phone ▏              .02│
│                                           │  Eating      ▏              .02│
│                                           │  Drinking    ▏░             .03│
├───────────────────────────────────────────┤                              │
│ EAR  ▁▂▇▇▇▁▁▁▁▂▁ ── threshold 0.21         │  ALERT: WARNING  [Ack] [🔇]   │
│ Yaw  ▁▁▁▂▃▂▁▁▁▁▁ ── forward band           │  FPS 18 · latency p95 320 ms │
├───────────────────────────────────────────┴──────────────────────────────┤
│ EVENTS  12:38:02 Distracted 2.1 s (Side) ▸ │ 12:40:15 Drowsy 2.4 s ▸ ...     │
└──────────────────────────────────────────────────────────────────────────┘
```

- The state card shows the primary state: label, icon shape, colour, and a one-line reason (SCREEN-WARNING-2).
- `Unknown` shows a grey card: "Face not visible".
- `UNCALIBRATED` shows a yellow banner across the top.
- Clicking an event (▸) opens the Black Box.

### S-03 Calibration wizard

```
┌──────────────────────────────────────────────┐
│ Calibration · step 3 of 6                    │
│                                              │
│        CLOSE YOUR EYES                       │
│        ◯◯◯ 3 … 2 … 1                         │
│                                              │
│ [video thumbnail]   EAR ▁▁▇▇▇▇▁▁ (live)       │
│ face visible ✓                               │
│                      [Repeat step] [Cancel]  │
└──────────────────────────────────────────────┘
Result screen: "Calibration accepted" + EAR histogram with the two fitted
curves and the threshold line; or "Calibration insufficient — repeat?".
```

### S-04 Study runner

```
┌──────────────────────────────────────────────────────────┐
│ Staged block · P03 · condition: dim · side               │
│ Trial 7 of 18   (order: Latin square row 3)              │
│                                                          │
│   NEXT:  DRINK FROM THE BOTTLE                           │
│                                                          │
│   [ GO ]  (starts trial)      [Mark deviation…]          │
│   trial timer 00:06 / 00:10                              │
│ ───────────────────────────────────────────────────────  │
│ ✓1 Normal ✓2 Phone ✓3 Eating ✓4 Distracted ✓5 Drowsy ✓6 …│
└──────────────────────────────────────────────────────────┘
```

### S-05 Fatigue block

Full-screen drive video with a small status dot in a corner (monitoring on). Every 5 minutes, the operator's side panel or second window shows "Ask KSS now" with buttons 1–9. On the participant's screen, warnings appear only as a small, quiet indicator (Study Protocol: alerts must not artificially wake the participant).

### S-06 PVT-B

A black screen with a central red millisecond counter that appears after a random delay. The participant presses the space bar. Instructions appear before the task; no score is shown during or after.

### S-07 Annotation form

```
┌───────────────────────────────────────────────────────────┐
│ Annotation · Session S0007 · Annotator B (blind)          │
│ Trial 7 · 12:44:10–12:44:20 · operator note: —            │
│ [consented clip ▶ if available]                           │
│                                                           │
│ Observed behaviour:                                       │
│ (1) Normal (2) Drowsy (3) Distracted (4) Phone            │
│ (5) Eating (6) Drinking (0) Unknown / not observable      │
│                                [◀ prev]  [save & next ▶]  │
└───────────────────────────────────────────────────────────┘
```

The form never shows the instructed behaviour to annotator B, nor any prediction or the other annotator's label (QS-23).

### S-08 Black Box

A timeline of 20 s centred on the event with stacked plots (EAR + threshold, PERCLOS, D² + χ² line, object scores, six probabilities), a draggable cursor, the reason codes and the trigger values, for example:

> "Drowsy · 2.4 s · EAR 0.14 vs personal threshold 0.21 · closure 2.4 s > 1.2 s · params v1"

### S-09 Challenge Mode

Left: a large timer and "Perform any behaviour". After lock: the system's guess and latency, then "What did you do?" with six buttons. Right (Blink Lab Challenge tab): a running confusion matrix, accuracy with its exact interval, and the Beta posterior curve, redrawn after each trial. Labelled "Demo score — not the study result".

## 6. Alert design

| Severity | Visual | Sound (if enabled) | When |
|---|---|---|---|
| INFO | State card outline in the state colour; text label | None | Event opens |
| WARNING | Filled card + banner "Warning: \<behaviour\>"; no flashing | One soft two-tone chime | Event lasts `warning_after_ms` |
| CRITICAL | Filled card, thicker border, banner pulses slowly (≤ 1 Hz) | Chime repeated once after 2 s | Critical state lasts `critical_after_ms` |
| Unknown | Grey card "Face not visible" | None | No valid face |
| UNCALIBRATED | Yellow top banner | None | No valid params |

State colours and icon shapes are defined in `DESIGN.md`. Requirements: colour-blind-safe palette, contrast ≥ 4.5:1 for text, and a distinct shape per state (circle, diamond, triangle…).

## 7. Accessibility and comfort

- Text ≥ 18 px for state labels in the live monitor; ≥ 32 px in the participant-facing prompts.
- Keyboard operation for all operator actions; shortcuts in the annotation form.
- Sound volume moderate and adjustable; mute always available (SOUND-ALERT-1).
- No flashing above 3 Hz anywhere (photosensitivity).
- Plain-language prompts; translations through `ui/strings.py`.

## 8. Blink Lab (Shiny) layout

The tabs follow `PROJECT_PLAN.md` §7: Live, Sessions, Black Box, Model Lab, Fatigue Study, Simulator, Challenge. Every chart shows its denominator (n trials, n participants) and its interval. Each tab's caption explains in one sentence what the statistic means. Charts follow the project's data-visualisation guidance (categorical palette by state, consistent across Live and Lab).

## 9. Open design work

- [ ] Visual direction and `DESIGN.md` (with the `impeccable` skill), approved by the team as stills.
- [ ] Usability pilot of S-01 to S-07 with one team member as a mock participant (QS-50).
