# ADR-010: PySide6 for the desktop window

- **Status:** Proposed (2026-11-23)
- **Deciders:** App lead

## Context
Blink Live needs a multi-panel window (video, state card, probability bars, sparklines, event list), several study screens, and accurate key timing for the PVT.

## Decision
Use PySide6 (Qt for Python, LGPL). Worker threads communicate with the UI through Qt signals.

## Alternatives considered
- An OpenCV `imshow` overlay: fastest for an MVP, but poor for forms and multiple screens. It is kept as an optional debug view.
- A web UI: adds a server and browser latency; Shiny already covers the web dashboard.

## Consequences
One more framework to learn. The PVT must run with rendering paused to keep timing accurate (SDD §7.1).
