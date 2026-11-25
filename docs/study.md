# The Study

How we test Blink with volunteers: who takes part, what happens in a session, how we protect them, and how we handle the data ([D-010](decisions.md)). The analysis is in [statistics.md](statistics.md).

> **Before anyone is recruited:** ask the course instructor which ethics process applies ([OQ-09](00-open-questions.md)). If the university has its own forms, copy the content below into them. Nothing here replaces the university's approval.

## 1. Who takes part

**About 10–12 adult volunteers**, one group. Everyone does the same session.

| Include | Exclude |
|---|---|
| Adult (18 or over) | Photosensitive epilepsy or seizures |
| Normal or corrected vision (glasses and contact lenses are fine) | A diagnosed sleep disorder |
| Can sit for about 35 minutes | A food allergy to the snack (an alternative is offered, or the eating trials are skipped) |
| Gives written consent | **Team members** (they know how the system works; they may only do the pilot) |

**Recruitment:** classmates and friends, by direct invitation, only after the ethics answer. Taking part is voluntary; refusing has no consequence.

## 2. The session (~35 minutes, seated, no driving)

| Minutes | Step | What happens |
|---|---|---|
| 0–3 | Welcome | Information sheet, questions, consent form, code assigned (P07) |
| 3–5 | Set-up | 30-second personal set-up in the app: look forward, blink normally, close your eyes for 3 seconds |
| 5–15 | **Acted trials** | 24 short trials (about 10 seconds each, with short rests): each behaviour twice in **bright** light and twice in **dim** light. Random order within each lighting block, from an order file made in R (`r/blinkstats/inst/scripts/make_orders.R`, fixed seed). The app shows "Now: drink from the bottle" and records the start and end |
| 15–30 | **Boring drive** | A calm 15-minute motorway video ([OQ-08](00-open-questions.md)). Every 5 minutes (at 0, 5, 10 and 15) the operator asks out loud "How sleepy do you feel, from 1 to 9?" and types the answer (the participant keeps watching) |
| 30–35 | Debrief | Thank you, the debrief text, check how they feel |

**The six acted behaviours:** look at the road (Normal); act tired: eyes closing slowly, head drooping (Drowsy); look at a marker placed where a side mirror would be (Distracted); phone at the ear or looking down at it in the hand (Using Phone); a bite of a snack (Eating); a sip from a bottle (Drinking).

**Camera:** one fixed position, taped on the desk. The side-angle check for CONDITIONS is done by team members on themselves, not in the study.

## 3. Ground truth (what really happened)

- Each trial's **true label is the prompted behaviour**, during the window the app recorded.
- The operator watches live and presses **X** to flag a trial that was not acted properly (late, wrong, interrupted). Flagged trials are excluded from the analysis, and their number is reported.
- No video is needed for labelling.

## 4. The pilot

Before the first volunteer, two team members each do a full session. Check: the trial prompts, the timings, the sleepiness ratings, and that everything is saved correctly. Pilot data are not part of the study.

## 5. Session-day checklist

**Before:** room and both lighting set-ups ready; camera and chair positions taped; laptop charged; app on the frozen version; params file loaded; consent forms printed; props (phone, fresh bottle, snack, side marker); the participant's code and order file ready.

**During:** read the information sheet with them; signed consent; explain they may stop at any time; set-up; trials (flag bad ones); boring drive with ratings; debrief.

**After:** check the session saved (trials, ratings, observations); note any problem by session code, never by name; store the consent form safely (not in the repository); end the session in the app.

## 6. Information sheet (hand to each volunteer)

**Study title:** Blink: testing a webcam system that notices tiredness and distraction.

**What is this study?** We are students on the Advanced Statistics course at `[TEAM TO FILL: university]`. We built a computer program that uses a laptop camera to notice signs of tiredness, looking away, phone use, eating and drinking. We want to find out how accurate it is.

**What will I do?** Sit at a desk in front of a laptop for about **35 minutes**:
1. a 30-second set-up (look ahead, blink, close your eyes)
2. act out short behaviours when asked (looking ahead, acting tired, looking at a marker, using a phone, a bite of a snack, a sip of water), in normal and dim light
3. watch a calm 15-minute video of a motorway drive; every 5 minutes we ask how sleepy you feel, from 1 to 9

**You will not drive.** Everything happens seated at a desk.

**What does the camera record?** **No video is saved.** The program turns each camera image into numbers (such as how open your eyes are and which way your head is turned) and saves only those numbers.

**How is my information protected?** You get a code such as P07; your name is never stored with your data. The list linking codes to names is kept on paper by one team member. Data stay on one laptop and are never uploaded. Everything that could identify you is deleted when the course is graded `[TEAM TO FILL: date]`. Results are reported only as group statistics.

**Do I have to take part?** No. You can stop at any moment without giving a reason. If you withdraw, we delete your data, unless the analysis is already finished `[TEAM TO FILL: date]`.

**Risks:** the video is meant to be boring and may make you sleepy: **if you feel sleepy afterwards, please do not drive or cycle for 30 minutes.** The screen shows coloured warnings, but nothing flashes quickly; if you have photosensitive epilepsy, please do not take part. Tell us about any food allergy.

**Contact:** `[TEAM TO FILL: team email]`; the course instructor `[TEAM TO FILL]`.

## 7. Consent form

| # | Statement | Initial |
|---|---|---|
| 1 | I have read the information sheet and had the chance to ask questions. | ☐ |
| 2 | I understand that taking part is voluntary and that I can stop at any time without giving a reason. | ☐ |
| 3 | I understand that the camera is used to compute measurements of my eyes, head and hands, stored under a code, not my name, and that no video is saved. | ☐ |
| 4 | I understand that my data stay on one laptop and are deleted when the course is graded, except anonymised group results. | ☐ |
| 5 | I do not have photosensitive epilepsy, and I have told the team about any food allergy. | ☐ |
| 6 | I agree not to drive or cycle for 30 minutes afterwards if I feel sleepy. | ☐ |
| 7 | I agree to take part in this study. | ☐ |

Participant name: ________ Signature: ________ Date: ________
Researcher: ________ Signature: ________ Code assigned: P__

*The signed form is kept outside the repository. Only the code goes into the database, with `consent = 1`.*

## 8. Debrief (read at the end)

"Thank you. The study tested whether our program can tell these behaviours apart, and whether its measure of eye closure goes up when people feel sleepier. Your data are stored under your code only. If you feel sleepy, please rest before driving or cycling. If you want a summary of the results, tell us. If you want to withdraw your data, contact us before `[TEAM TO FILL: date]`."

## 9. Data handling (privacy)

| What | Where | Who | When deleted |
|---|---|---|---|
| Signed consent forms | A folder, not in the repository | Research lead | As the university requires ([OQ-15](00-open-questions.md)) |
| Code–name list | On paper | Research lead | At the end of the course |
| The database (`data/blink.sqlite`) | The study laptop only; never on GitHub (git-ignored) | The team | At the end of the course |
| Anonymised export for the paper | Reviewed by the team before sharing | Statistics lead | Kept for reproducibility |

**Why this matters:** measurements from faces count as sensitive (biometric) personal data in most data-protection laws. So we store as little as possible: no names, no ages, no video, no face points, only the measurements we need. Volunteers can withdraw. Nothing leaves the laptop except group results.

**If something goes wrong** (a lost laptop, data in the repository by mistake): stop, tell the team and the instructor the same day, and remove the data.
