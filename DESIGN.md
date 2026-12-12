---
name: Blink
description: A webcam driver monitor that reads like a sleep-study recording. Calm, precise, honest about uncertainty.
colors:
  ground-dark: "#060A12"
  column-dark: "#0F1726E0"
  strip-dark: "#0A0F17"
  camera-dark: "#060A12"
  rule-dark: "#8CAAD033"
  grid-dark: "#22304A"
  track-dark: "#1C2738"
  ink-dark: "#E6ECF5"
  ink-2-dark: "#9AA8BC"
  ink-3-dark: "#8494AB"
  ground-light: "#F4F6F9"
  column-light: "#FFFFFF"
  rule-light: "#D5DCE6"
  grid-light: "#E6EAF0"
  track-light: "#E3E8EF"
  ink-light: "#121A26"
  ink-2-light: "#4A5869"
  ink-3-light: "#647184"
  warn: "#E8A33D"
  warn-text-light: "#9A5B00"
  crit: "#E5484D"
  crit-pulse: "#EF6B6F"
  crit-text-dark: "#F0787C"
  crit-text-light: "#B42318"
  on-signal: "#111111"
  channel-ear-dark: "#7FAEF0"
  channel-yaw-dark: "#E4C27A"
  channel-pitch-dark: "#B9A3E3"
  channel-ear-light: "#2F6FC0"
  channel-yaw-light: "#A07214"
  channel-pitch-light: "#7656C2"
  behaviour-normal: "#009E73"
  behaviour-drowsy: "#CC79A7"
  behaviour-distracted: "#E69F00"
  behaviour-phone: "#D55E00"
  behaviour-eating: "#F0E442"
  behaviour-drinking: "#56B4E9"
  behaviour-unknown: "#8A8F98"
typography:
  state:
    fontFamily: "Atkinson Hyperlegible, sans-serif"
    fontSize: "56px"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.8px"
  heading:
    fontFamily: "Atkinson Hyperlegible (Live) / Inter (Lab, reports)"
    fontSize: "19px"
    fontWeight: 700
  text:
    fontFamily: "Atkinson Hyperlegible (Live) / Inter (Lab, reports)"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  small:
    fontFamily: "Atkinson Hyperlegible (Live) / Inter (Lab, reports)"
    fontSize: "12px"
    fontWeight: 600
  number:
    fontFamily: "Roboto Mono, monospace"
    fontSize: "15px"
    fontWeight: 400
  number-key:
    fontFamily: "Roboto Mono, monospace"
    fontSize: "29px"
    fontWeight: 400
rounded:
  none: "0px"
  panel: "18px"
  control: "12px"
  pill: "99px"
spacing:
  s-4: "4px"
  s-8: "8px"
  s-12: "12px"
  s-16: "16px"
  s-24: "24px"
  s-32: "32px"
  s-48: "48px"
components:
  banner-warning:
    backgroundColor: "{colors.warn}"
    textColor: "{colors.on-signal}"
    height: "72px"
    padding: "0 28px"
  banner-critical:
    backgroundColor: "{colors.crit}"
    textColor: "{colors.on-signal}"
    height: "72px"
    padding: "0 28px"
  banner-quiet:
    backgroundColor: "{colors.column-dark}"
    textColor: "{colors.ink-2-dark}"
    height: "72px"
    padding: "0 28px"
  prompt-band:
    backgroundColor: "{colors.ink-dark}"
    textColor: "{colors.ground-dark}"
    padding: "24px 28px"
  button-primary:
    backgroundColor: "{colors.ink-dark}"
    textColor: "{colors.ground-dark}"
    rounded: "{rounded.control}"
    padding: "12px 20px"
  badge-uncalibrated:
    backgroundColor: "#E8A33D24"
    textColor: "{colors.warn}"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
---

# Design System: Blink

The look of every Blink screen: **Blink Live** (the PySide6 window), **Blink Lab** (the Shiny dashboard) and the **Quarto** paper and session reports. The team agreed it from still images (RULES.md §8).

- **The design file:** `design/blink.pen` (open it in [pen.dev](https://pen.dev)).
- **Every screen as a picture:** `design/stills/`. No tool is needed to read them.
- **Which still shows what, and how to build each part by hand:** [design/README.md](design/README.md).
- **The product facts the design follows:** [PRODUCT.md](PRODUCT.md).

Every number in the stills is **example data, not a result**, and each still says so.

## Overview

**Blink reads like a sleep-study recording.** Each measurement is a named channel on a one-second grid (EAR, yaw, pitch), and the state is read off a stepped line, like the hypnogram a sleep lab uses. This **recording strip** is Blink's signature. It appears in the Live window, the Lab Live tab, the Black Box and the paper cover.

The character is **a careful measuring instrument**: calm, precise, honest about uncertainty. Every verdict sits next to its evidence: the probability, how long it has lasted, and the measurement behind it. `Unknown` and `UNCALIBRATED` are full states, never hidden. Nothing looks like a car dashboard or a safety device.

**One dark visual language for the app, one light language for print.** Blink Live and Blink Lab use the dark sleep-lab palette in the user-supplied Blink Live reference. This keeps the volunteer-facing window dim and gives the dashboard the same visual identity. The Quarto paper and session reports stay light for reading, projection and printing. Behaviour and measurement names keep their meaning across both palettes.

**Chosen layouts**
- **Blink Live, layout C:** the camera fills the window, with floating panels. The warning band is at the top, the state panel top-left, the probabilities and last events top-right, the recording strip at the bottom left, the shortcuts bottom-right and the status bar along the bottom.
- **Blink Lab, layout 2:** a dark navigation column on the left (Live, Analysis, Results). On each page, a structured context bar at the top shows the page name and then labelled fields (session, participant, set-up, params; or data, lighting, participant), with one control on the right to change them. Panels use the supplied reference's restrained translucent surface, rounded edges and soft backdrop blur; charts retain their scientific labels and use a dark canvas.

## Colors

The colour strategy is **restrained**: neutral grounds plus colour that always means something. Colour has exactly three jobs: **behaviour**, **severity** and **measurement channel**.

### Neutral (dark: Blink Live and Blink Lab · light: reports)

| Name | Dark | Light | Used for |
|---|---|---|---|
| ground | `#060A12` | `#F4F6F9` | Window or page background |
| column | `#0F1726` | `#FFFFFF` | Panels, the readout column, tables, the Lab context bar |
| strip | `#0A0F17` | `#FAFBFC` | Recording strip and status bar |
| camera | `#090D14` | n/a | Area behind the camera picture |
| rule | `rgba(140,170,220,.2)` | `#D5DCE6` | 1 px dividing lines and panel edges |
| grid | `#151E2C` | `#E6EAF0` | Chart grid lines |
| track | `#1C2738` | `#E3E8EF` | Empty part of a probability bar |
| ink | `#E6ECF5` | `#121A26` | Main text |
| ink-2 | `#9AA8BC` | `#4A5869` | Secondary text |
| ink-3 | `#8494AB` | `#647184` | Labels, units and column headers |

### Severity (warnings only)

| Name | Value | Rule |
|---|---|---|
| warn | `#E8A33D` | WARNING band fill. Text on it is `#111111` (8.8:1) |
| warn-text | `#E8A33D` dark / `#9A5B00` light | The word WARNING and amber text on a neutral ground |
| crit | `#E5484D` | CRITICAL band fill, text `#111111` (4.8:1) |
| crit-pulse | `#EF6B6F` | The second red of the CRITICAL fade, text `#111111` (above 4.5:1) |
| crit-text | `#F0787C` dark / `#B42318` light | The word CRITICAL on a neutral ground |

### Behaviours (Okabe–Ito, safe for colour-blind viewers)

| Behaviour | Colour | Icon (Lucide) |
|---|---|---|
| Normal | `#009E73` | `eye` |
| Drowsy | `#CC79A7` | `eye-off` |
| Distracted | `#E69F00` | `arrow-left-right` |
| Using Phone | `#D55E00` | `smartphone` |
| Eating | `#F0E442` | `utensils` |
| Drinking | `#56B4E9` | `cup-soda` |
| Unknown | `#8A8F98` | `circle-dashed` |

### Measurement channels

| Channel | Dark | Light |
|---|---|---|
| EAR (eye openness) | `#7FAEF0` | `#2F6FC0` |
| Yaw (degrees) | `#E4C27A` | `#A07214` |
| Pitch (degrees) | `#B9A3E3` | `#7656C2` |

### Named rules

- **The name, the icon and the colour go together.** A behaviour is never shown by colour alone.
- **`Unknown` is grey, never green.** Missing values are shown as `—`, never `0`.
- **Severity colours are for warnings only.** Amber and red appear only in the warning band, the alert column and the `UNCALIBRATED` badge.
- **Eating on light ground:** the yellow `#F0E442` gets a 1 px `#A39400` outline, because yellow on white is too faint.

## Typography

All three fonts are free (SIL Open Font License). Download them once from Google Fonts and keep them with the project, because the demo runs with Wi-Fi off.
- [Atkinson Hyperlegible](https://fonts.google.com/specimen/Atkinson+Hyperlegible): states, headings and Live text.
- [Roboto Mono](https://fonts.google.com/specimen/Roboto+Mono): every number.
- [Inter](https://fonts.google.com/specimen/Inter): text in Blink Lab, the reports and the paper.

### Hierarchy (sizes step by about 1.25 from 15)

| Role | Font | Size / weight | Example |
|---|---|---|---|
| State | Atkinson Hyperlegible | 56 / bold, tracking −0.8 | "Drowsy" in the state panel |
| Prompt to the volunteer | Atkinson Hyperlegible | 45 / bold | "Look straight ahead at the road" |
| Page title | Atkinson Hyperlegible | 29–36 / bold | "Analysis", "Black Box" |
| Banner message | Atkinson Hyperlegible | 29 / bold | "Drowsy: eyes closed for 1.8 s" |
| Key numbers | Roboto Mono | 29 / regular | `0.82  1.8 s  0.11` |
| Section heading | Atkinson (Live) / Inter (Lab) | 15 Live, 19 Lab / bold | "All six states" |
| Text | Atkinson (Live) / Inter (Lab) | 15 / regular | Labels, table text |
| Small | same | 12–13 / semibold | Column headers, units, captions. Nothing smaller than 11 |
| Numbers in tables | Roboto Mono | 14–15 | Times, probabilities, lengths |

### Named rules

- **Roboto Mono only for numbers**, never for labels or words: monospace is not used as decoration.
- **Headings are sentences**, not shouted capitals. The only all-caps words are the alert levels (`INFO`, `WARNING`, `CRITICAL`) and the badges (`UNCALIBRATED`, `REPLAY`).
- **No small label above a heading** (no "eyebrow"). The heading says it.

## Layout

- **Frames are drawn at 1920×1080.** Check them at 1280×800, and on a projector for the demo.
- **Spacing steps:** 4, 8, 12, 16, 24, 32, 48 px. Panels have 20–24 px padding. Sections in Blink Lab are 28–48 px apart. There is more space above a heading than below it.
- **Blink Live (layout C):**
  - Warning band 72 px.
  - Floating panels 24 px from the edges: state panel 440 wide; evidence panel 440 wide at the right.
  - Recording strip 1460×262 at the bottom left; shortcuts panel bottom-right; status bar 44 px.
  - When a study prompt shows, the prompt band sits under the warning band and the panels move down by its height.
  - The face area in the middle stays clear.
- **Blink Lab (layout 2):**
  - Navigation column 248 px.
  - Context bar: page title, then labelled fields divided by 1 px rules, then one action on the right.
  - Content padding 28×32.
  - Tables and charts are separated by space and rules, not boxes.
- **Reports:** A4 pages (drawn at 1240×1754) with 100–120 px margins. Body text is at most about 75 characters wide.

## Elevation & Depth

Use the supplied reference's subtle glass treatment for Live and Lab panels: `column` at about 88% opacity, a thin `rule` edge, and a 10 px backdrop blur. Keep depth understated; no heavy drop shadows. The camera feed remains visible behind Live's floating panels. Reports are flat and print-friendly.

## Shapes

Panels and warning bands use 16–20 px corners; buttons use 12 px; status badges are pills. Progress bars, data points, recording dots, landmark dots and reliability bins are fully round.

## Components

| Component | Look | Where |
|---|---|---|
| Warning band (Quiet, Info, Warning, Critical) | Full width, 72 px. Quiet: column fill with the wordmark and a status line. Info: column fill, info icon. Warning: amber fill. Critical: red fill. Black pictogram square on the left (the only icon in a tile), message in 29 bold, level line under it, sound state, black Acknowledge button. | Top of Blink Live; a 48 px version in the Lab Live tab |
| CRITICAL fade | The red band fades between `#E5484D` and `#EF6B6F`, 1.25 s per cycle (0.8 Hz), ease in-out. Only the band moves; never a flash, never the whole window. | Blink Live |
| State block | Behaviour icon (40) + state name (56); three numbers with labels (probability, how long, a measurement); a calibration line (badge + params version). | Live state panel, Lab Live tab |
| Probability row | Name, 8 px rounded bar on a `track`, value in mono. Only the leading state's bar takes its behaviour colour; the others are `ink-3`. | All six states |
| Event table | Fixed columns: Time, Behaviour (colour key + name), p, Length, Alert. Open events first, alert word in its severity colour. Rows divided by 1 px rules. | Live, Lab, Black Box |
| Recording strip | Last 65 s at 20 px per second, a grid every 5 s, the hypnogram (6 levels) above the EAR, yaw and pitch traces, gaps where the face was lost (labelled Unknown), the open event shaded, a white "now" line. | Live, Lab Live, paper cover |
| Prompt band | Inverted (light on dark): context line, instruction at 45 bold, timer in mono with a thin progress line. | Set-up, trials, sleepiness rating, Challenge |
| KSS scale | Nine 52 px square boxes, the chosen one filled `ink`; ends labelled "1 extremely alert" and "9 fighting sleep". | Sleepiness rating |
| Badges | Text on a 14% tint of its colour: `UNCALIBRATED` (amber), `REPLAY` (blue), "Personal set-up P03" (green). | State block, status lines |
| Key cap | Mono letter in a 1 px box, for keyboard shortcuts. | Shortcuts panel, buttons, Challenge |
| Context bar (Lab) | Page title, then fields: small label, value (mono for codes), grey meta line, each divided by a 1 px rule; one action on the right ("Change session", "Change scope"). | Every Lab page |
| Interval mark | 8 px square point and 3 px whisker on a 1 px axis, coloured by behaviour. | Analysis, Results |
| Wordmark | The symbol is an eye drawn from the six EAR landmark points; the word "Blink" in Atkinson Hyperlegible bold. "Lab" follows in regular grey on the dashboard. | Banner, Lab navigation, reports |

## Do's and Don'ts

**Do**
- Show the evidence beside every verdict: the probability, how long, and the measurement.
- Show the params version on every Live screen, and `UNCALIBRATED` whenever the values are not personal or not calibrated.
- Write the method, the interval and the number of people under every chart.
- Label every number in a mock or demo as example data.
- Use the guide's exact words for the volunteer: "Look straight ahead at the road", "Take a sip from the bottle".

**Don't**
- Don't use fake camera data, hard-coded probabilities, or sample events in the running app. Any screenshot or mock values must be labelled as examples.
- Don't use heavy shadows, flashing animation, or let decorative effects reduce text contrast.
- Don't put a small uppercase label above a heading, a coloured stripe down a box edge, or an icon inside a coloured tile (the warning band's black square is the only one).
- Don't flash anything. Only the CRITICAL band moves.
- Don't show `Unknown` in green or as Normal, and don't show a missing value as 0.
- Don't add a keyboard shortcut, a number or a behaviour that `docs/design.md` and the params file do not define.
- Don't show a real face. The camera picture in the stills is a synthetic landmark mesh.
