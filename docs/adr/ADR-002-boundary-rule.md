# ADR-002: Python measures, R decides how to decide

- **Status:** Accepted (D-002, 2026-11-23)
- **Deciders:** Team

## Context
The course rule says R performs every statistical and mathematical estimate, and ADR-001 keeps Python in the real-time loop. A detector needs thresholds, coefficients and probabilities at runtime.

## Decision
Every data-driven number that Python uses is estimated in R and delivered in one validated file, `models/params_vN.json`. That covers thresholds, coefficients, transition matrices and calibration maps. Policy choices such as alert timing also live there (Methods Spec §9), so Python holds no constants. Python only measures (EAR, angles, distances) and applies parameters.

## Consequences
- The JSON Schema in the ICD is the contract; both sides validate against it.
- Python fails closed to `UNCALIBRATED` when no valid file is present.
- The models must be exportable as numbers (ADR-015).
- An inspection test checks that no thresholds are hard-coded in Python (TEST-STAT-MODELS-3).
