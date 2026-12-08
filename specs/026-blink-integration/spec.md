# Blink Lab and report integration

Branch task/analysis-blink-integration. Plan phases 2 and 6.

Reuse the existing dashboard and Quarto branches on current main. Blink Lab reads the Live database by default. An explicit database and results path support isolated simulations. Live, Analysis, Black Box and Results use the Pencil layouts. Export the selected session as a PDF. The paper and Results use the same R results and identify simulations.

| Requirement | Source | Acceptance |
|---|---|---|
| DASHBOARD, ANALYSIS | [Requirements](../../docs/requirements.md) | Shiny tests and a browser session with seeded SQLite |
| ACCURACY, CONFIDENCE, CONDITIONS, FATIGUE-STUDY | [Requirements](../../docs/requirements.md) | Full R pipeline, known lighting difference, and simulated within-person change |
| BLACK-BOX, CHALLENGE | [Requirements](../../docs/requirements.md) | Session PDF and live challenge scoring |

D-002 keeps statistics in R. D-020 governs held-out results and both hypotheses. The dataset and report outputs stay local. The volunteer study remains governed by D-019 and open questions.
