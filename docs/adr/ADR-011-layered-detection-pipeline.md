# ADR-011: Layered detection pipeline (evidence → emission → HMM → calibration → events)

- **Status:** Proposed (2026-11-23)
- **Deciders:** Statistics lead, App lead

## Context
PROJECT_PLAN §3 lists separate statistical detectors per behaviour: GMM threshold, Mahalanobis, CUSUM, a classifier, an HMM. Run independently, they would conflict (two states at once with no shared probability), and each would need its own confidence.

## Decision
Organise detection in levels (Methods Spec §1.1):
1. Personalised evidence features: GMM-standardised EAR, P80 closure, PERCLOS, CUSUM, Mahalanobis D², interaction features.
2. One 6-class multinomial logistic emission model.
3. An HMM forward filter.
4. Per-state probability calibration.
5. Hysteresis event segmentation and the alert policy.

## Consequences
- Every statistical method in the plan keeps a role, and they combine into one coherent probability per state, which is the logged confidence.
- Personalisation is isolated in Level 1, which makes H1 a clean comparison (personal against population Level 1 parameters, all else equal).
- The full pipeline must exist twice (Python live, R replay) and be kept identical by agreement tests (TEST-PYTHON-R-MATCH-1).
