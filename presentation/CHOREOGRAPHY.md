# Choreography: how every slide moves

The motion plan for the deck (spec 031). The look is in [DESIGN.md](../DESIGN.md), "The presentation deck". Every number comes from `data/numbers.js` (`BLINK_NUMBERS`); a slide never computes a statistic. A **beat** is one press of →; beat 0 plays when the slide opens.

## The motion language (all slides)

| Rule | What it means |
|---|---|
| **Data arrives the way it was made** | Frames fall from the strip into histograms; people step out of the ring to be tested; bootstrap replicates rain into their histogram. The animation *is* the method. |
| **One authored moment per slide** | Each slide has one signature move (column "Signature" below). Everything else enters quietly: text rises 24 px out of a 10 px blur, 0.9 s, `expo.out`, 0.08 s stagger. |
| **Picture first (13 Dec)** | Each slide's idea reads from its picture alone: one takeaway headline, at most one short line under it, everything else in the speaker notes. Labels 17 px or more on the 1600×900 stage, key numbers 44 px or more, and no two text boxes overlap at the final frame (`tools/check_layout.js`). |
| **The number token** | The personal cut-off (`setup.people[0].cutoff`) is drawn as a pill in Roboto Mono. It is born on slide 9; slide 11 points back to it, and slide 13 draws it as the trace's cut-off line. |
| **Blink between speakers** | Lids close over the slide (0.38 s, `power3.in`), the next act's name and speaker hold for 1 s on ink, the lids open (0.6 s, `expo.out`). The strip's trace dips at the same moment. |
| **Within one speaker** | The old slide drifts up 30 px and blurs out (0.35 s) while the new one builds. |
| **The strip is alive** | The eye-openness trace (`ear.trace`) scrolls slowly under every slide like a monitor; the current act is lit; every face blink and every transition dips it. |
| **Calm** | Nothing flashes; no bounce; no spin for its own sake. Reduced motion and `?print` show each slide's final frame. |

## Slide by slide (reworked 13 Dec: one idea per slide, the picture carries it)

A particle is always a real unit: a frame, a measurement, a trial, a replicate, one percent of probability.

| # | id | Speaker | The picture, and its particle move | Beats → |
|---|---|---|---|---|
| 1 | title | Ahmed | 468 points fly in and lock into the face; it blinks and the strip dips. "Blink" rises letter by letter. | — |
| 2 | why | Ahmed | A flat face of points blinks, then its eyes drift shut; three plain signs appear (eyes close, eyes leave the road, hands get busy). | 1: "A webcam can notice, every second" |
| 3 | about | Ahmed | What Blink is, in four steps: watches, recognises, warns, records; data particles flow from the camera to the log. | 1: the question the talk answers |
| 4 | tour-setup | Ahmed | A drawn Blink Live set-up window: three prompts tick through on R's set-up length; the face blinks and closes. | 1: P01's own cut-off, learned |
| 5 | tour-drive | Ahmed | A drawn Blink Live window: state, six chances, the face. | 1: R's replay of one Drowsy episode plays; the banner opens the event |
| 6 | tour-lab | Ahmed | A drawn Blink Lab Black Box: the session's events and 20 s of the chance of Drowsy. | 1: the next events are picked; the Black Box follows |
| 7 | map | Ahmed | How Blink works, the one overview (shown once): the live row (Python, measures) and R, the statistical engine (a chip with R inside, holding the Decision); a packet of data dips from the measurements into R's decision and comes back up to the log; the four questions over their boxes. | 1–4: one part per click lights up with its presenter's pill; dots run from the name to the boxes |
| 8 | problem | Ahmed | Three people's open-eye frames rise from the strip and stack into histograms. | 1: the copied 0.25 line drops; frames below it turn red. 2: each person's own cut-off |
| 9 | setup | Ahmed | The set-up frames fly from the strip into their bins. | 1: two bell curves. 2: the cut-off drops where they cross. 3: a second person's cut-off; the population value |
| 10 | model | Ahmed | Seconds as a 3-D cloud, coloured by behaviour. | 1: one second flows left to right: eleven numbers → one score per behaviour → chances out of 100 |
| 11 | params | Ahmed | The rulebook file types out; three fields link to where they were born. | — |
| 12 | pixels | Yasmine | A camera frame burns away while its grid flies into the 468 points; chips name what is kept. | 1: "No video is stored." |
| 13 | ear | Yasmine | The six eye points, height and width; the eye closes and EAR falls live. | 1: 20 s of the set-up; pink under the cut-off |
| 14 | head | Yasmine | Two people's own normal yaw bands on one ruler. | 1: the same angle: normal for one, Distracted for the other. 2: hands and objects |
| 15 | cutoffs | Ammar | The Drowsy chance draws; each crossing of one line leaves an alarm tick in lane 1. | 1: the second line (thermostat); particles rain into lane 2's events |
| 16 | escalation | Ammar | The flat mesh face closes its eyes; the banner goes info → warning → critical on R's delays. | 1: the face is covered: `Unknown`, NULL |
| 17 | event | Ammar | The Black Box: 20 s of measurements arrive as particles. | 1: they fold into one events row. 2: the brief's 7-column export |
| 18 | lopo | Omar | A 6 × 6 grid of rounds and people; each left-out person's trials fly to their row; then all six with the range. | 1: the leaky split as a hollow marker |
| 19 | bootstrap | Omar | People redrawn with replacement; 2,000 replicates rain into the histogram; the range over people. | 1: the trials-redrawn range, too narrow |
| 20 | honest | Omar | Three panels: as sure as it says (groups sized by n). | 1: H1 counts per person, too few to decide. 2: H2 ratings, grey then each person's line; r within people |
| 21 | summary | Ahmed | Four questions, four answers: four cards with each presenter's pill, the question, one number from R and one line; dots settle into each number. | 1–3: the next card. 4: the closing rule |
| 22 | close | Ahmed | The goodbye: "Thank you.", the line, the four of us; the face closes its eyes. | — |
| B1–B8 | backup | — | Quiet: text and one chart each; "Ten frames become one row" (window) and the optional live Challenge are among them. | — |
