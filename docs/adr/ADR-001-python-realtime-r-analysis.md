# ADR-001: Python for real time, R for statistics

- **Status:** Accepted (D-001, 2026-11-23)
- **Deciders:** Team

## Context
The brief names Python and OpenCV for detection and allows R for analysis. The course requires R for statistical work. Real-time face and hand landmarks and object detection exist as mature libraries only in Python (MediaPipe, Ultralytics).

## Decision
Python does capture, detection, alerts and logging in real time. R does the statistical analysis.

## Consequences
- Two languages need a clear contract between them (ADR-002, ICD).
- Each side is tested separately, plus agreement tests where both implement the same calculation.
