# Choreography: how every slide moves

The motion plan for the deck (spec 031). The look is in [DESIGN.md](../DESIGN.md), "The presentation deck". Every number comes from `data/numbers.js` (`BLINK_NUMBERS`); a slide never computes a statistic. A **beat** is one press of →; beat 0 plays when the slide opens.

## The motion language (all slides)

| Rule | What it means |
|---|---|
| **Data arrives the way it was made** | Frames fall from the strip into histograms; people step out of the ring to be tested; bootstrap replicates rain into their histogram. The animation *is* the method. |
| **One authored moment per slide** | Each slide has one signature move (column "Signature" below). Everything else enters quietly: text rises 24 px out of a 10 px blur, 0.9 s, `expo.out`, 0.08 s stagger. |
| **The number token** | The personal cut-off (`setup.people[0].cutoff`) is drawn as a pill in Roboto Mono. It is born on slide 4 and reappears on slides 6, 8, 11 and 19, always flying in from where it was last seen. |
| **Blink between speakers** | Lids close over the slide (0.38 s, `power3.in`), the next act's name and speaker hold for 1 s on ink, the lids open (0.6 s, `expo.out`). The strip's trace dips at the same moment. |
| **Within one speaker** | The old slide drifts up 30 px and blurs out (0.35 s) while the new one builds. |
| **The strip is alive** | The eye-openness trace (`ear.trace`) scrolls slowly under every slide like a monitor; the current act is lit; every face blink and every transition dips it. |
| **Calm** | Nothing flashes; no bounce; no spin for its own sake. Reduced motion and `?print` show each slide's final frame. |

## Slide by slide

| # | id | Speaker | Signature (beat 0 unless noted) | Beats → |
|---|---|---|---|---|
| 1 | title | Ahmed | 468 points fly in from a scattered cloud and lock into the face, eyes first; the eye outlines draw; the halo rises; the face blinks and the strip dips with it. "Blink" rises letter by letter. | — |
| 2 | problem | Ahmed | A warning band ("Drowsy") slams in; a guessed cut-off `0.25` appears as a hand-written number and **cracks into fragments** that fall into the strip. | 1: the six labels + `Unknown` line up as chips |
| 3 | boundary | Ahmed | The stage splits: Python (measure) left, R (decide) right; `params_v1.json` travels as a card across the split. | 1: "Not one hand-picked number" stamps; 2: the three-part architecture draws |
| 4 | setup | Ahmed | **The 114 set-up frames rise out of the strip as dots and fall into their bins**, stacking into the histogram. | 1: the two fitted curves draw; 2: the cut-off drops where they cross and the token is born; 3: the token flies down to the number line; P02 and the population cut-off join it |
| 5 | model | Ahmed | 600 one-second windows (`model.points`) as a 3-D cloud slowly turning; the six states separate into coloured clusters. | 1: one window is picked; its eleven features pour into six bars that always fill exactly 100 % |
| 6 | params | Ahmed | The params file types itself out; each field glows and names the R function that wrote it. | 1: the file is deleted → the screen shows `UNCALIBRATED` (fail closed) |
| 7 | pixels | Ammar | A camera frame (drawn, no face photo) dissolves into the 468 points; "no video is stored": the frame burns away, the numbers stay. | — |
| 8 | ear | Ammar | Close-up 3-D eye: the six points, two vertical and one horizontal distance stretch; the eye closes and EAR falls live on a gauge. | 1: the real 20 s trace (`ear.trace`) plays with the personal cut-off line |
| 9 | head | Ammar | The face turns: yaw and pitch axes measured against *your* normal (a z-score ring). | 1: hand-to-ear distance; 2: drawn phone and cup boxes |
| 10 | window | Ammar | ~10 frames per second stream in as ticks and **collapse into one row of eleven numbers per second**. | 1: "the unit is never the frame" stamps |
| 11 | cutoffs | Yasmine | `cutoffs.trace` draws; one cut-off makes alarms flicker (count ticks up); two cut-offs make clean events. | 1: the two-cut-off band appears and the alarms merge into events |
| 12 | escalation | Yasmine | A rebuilt Blink Live band goes INFO → WARNING → CRITICAL on `escalation` timings. | 1: a hand covers the face → `Unknown`, "never Normal, never 0" |
| 13 | event | Yasmine | The episode **folds into one `events` row** that slides into the table. | 1: the 7-column export row; 2: the Black Box: the 20 s behind it |
| 14 | lopo | Omar | `lopo.n_people` people on a ring; one steps out, the rest train (lines), it is tested; repeat for each. | 1: the leaky split: a person's frames leak into training and the accuracy inflates |
| 15 | bootstrap | Omar | People resampled with replacement (tokens duplicate or vanish); **2,000 replicates rain into a histogram**; the 95 % bracket locks. | 1: the wrong unit: the narrower naive interval beside it |
| 16 | reliability | Omar | Trials fly into probability bins; the dots settle against the diagonal with their intervals. | 1: Brier score vs no-skill |
| 17 | hypotheses | Omar | H1: paired lines per person (personal vs population false alarms). | 1: H2: a pooled cloud misleads, then per-person lines reveal the within-person link |
| 18 | challenge | Omar + doctor | Live Blink Lab panel (L); otherwise the replay: 8 tries, the exact interval and the Beta posterior narrowing after each. | each → is one try |
| 19 | close | Ahmed | The token replays its whole journey in 3 s across a mini map of the talk; the limits appear; **the face closes its eyes**. | — |
| B1–B6 | backup | — | Quiet: text and one chart each, no signature move. | — |

## Build order (also the cut order)

1, the blink transition and the strip → 4 → 14–15 → 5 → the rest. Claude builds every slide (team lead, 12 Dec: "do it all yourself").

## Particles everywhere (team lead, 12 Dec: "increase these kind of animations")

The particles on slides 1 and 4 are the deck's strongest moment, so **every slide with data gets one particle move**, built with `particles.js` (`BLINK.swarm`, `BLINK.textPoints`, `BLINK.seeded`). Rules: a particle is always *a real unit* (a frame, a trial, a person, a replicate, one percent of probability), never decoration; counts come from `BLINK_NUMBERS`; particles that carry data land where a chart then draws on them.

| # | id | Particle move |
|---|---|---|
| 2 | problem | The guessed `0.25` shatters into its own pixels, which fall into the strip; beat 1 they rise again and condense into the seven state chips. |
| 3 | boundary | Python's side streams measurement particles across the split; R condenses them into the params card; the card flies back. |
| 5 | model | 600 windows (one particle each, 3-D) start as one grey cloud and separate into the six coloured states; beat 1: **100 particles = 100 %** pour into the six bars in proportion to the example's probabilities. |
| 6 | params | Beat 1: the file's text shatters into particles that fall into the strip; `UNCALIBRATED` remains. |
| 7 | pixels | A drawn camera frame (a grid of cells, no face) breaks into particles that fly into the 468 face points. |
| 8 | ear | A comet of particles draws the 20 s trace; where it dips below the cut-off the particles turn pink. |
| 10 | window | Frames stream along a conveyor, ten per second; each second's ten particles condense into one row of eleven numbers. |
| 11 | cutoffs | Each single-cut-off crossing throws a spark burst (one alarm); with two cut-offs the sparks merge into the events. |
| 13 | event | The 20 s of measurements (one particle per row) fold into the single `events` row. |
| 14 | lopo | Each person is a cloud of their trials; one cloud steps out, the others stream into the model, the tested trials turn right or wrong (count = R's accuracy × trials). |
| 15 | bootstrap | People tokens are drawn with replacement; then **2,000 replicate particles rain into their histogram**. |
| 16 | reliability | The trials fly into their probability bins, stack, and resolve into each bin's dot and interval. |
| 17 | hypotheses | H2's ratings arrive as one pooled grey cloud, then each person's particles take their colour and their own line. |
| 18 | challenge | Each try is a particle that drops into a "right" or "wrong" column; the posterior narrows. |
| 19 | close | Every particle of the talk gathers into the face; the face closes its eyes. |
