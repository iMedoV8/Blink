# Reference-led Live and Lab interface

Apply the supplied Blink Live HTML mock’s visual direction to the real Blink Live window and Blink Lab dashboard, including an optional guided tour. Keep the real camera feed and the values already supplied by the detector or read from SQLite; do not introduce simulated values or simulated controls into either product screen.

## Requirements and decisions

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| [SCREEN-WARNING](../../docs/requirements.md) | [docs/requirements.md](../../docs/requirements.md) | Existing severity states remain clear in the refreshed band; focused UI tests cover presentation. |
| [DASHBOARD](../../docs/requirements.md) | [docs/requirements.md](../../docs/requirements.md) | Live and Lab continue to show current state, history, probabilities, events, and warning status using saved/live data. |
| [MONITORING](../../docs/requirements.md) | [docs/requirements.md](../../docs/requirements.md) | The camera remains the Live background and warning/state panels remain legible above it. |

**Decisions relied on**: D-002 keeps decisions and cut-offs in R; D-005 keeps SQLite as the data source; D-009 calls for a simple prototype. Visual direction follows the user's supplied HTML reference.

**Plan phase**: Phases 1 and 2 — exit evidence remains the plan's existing acceptance: all six behaviours tried live and analyses working on simulated data.

## Gaps found

- None. This is a UI and help update to existing screens. The tour will explain real app features without acting out states or inserting fake detection results. Lab will show its saved numeric measurements because it does not store camera video or face landmarks.

## Key Entities

- **Live result**: the current detector result with state, probabilities, alert level, elapsed time and measurements.
- **Lab observation and event**: rows read from SQLite and displayed without additional statistical computation in Shiny.

## Success Criteria

- **SC-001**: Blink Live retains the camera, warning, state evidence, six probabilities, recent events, recording strip and keyboard controls.
- **SC-002**: Blink Lab retains the Live/Analysis/Black Box/Results navigation and continues reading current records from SQLite.
- **SC-003**: Both interfaces share the supplied reference's dark, restrained visual language and use semantic state/severity/channel colors.
- **SC-004**: Missing values remain displayed as an em dash; no mock/sample data or classification behavior is introduced by the visual update.
- **SC-005**: Users can open a Bli-led guided tour in Live and Lab, move through the screens' real features, and close it without changing the session. The Live tour highlights the camera, current state, six probabilities, events, recording strip, pipeline, and warning band in turn.

## Assumptions

- The user's direct visual direction supersedes the previous light-only Lab presentation in DESIGN.md.
- The reference HTML is a visual mock; its tour and generated values are not runtime requirements.
- The Live screen remains camera-first and Lab remains a data dashboard.
