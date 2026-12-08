# Blink Live handoff and demo tools

Branch task/analysis-blink-integration. Plan phases 3 and 7.

The Live app accepts a database and params path. Missing or invalid parameters fail closed. Replay reads saved observations and plays them at their recorded cadence. Challenge saves one attempt per label key; the dashboard computes the score in R. KSS prompts are tied to the last acted trial, with slots at the start of the drive and every five minutes through minute 15.

| Requirement | Source | Acceptance |
|---|---|---|
| STAT-MODELS, MONITORING | [Requirements](../../docs/requirements.md) | Explicit paths and invalid params checked through the CLI |
| CHALLENGE, BLACK-BOX | [Requirements](../../docs/requirements.md) | One try per key and read-only replay of timestamped measurements |
| FATIGUE-STUDY, CALIBRATION | [Requirements](../../docs/requirements.md) | Four timed prompts after trials, no early prompts, and 23 seconds of setup |

D-002 governs the params handoff. D-010/D-021 govern the study. Use Pencil Live layout C. The Ready mock conflicts with the written launch lifecycle, so the existing launch and quit controls apply pending a team decision.
