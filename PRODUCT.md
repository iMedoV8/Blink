# Product

<!-- impeccable:product-schema 1 -->

The product facts the Blink design follows. The screens themselves are in `DESIGN.md`; the system is described in `docs/design.md`.

## Platform

web

(Desktop screens: a PySide6 window, Blink Live; an R Shiny dashboard, Blink Lab; Quarto reports in HTML and PDF; all on one laptop at 1920×1080.)

## Users

- **The operator:** a team member running a study session or the demo. Starts and stops sessions, runs the personal set-up, prompts the acted trials, types the sleepiness ratings, flags bad trials, scores Challenge tries. Reads the window at a glance while watching the volunteer.
- **The volunteer:** sits in front of the laptop camera for about 40 minutes. May or may not see the Live window; when they do, they see everything, warnings included.
- **The professor and examiners:** watch the 10-minute demo (the window and the projected dashboard), test the system in Challenge Mode, and read the paper.
- **The team:** reads Blink Lab to check analyses, the Black Box of any event, and the results.

## Product Purpose

Blink is a university Advanced Statistics project: a webcam driver-monitoring prototype that recognises Normal, Drowsy, Distracted, Using Phone, Eating and Drinking (or `Unknown` when no face is seen), warns on screen, logs every event, and analyses the logs in R. Success is a study whose every number is honest and a demo where anyone can see why each warning happened.

## Positioning

Every decision Blink makes is a statistical decision: each rule the live app uses is estimated in R, each driver gets a personal set-up, the confidence is checked (reliability chart), and accuracy is tested on people the model never saw.

## Operating Context

- One laptop, seated and stationary, two lighting set-ups (bright and dim); the screen's own light reaches the volunteer's face.
- Keyboard-driven during sessions: S start/stop, C set-up, T trials, K sleepiness rating, X flag a trial, 1–6 Challenge result, M mute.
- The demo runs with Wi-Fi off; everything (fonts included) must be on the laptop.

## Capabilities and Constraints

- Labels exactly as the brief writes them: `Normal`, `Drowsy`, `Distracted`, `Using Phone`, `Eating`, `Drinking`, plus `Unknown`.
- Warnings escalate INFO → WARNING → CRITICAL; sound for serious warnings, mutable.
- Without a valid params file the app shows `UNCALIBRATED`; the params version is always visible.
- No video is stored; participants are codes (`P01`); no names anywhere.
- The screens must be buildable with PySide6 (Qt stylesheets), Shiny (bslib) and Quarto/ggplot2.

## Brand Commitments

- Name: **Blink**. Parts: Blink Live (window), Blink Lab (dashboard).
- Character: a careful measuring instrument: calm, precise, honest about uncertainty.
- Nothing may claim or look like Blink is a safety device.

## Evidence on Hand

No real data, results or accuracy figures exist yet. Every number shown in a design is example data and is labelled so.

## Product Principles

1. Show the evidence, not just the verdict: probabilities, intervals and the number of people sit beside every claim.
2. Uncertainty is visible: `Unknown` and `UNCALIBRATED` are first-class states, never hidden.
3. Calm escalation: a warning gets more insistent with time, never theatrical.
4. Simple enough to build by hand: every screen can be rebuilt from DESIGN.md without the design tool.

## Accessibility & Inclusion

- Colour is never the only signal: every state carries its name and an icon.
- Behaviour colours must stay distinguishable for colour-blind viewers.
- No flashing: the CRITICAL pulse stays under one cycle per second at low contrast (volunteers are asked about photosensitive epilepsy).
- Text contrast at least 4.5:1; readable when projected.
