# Demo & Presentation Plan

| | |
|---|---|
| Document ID | BLK-DOC-38 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [PROJECT_PLAN.md §13](../PROJECT_PLAN.md), [Acceptance Test Plan](../06-verification/35-acceptance-test-plan.md), [Release Plan](37-release-and-deployment-plan.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft, expanding the 10-minute script in the project plan |

---

## 1. Goal

In about 10 minutes, show that Blink meets every brief requirement and that **every decision is a statistical decision**. End with the instructor testing it personally.

## 2. Roles

| Role | Person | Does |
|---|---|---|
| Presenter | `[TEAM TO FILL]` | Speaks; runs slides |
| Driver at the laptop | `[TEAM TO FILL]` | Operates Blink Live and the live behaviours |
| Lab operator | `[TEAM TO FILL]` | Runs Blink Lab on a second screen; switches tabs on cue |
| Backup | `[TEAM TO FILL]` | Watches the time; starts the fallback replay if needed |

## 3. Script (10 minutes)

| Time | Scene | What the audience sees | Key sentence |
|---|---|---|---|
| 0:00–0:45 | Hook | Title slide; the six behaviours of the brief | "Every alert you'll see was decided by a model estimated in R, and we'll show you how often it's right." |
| 0:45–1:45 | Calibration | A volunteer runs the 30-second wizard; Blink Lab shows their EAR mixture and threshold appearing | "Your eyes are not my eyes: the threshold is fitted to you." |
| 1:45–3:45 | Live six behaviours | Normal → closed eyes → side marker → phone at ear → sip → bite; probability bars move; one escalating warning, no constant beeping | "These bars are calibrated probabilities." |
| 3:45–4:45 | Black Box | Click the Drowsy alert: 20-second replay, EAR against threshold, reason codes | "Every alert carries its evidence." |
| 4:45–7:00 | Science | Model Lab and Fatigue Study tabs: confusion matrix with intervals; personal against fixed (H1 result); reliability diagram; PERCLOS against KSS (H2); PVT (H3); conditions (H4) | "Held-out participants, pre-registered, intervals by participant, failures included." |
| 7:00–9:00 | Challenge Mode | The instructor performs any behaviours; after each one the Beta posterior and the exact interval update | "Don't trust our numbers: test them." |
| 9:00–9:30 | Reproducibility | One command renders a trip report | "Nothing in the paper was typed by hand." |
| 9:30–10:00 | Limits and close | Limitations slide: sample size, acted behaviours, eating/drinking limits, not a safety device | "This is a prototype that knows what it doesn't know." |

Results shown in the Science scene are whatever the study found, including null results. The script does not depend on them being positive.

## 4. Demo-day checklist

**The day before:**
- [ ] Full dry run in the demo room, with the same lighting (two dry runs total, AC procedure)
- [ ] Release tag on the laptop; params version shown; Blink Lab opens offline
- [ ] Fallback replay prepared: a recorded **numeric** session (no video) that drives the UI, clearly labelled "REPLAY"
- [ ] Props: phone, bottle, snack, mirror markers, KSS card
- [ ] Slides exported as PDF on the laptop and on a USB drive

**On the day:**
- [ ] Laptop charged and plugged in; notifications and updates off; sleep off
- [ ] Camera test; FPS shown; lighting adjusted
- [ ] Blink Lab on the second screen; tabs pre-opened
- [ ] Volume set; mute tested

## 5. Fallbacks

| Problem | Fallback |
|---|---|
| Camera fails | Replay mode (labelled), then continue with the Science scene |
| Poor lighting | Turn on the desk lamp; recalibrate; if still poor, replay mode |
| A behaviour is missed live | Say so honestly; show the study's rate for that behaviour (that is the point of the evaluation) |
| Blink Lab freezes | Restart it (live app unaffected, DASHBOARD-3); show the paper's figures meanwhile |
| Running late | Skip the reproducibility scene |

## 6. Likely questions and where the answers are

| Question | Short answer | Source |
|---|---|---|
| Why not one EAR threshold? | EAR scale varies across faces and landmark models; the personal GMM threshold is tested against a population one in H1 | Methods §3.1; SAP §7.1 |
| How do you know 0.8 means 80%? | Calibration map fitted on Group T, checked on Group E with a reliability diagram and Brier score | Methods §7; SAP §8 |
| Isn't your sample too small? | Yes for generalisation; intervals are by participant and the power analysis says what we can detect | SAP §4 |
| Did you tune on the test data? | No: params and SAP frozen and tagged before Group E | CM Plan §5; SAP §3 |
| Why not deep learning end-to-end? | Small data, interpretability, exportable parameters (D-002), and the course is statistics | ADR-011, ADR-015 |
| Where is R used? | Every estimate and every statistic; Python only measures and applies R's parameters | D-002 |
| Privacy? | No frames stored by default; pseudonyms; offline; deletion schedule | DMP; Threat Model |
| Does it work while driving? | It is not designed or allowed for that | SAFETY |
