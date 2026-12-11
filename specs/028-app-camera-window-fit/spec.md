# Blink Live camera choice and window fit

**Branch** `task/app-camera-window-fit` · **Created** 2026-12-10

## User scenarios and testing

- When macOS exposes a laptop webcam and an iPhone camera, the operator can start Blink Live with `--camera-device "MacBook Air Camera"`. Blink opens the exact named device. If it is unavailable, the window reports the problem. Numeric capture indices are supported for older OpenCV versions.
- When Blink Live opens on a smaller display, its initial window, including the title bar, fits within the screen area available to apps. The camera preview remains sized by the window.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| MONITORING | [Requirements](../../docs/requirements.md) | Tests for choosing a camera by name and fitting the window to a small display |
| SCREEN-WARNING | [Requirements](../../docs/requirements.md) | The fitted window keeps the warning band and acknowledge control visible |

[D-002 and D-012](../../docs/decisions.md) govern the camera worker and the existing decision path. This fix follows the Live window and camera wiring in [Phase 1](../../docs/PROJECT_PLAN.md#11-the-phases). Tests substitute cameras and images. The desktop check uses a stationary demo and saves no video.

## Success criteria

- Blink continues with the explicitly selected webcam even if the phone appears earlier in the camera list.
- A small-screen test verifies the window bounds before and after displaying a camera-sized image.

[Small-screen screenshot with synthetic input](../../docs/screens/live-window-fit.png)
