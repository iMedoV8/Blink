# ADR-015: Deploy the multinomial logistic model; random forest as benchmark

- **Status:** Proposed (2026-11-23), linked to OQ-16
- **Deciders:** Statistics lead

## Context
ADR-002 requires the deployed model to be exportable as numbers. A multinomial logistic model is a small set of coefficients. A random forest is hundreds of trees.

## Decision
Deploy the multinomial logistic emission model (Methods Spec §5). Fit a random forest under the same leave-one-participant-out cross-validation and report it as a benchmark. Revisit only if the forest is clearly better.

## Consequences
The deployed model is interpretable, which supports Black Box explanations. Any performance gap to the forest is reported honestly.
