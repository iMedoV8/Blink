# Simulated measurements and window parity

[SIMULATOR and STAT-MODELS](../../docs/requirements.md) · [D-002 and D-011](../../docs/decisions.md)

1. Generate seeded sessions and outside rows with webcam-scale cues. Check missing
   measurements and the highest scoring object in test-simulate.R.
2. Use NO_HAND throughout training and replay. Export simulated, uncalibrated v0
   and check its closed-eye predictions in test-model.R.
3. Check the same hand-calculated window in test-model.R and test_window_features.py
   within 1e-9, including evidence older than the short window.

Use synthetic rows only. Preserve trial labels, held-out people and the eye closure logic.
