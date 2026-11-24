# Study Protocol

| | |
|---|---|
| Document ID | BLK-DOC-27 |
| Version | 0.2 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, whole team |
| Related | [SAP](28-statistical-analysis-plan.md), [Ethics Pack](30-ethics-pack.md), [Annotation Guidelines](31-annotation-guidelines.md), [DMP](29-data-management-plan.md), [Use cases UC-02–UC-06](../03-requirements/14-use-case-model.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; staged design proposed as 4 blocks × 6 trials (OQ-18) |
| 0.2 | 2026-11-24 | Drafted with Claude Code | Plain-language explanations added for every step |

---

## 1. Objectives

> **In plain words:** this document is the step-by-step script for every study session: who takes part, what they do, minute by minute, and what the team says and records. Follow it exactly, so every volunteer gets the same experience and the results are comparable.

1. Collect labelled **training data** (Group T) to estimate every detection parameter.
2. Evaluate Blink on **held-out participants** (Group E):
   - accuracy for all six behaviours
   - personal against fixed thresholds (H1)
   - effect of lighting, camera angle and glasses (H4)
3. Test whether camera-measured drowsiness tracks **real fatigue**: KSS (H2) and PVT (H3).

Hypotheses and analyses: [SAP](28-statistical-analysis-plan.md).

## 2. Design overview

> **In plain words:** there are two groups of volunteers. **Group T** (training) teaches the system; **Group E** (evaluation) tests it. Keeping them separate is what makes the test fair: the system is always tested on people it has never seen.

| Feature | Group T (training) | Group E (evaluation) |
|---|---|---|
| Size | ~6 (proposal) | N from the power analysis (proposal 10–12, OQ-13) |
| Calibration | Yes | Yes |
| Staged block | 4 blocks × 6 trials (2 lighting × 2 angles) | Same |
| Normal free-monitoring segment | 5 min (for CUSUM ARL calibration) | No |
| Yawn / speech / chewing set | Yes (yawn threshold training) | No |
| Fatigue block + KSS | Optional (10 min) | Yes (25 min) |
| PVT-B pre/post | Optional | Yes |
| Approx. duration | 40 min | 55 min |

**No participant is in both groups.** Group assignment happens at recruitment, before any data is seen.

## 3. Participants

### 3.1 Eligibility

| Inclusion | Exclusion |
|---|---|
| Adult (≥ 18) | History of photosensitive epilepsy or seizures |
| Normal or corrected vision (glasses allowed; contact lenses allowed) | Diagnosed sleep disorder (for the fatigue block) |
| Able to sit for about an hour | Food allergy to the provided snack (an alternative is offered, or the eating trials are skipped) |
| Gives written consent | Already a member of the other group |

Team members may take part in **Group T only**; never in Group E, because they know the system.

### 3.2 Recruitment

Volunteers from the course or friends, by direct invitation `[TEAM TO FILL]`, after the university's ethics route is confirmed (OQ-09). No payment unless the university requires it.

### 3.3 Withdrawal

Participants may stop at any time without a reason. If they withdraw consent, their data are deleted, up to the analysis freeze (DMP §7).

## 4. Setting and equipment

> **In plain words:** **lux** measures how much light falls on the face (an ordinary room is a few hundred lux; a dim room under 100). A free phone light-meter app is good enough to measure it.

- **Room:** quiet, with controllable light. **Bright** = room lights on, about 300–500 lux at the face. **Dim** = lights off, screen plus one lamp behind the laptop, about 30–80 lux. Lux values are measured with a phone light meter app and recorded per session (proposal).
- **Camera angles:** **centre** = laptop directly in front, camera at eye level, about 60 cm away. **Side** = laptop rotated about 30° to the participant's right, the same distance.
- **Seating:** a chair at a desk; the desk edge is the "steering wheel" (hands rest there in Normal).
- **Markers:** sticky notes at the left and right edges of the field of view as "mirrors", and a marker on the desk for "looking down".
- **Props:** a phone (the participant's own, or a team phone with its screen off), a water bottle, a cup, a snack (e.g. crackers; allergy-checked).
- **Laptop:** the single study laptop (OQ-12) with Blink Live, the params file, and the drive video (OQ-08).

## 5. Session procedure — Group E

| Step | Time (min) | What happens | Logged |
|---|---|---|---|
| 1 Welcome and consent | 5 | Information sheet, questions, consent form, participant code assigned, glasses noted | participants |
| 2 PVT-B pre | 3 | Instructions, 3 practice stimuli, 3-minute PVT-B | pvt (pre) |
| 3 Calibration | 1–2 | Calibration wizard (UC-02); repeat if insufficient | calibrations |
| 4 Staged block | 15 | 4 blocks × 6 trials (§6) with short pauses between blocks to change the lighting or camera angle | trials, observations, events |
| 5 Break | 2 | Water, stretch (optional) | — |
| 6 Fatigue block | 25 | Monotonous drive video (§7), KSS every 5 min | observations, events, kss |
| 7 PVT-B post | 3 | Same as step 2 | pvt (post) |
| 8 Debrief and safety | 3 | Debrief text; final KSS; the safety rule in §9 | kss |
| **Total** | **~55–58** | | |

**Time of day:** Group E sessions should start between 13:00 and 16:00 (post-lunch dip) where possible, or in the evening. The start time is recorded.

## 6. Staged block

### 6.1 Structure

> **In plain words:** each volunteer acts out all six behaviours four times, once under each combination of light (bright, dim) and camera angle (centre, side). If everyone did the behaviours in the same order (say, always drinking last), tiredness or practice could make the last behaviour look different. So the order is shuffled by a **Williams square**: a table that makes every behaviour appear in every position, and after every other behaviour, equally often across each group of six volunteers. The four conditions are shuffled the same way with a smaller **Latin square**. You don't need to calculate anything: the Study Runner screen picks each volunteer's row automatically.

Each participant does **4 blocks**, one per condition (2 lighting × 2 camera angles). Each block is one pass through the 6 behaviours, in the order given by the participant's row of a **6×6 Williams square**. This balances order and first-order carry-over across every 6 participants. Condition order is counterbalanced across participants with a 4×4 Latin square.

That gives 24 trials per participant; each behaviour appears once in each condition.

**Williams square for behaviour order** (N = Normal, D = Drowsy, X = Distracted, P = Using Phone, E = Eating, K = Drinking):

| Row | Position 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | N | D | K | X | E | P |
| 2 | D | X | N | P | K | E |
| 3 | X | P | D | E | N | K |
| 4 | P | E | X | K | D | N |
| 5 | E | K | P | N | X | D |
| 6 | K | N | E | D | P | X |

**Condition order** (A = bright-centre, B = bright-side, C = dim-centre, D = dim-side):

| Row | Block 1 | Block 2 | Block 3 | Block 4 |
|---|---|---|---|---|
| 1 | A | B | C | D |
| 2 | B | A | D | C |
| 3 | C | D | A | B |
| 4 | D | C | B | A |

Participant k gets Williams row ((k − 1) mod 6) + 1 and condition row ((k − 1) mod 4) + 1. The Study Runner assigns both from the participant number (TEST-EXPERIMENT-1).

### 6.2 Trial timing

The operator says "go" when the prompt appears. The trial window is **10 s** (proposal; 15 s for Eating). A 5-second rest at Normal follows each trial. Trial start and end are logged by the Study Runner (UC-03).

### 6.3 Behaviour scripts (read to the participant)

| Behaviour | Script | Notes |
|---|---|---|
| Normal | "Look at the road ahead (the screen centre), hands on the desk edge, behave naturally." | In blocks 2 and 4, the phone and the cup lie visible on the desk, untouched: false-positive check (TEST-PHONE-1, TEST-DRINKING-1) |
| Drowsy (acted) | "Act as if you are very tired: slow blinks, close your eyes for about three seconds, let your head drop slightly, you may yawn." | Acted; real drowsiness is tested in the fatigue block |
| Distracted | "Look at the left mirror marker and hold for about three seconds, then back to the road." (Right marker or over the shoulder in alternate blocks) | |
| Using Phone | Blocks 1 and 3: "Pick up the phone and hold it to your ear as if on a call." Blocks 2 and 4: "Pick up the phone and type a short message, looking down at it." | Both phone styles covered |
| Eating | "Take a bite of the snack and chew." | 15-s window |
| Drinking | "Take a sip from the bottle." (cup in blocks 2 and 4) | |

Deviations (dropped bottle, laughing, talking) are marked by the operator in the Study Runner and kept for annotation (UC-03 3a).

## 7. Fatigue block

> **In plain words:** to get **real** tiredness (not acting), the volunteer watches a calm, boring motorway video for 25 minutes in a dim room. Every 5 minutes the operator quietly asks "How sleepy are you, from 1 to 9?" (the **KSS** scale). The camera keeps measuring the whole time. Later we check whether the camera's drowsiness measure matches what the person said.

- **Video:** 25 minutes of monotonous highway driving from the driver's viewpoint, with no faces or readable number plates. Source and licence recorded (OQ-08).
- **Room:** dim (condition C lighting), comfortable temperature; the participant sits as for driving.
- **Instruction:** "Watch the road as if you were driving. You do not need to do anything else."
- **KSS:** at minutes 0, 5, 10, 15, 20 and 25, the operator asks quietly: "On a scale from 1, extremely alert, to 9, very sleepy and fighting sleep, how do you feel right now?" The participant answers aloud, and the operator enters the number (OQ-07). The participant may see a printed KSS scale card.
- **Warnings:** shown only as a small, silent indicator, so alerts do not artificially wake the participant. The detection itself runs normally.
- **Stopping rule:** the operator stops the block if the participant asks, feels unwell, or is asleep for more than about 1 minute (no response to the KSS prompt). The reason is recorded.

## 8. PVT-B

> **In plain words:** the **PVT** is a simple reaction test: a number appears on screen at random moments, and you press the space bar as fast as you can. Tired people react more slowly and sometimes miss entirely (a **lapse**). We use the short 3-minute version (**PVT-B**) once before and once after the boring drive. The **inter-stimulus interval** is just the random waiting time between two numbers.

- **Duration:** 3 minutes; the stimulus is a millisecond counter appearing in the screen centre.
- **Inter-stimulus interval:** uniformly random between 1 and 4 s, following the PVT-B design (Basner et al. 2011; to confirm against the paper before implementation).
- **Responses:** space bar. A response under 100 ms after stimulus onset counts as a false start (to confirm). No response within 30 s means the stimulus times out.
- **Lapse threshold:** 355 ms (OQ-01). Raw reaction times are stored and the threshold is applied in R.
- **No feedback** on performance is shown.

## 9. Safety

- All activities are seated and stationary; no driving takes place.
- **After the fatigue block:** if the final KSS is ≥ 7, the participant is advised not to drive or cycle for at least 30 minutes, and is offered a rest and water. This is written in the debrief.
- The alert visuals respect the photosensitivity rule (SAFETY-3); people with photosensitive epilepsy are excluded.
- The food snack is allergy-checked; the participant may skip eating trials.
- Video recording is **off** unless the participant ticks the optional video box on the consent form.

## 10. Group T procedure

Steps 1, 3 and 4 as for Group E, plus:
- **Normal free monitoring:** 5 minutes of natural watching and talking, used to calibrate the CUSUM ARL (Methods §3.5).
- **Yawn / speech / chewing set:** 3 yawns, 30 s of talking, 3 bites of chewing, each prompted and logged as a trial with its own label. Used for the yawn threshold and the chewing feature.
- **Optional:** a 10-minute fatigue block and PVT.

## 11. Data recorded

Exactly the tables in the [Database Design](../04-design/20-database-design.md). Nothing else is written down except the paper key list (code ↔ name) and the signed consent forms, both kept outside the repository (DMP).

## 12. Operator checklist (printed for each session)

- [ ] Consent signed; code assigned; glasses noted
- [ ] Laptop charged; Blink Live opens; params version shown; correct camera
- [ ] Lighting set and lux recorded; camera angle set
- [ ] Props ready (phone, bottle, cup, snack); allergy asked
- [ ] Study Runner shows the correct Williams row and condition order
- [ ] PVT pre → calibration → staged blocks → break → fatigue + KSS → PVT post
- [ ] Debrief read; final KSS; safety advice if KSS ≥ 7
- [ ] Session stopped and saved; no video files created (unless consented)

## 13. Deviations

Any departure from this protocol is recorded in a deviation log, `docs/05-research/deviations.md`: date, session, what happened, effect. It is reported in the paper.
