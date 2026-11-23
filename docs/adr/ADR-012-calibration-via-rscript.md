# ADR-012: Personal calibration runs R through an Rscript subprocess

- **Status:** Proposed (2026-11-23)
- **Deciders:** App lead, Statistics lead

## Context
Personal calibration fits a Gaussian mixture and a robust covariance. By D-002, that is R's job, and it is needed during a live session.

## Decision
After the calibration steps, Python runs `Rscript r/blinkstats/inst/scripts/calibrate.R --db ... --session ...`, passing arguments as a list with no shell. R reads the samples, writes a `calibrations` row, and prints one JSON line. Exit codes: 0 accepted, 2 insufficient, 1 error. There is a 30-second timeout (ICD §4).

## Alternatives considered
- A plumber HTTP service: a long-running process and more moving parts, for one call per participant.
- Fitting the mixture in Python: breaks D-002.

## Consequences
R must be installed on the study laptop. A failure falls back to population parameters, without crashing.
