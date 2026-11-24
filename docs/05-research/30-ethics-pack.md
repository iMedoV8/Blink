# Ethics Pack

| | |
|---|---|
| Document ID | BLK-DOC-30 |
| Version | 0.1 |
| Status | Draft — awaiting team review; must follow the university's ethics route before use (OQ-09) |
| Owner | Research & reporting lead |
| Reviewers | Whole team; university ethics / data-protection office `[TEAM TO FILL]` |
| Related | [Study Protocol](27-study-protocol.md), [DMP](29-data-management-plan.md), [Threat Model](../04-design/26-threat-model.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | Information sheet, consent form, DPIA, session risk assessment, debrief |

---

> **Before anyone is recruited:** ask the course instructor which ethics and data-protection process applies to student projects with human participants (OQ-09). Universities often have their own templates. If so, copy the content below into theirs. Nothing here replaces the university's approval.

## Part A — Participant information sheet

*Plain-language text to hand to each participant. Translate if needed (OQ-11).*

**Study title:** Blink: testing a webcam system that notices tiredness and distraction.

**What is this study?** We are students on the Advanced Statistics course at `[TEAM TO FILL: university]`. We built a computer program that uses a laptop camera to notice signs of tiredness (such as long eye closures), looking away, phone use, eating and drinking. We want to find out how accurate it is.

**What will I do?** You will sit at a desk in front of a laptop for about **one hour**. You will:
1. do a 3-minute reaction-time game (press a key when a number appears)
2. do a 30-second set-up (look ahead, blink, close your eyes, look left, right and down)
3. act out short behaviours when asked: looking ahead, acting tired, looking at a "mirror" marker, using a phone, taking a bite of a snack, taking a sip of water (24 short trials, under normal and dim light)
4. watch a calm, 25-minute video of a motorway drive. Every 5 minutes we will ask you to rate how sleepy you feel, from 1 to 9
5. repeat the 3-minute reaction-time game

**You will not drive.** Everything happens seated at a desk.

**What does the camera record?** By default, **no video is saved.** The program turns each camera image into numbers (such as how open your eyes are and which way your head is turned) and saves only those numbers. If you agree separately (an optional box on the consent form), we save short video clips of the acted trials, to check our labels. They are kept off the internet and deleted once labelling is finished.

**How is my information protected?**
- You get a code such as P07. Your name is never stored with your data.
- The list linking codes to names is kept separately, on paper or encrypted, by one team member.
- Data stay on one encrypted laptop. They are never uploaded to the internet.
- All data that could identify you are deleted when the course is graded `[TEAM TO FILL: date]`.
- Results are reported as group statistics. You cannot be identified in them.

**Do I have to take part?** No. Taking part is voluntary. You can stop at any moment without giving a reason, and nothing bad happens. If you withdraw, we delete your data, unless the analysis is already finished (`[TEAM TO FILL: date]`), after which your data cannot be separated from the group results.

**Are there any risks?**
- The video is meant to be boring and may make you sleepy. **If you feel sleepy at the end, please do not drive or cycle for at least 30 minutes.** We will offer you a rest and water.
- The screen shows coloured warnings. They do not flash quickly. If you have **photosensitive epilepsy**, please do not take part.
- The snack: tell us about any food allergy. You can skip the eating trials.

**Are there benefits?** No direct benefit, but you help a student project, and you can ask for a summary of the results.

**Who can I contact?** `[TEAM TO FILL: team contact email]`; the course instructor `[TEAM TO FILL]`; for complaints, the university's ethics office `[TEAM TO FILL]`.

## Part B — Consent form

| # | Statement | Initial |
|---|---|---|
| 1 | I have read the information sheet (version 0.1, dated `[date]`) and had the chance to ask questions. | ☐ |
| 2 | I understand that taking part is voluntary and that I can stop at any time without giving a reason. | ☐ |
| 3 | I understand that the camera is used to compute measurements of my eyes, head and hands, and that these measurements are stored under a code, not my name. | ☐ |
| 4 | I understand that my data stay on an encrypted laptop and are deleted when the course is graded, except anonymised group results. | ☐ |
| 5 | I confirm I do not have photosensitive epilepsy, and I have told the team about any food allergy. | ☐ |
| 6 | I agree not to drive or cycle for 30 minutes after the session if I feel sleepy. | ☐ |
| 7 | I agree to take part in this study. | ☐ |
| 8 | **Optional:** I agree that short video clips of the acted trials may be saved offline for labelling and deleted after labelling. (Leave blank to say no; the study works either way.) | ☐ |

Participant name: ________  Signature: ________  Date: ________
Researcher name: ________  Signature: ________  Participant code assigned: P__

*The signed form is kept outside the repository (DMP §3). Only the code goes into the database, with `consent = 1` and `video_consent` = statement 8.*

## Part C — Data Protection Impact Assessment (DPIA)

*Structure adapted from university DPIA guidance for research. Biometric data used to measure a person is commonly treated as special-category data, which triggers a DPIA.*

### C.1 Need for a DPIA

The study processes images of faces in real time and stores measurements derived from them, linked to a pseudonym. That is biometric-derived personal data about a small group of identifiable people. It is a special category in most data-protection frameworks.

### C.2 Description of the processing

| Item | Description |
|---|---|
| Nature | Live webcam frames processed in memory; derived measurements (EAR, angles, distances, probabilities) stored in a local SQLite database; optional consented clips |
| Scope | ~6 Group T + ~10–12 Group E adults; about 1 hour each; ~7 MB of measurements per hour |
| Context | Volunteers from the course or friends; voluntary; a student project with no commercial use |
| Purpose | Train and evaluate a statistical driver-monitoring prototype for a university course |
| Data flows | [DFDs](../04-design/21-data-flow-diagrams.md); nothing leaves the laptop except reviewed aggregate results |
| Retention | [DMP §7](29-data-management-plan.md#7-retention-and-deletion) |

### C.3 Consultation

The team; the course instructor; the university ethics / data-protection office `[TEAM TO FILL]`. Participants are informed through Part A.

### C.4 Necessity and proportionality

- **Lawful basis:** explicit consent (Part B). Withdrawal is possible at any time.
- **Data minimisation:** no names, ages, genders or contact details in the database; no frames by default; no landmark meshes stored.
- **Purpose limitation:** used only for this course project. No reuse without new consent.
- **Accuracy:** data are machine measurements. Participants are not judged personally.
- **Storage limitation:** deletion at grading.

### C.5 Risks to individuals

| Risk | Likelihood | Severity | Overall |
|---|---|---|---|
| Re-identification from a leaked database | Remote | Significant | Low |
| Face images disclosed (if clips are kept) | Remote | Significant | Low–medium |
| Data kept longer than promised | Possible | Minimal | Low |
| Participant feels pressured to take part (friends or classmates) | Possible | Minimal | Low |
| Sleepiness after the session leading to unsafe travel | Possible | Significant | Medium |

### C.6 Measures to reduce the risks

| Risk | Measures | Residual risk |
|---|---|---|
| Re-identification | Pseudonyms; key list separate; encrypted disk; database never in Git (gitleaks) | Low |
| Face images | Off by default; clips only with consent; offline; deleted after annotation | Low |
| Over-retention | Deletion schedule and log (DMP) | Low |
| Pressure to take part | Invitation states it is voluntary; no consequence for refusing; the instructor does not see who took part | Low |
| Unsafe travel | Final KSS; advice not to drive or cycle for 30 min if KSS ≥ 7; rest offered | Low |

### C.7 Sign-off

| Item | Name / date | Notes |
|---|---|---|
| Measures approved by | `[TEAM TO FILL]` | |
| Residual risks approved by | `[TEAM TO FILL]` | |
| Ethics / DPO advice | `[TEAM TO FILL]` | |

## Part D — Session risk assessment

| Hazard | Who | Control | Residual |
|---|---|---|---|
| Sleepiness after the fatigue block | Participant | Final KSS; advice; rest; do not schedule a session right before the participant has to drive | Low |
| Photosensitive seizure | Participant | Exclusion criterion; no flashing above 3 Hz (SAFETY-3) | Very low |
| Food allergy or choking | Participant | Ask before; allergy-checked snack; skip option; water available | Low |
| Discomfort from sitting | Participant | Break between blocks; can stop any time | Low |
| Trip hazard (cables) | All | Tape cables; tidy room | Low |
| Hygiene (shared cup or phone) | Participant | Fresh bottle per participant; wipe the phone; or use the participant's own phone | Low |

## Part E — Debrief (read or hand out at the end)

> Thank you for taking part. The study tests whether a webcam program can recognise tiredness and distraction, and whether its idea of "tired" matches how tired you said you felt and your reaction times. We asked you to act some behaviours and to watch a boring video because real tiredness is hard to produce on demand.
>
> **If you feel sleepy now, please don't drive or cycle for at least 30 minutes.** You can rest here and have some water.
>
> Your data are stored under your code only. If you want to withdraw them, contact us before `[TEAM TO FILL: date]`. If you want a summary of the results, leave a contact on the separate sign-up sheet (kept apart from your data).

## Part F — Withdrawal procedure

1. The participant contacts any team member (no reason needed).
2. The research & reporting lead finds the code on the key list.
3. Before the analysis freeze: `delete_participant(code)` removes all rows from the database and backups, and any clips. The deletion log records the date and code only.
4. After the freeze: the participant is told that aggregated results cannot be changed, and their raw rows are still deleted.
