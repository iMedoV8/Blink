# The Study

How we test Blink with volunteers: who takes part, what happens in a session, how we protect them, and how we handle the data ([D-010](decisions.md)). The analysis is in [statistics.md](statistics.md).

> **No forms and no paperwork ([D-016](decisions.md), [D-017](decisions.md)).** Before each session the operator reads the short agreement in §6 out loud, and the volunteer says yes. That is all.

## 1. Who takes part

**About 10–12 adult volunteers**, one group. Everyone does the same session.

| Include | Exclude |
|---|---|
| Adult (18 or over) | Photosensitive epilepsy or seizures |
| Normal or corrected vision (glasses and contact lenses are fine) | A diagnosed sleep disorder |
| Can sit for about 40 minutes | A food allergy to the snack (an alternative is offered, or the eating trials are skipped) |
| Says yes to the agreement (§6) | **Team members** (they know how the system works; they may only do the pilot) |

**Recruitment:** classmates and friends, by direct invitation, from week 7 (after the app is frozen and the analysis plan is tagged). Taking part is voluntary; refusing has no consequence.

## 2. The session (about 39 minutes, seated, no driving)

| Minutes | Step | What happens |
|---|---|---|
| 0–3 | Welcome | The agreement read out (§6), questions, code assigned (P07) |
| 3–5 | Set-up | 23-second personal set-up in the app: look forward, blink normally, close your eyes for 3 seconds |
| 5–19 | **Normal blocks and acted trials** | Two lighting blocks, **bright** and **dim**. Odd codes (P01, P03…) start in bright light, even codes in dim light ([D-021](decisions.md)). Each block starts with a **2-minute Normal block** ("Just watch the road"), then 12 short trials (about 10 seconds each, with short rests): each behaviour twice. Random order within each block, from an order file made in R (`r/blinkstats/inst/scripts/make_orders.R`, fixed seed). The app shows "Now: drink from the bottle" and records the start and end |
| 19–34 | **Boring drive** | A calm 15-minute motorway video: a long online driving video, its licence checked before use, the same for everyone; we record our own only if none fits ([D-021](decisions.md)). Source: `[TO FILL: title, link, licence]`. Every 5 minutes (at 0, 5, 10 and 15) the operator asks out loud "How sleepy do you feel, from 1 to 9?" and types the answer (the participant keeps watching) |
| 34–39 | Thank you | Thank them and check how they feel |

**The six acted behaviours:** look at the road (Normal); act tired: eyes closing slowly, head drooping (Drowsy); look at a marker placed where a side mirror would be (Distracted); phone at the ear or looking down at it in the hand (Using Phone); a bite of a snack (Eating); a sip from a bottle (Drinking).

**Camera:** one fixed position, taped on the desk. The CONDITIONS checks of camera position **and movement** (camera to the side; leaning; moving the head along with music) are done by team members on themselves, not in the study, and reported descriptively ([D-021](decisions.md)).

**Language:** all participant materials are in English; the KSS question uses its original English wording ([D-021](decisions.md)).

## 3. Ground truth (what really happened)

- Each trial's **true label is the prompted behaviour**, during the window the app recorded.
- The operator watches live and presses **X** to flag a trial that was not acted properly (late, wrong, interrupted). Flagged trials are excluded from the analysis, and their number is reported.
- No video is needed for labelling.

## 4. The pilot

Before the first volunteer, two team members each do a full session. Check: the Normal blocks, the trial prompts, the timings, the sleepiness ratings, and that everything is saved correctly. Pilot data are not part of the study.

## 5. Session-day checklist

**Before:** room and both lighting set-ups ready; camera and chair positions taped; laptop charged; app on the frozen version; params file loaded; props (phone, fresh bottle, snack, side marker); the participant's code and order file ready.

**During:** read the agreement (§6); set-up; trials (flag bad ones); boring drive with ratings; thank them.

**After:** check the session saved (trials, ratings, observations); note any problem by session code, never by name; end the session in the app.

## 6. The agreement (read out before each session)

> "You'll sit here for about 40 minutes; you won't drive. First a 23-second set-up, then you act out short things when asked, like taking a sip of water or looking at your phone, then you watch a calm driving video and tell us how sleepy you feel every 5 minutes. The camera turns your face into numbers, like how open your eyes are. No video is saved, and your name is never stored, only a code. You can stop at any time, no reason needed. Do you have photosensitive epilepsy or a food allergy? The video may make you sleepy, so rest a little before driving or cycling afterwards. Are you happy to take part?"

If they say yes, the operator records the code with `consent = 1`. If they say no, or stop part-way, nothing more is recorded.

## 7. Handling the data

- **Codes, never names;** no video; only the measurements Blink needs.
- **The database stays on the study laptop** (`data/` is git-ignored); it never goes to GitHub.
- **If data reach GitHub by mistake:** stop, tell the team, and remove them the same day.
