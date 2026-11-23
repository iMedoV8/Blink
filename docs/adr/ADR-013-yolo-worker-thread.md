# ADR-013: YOLO11n on its own thread at 5 Hz (licence noted)

- **Status:** Proposed (2026-11-23), to confirm by spikes S2 and S5
- **Deciders:** Vision lead

## Context
Object detection is the most expensive step: about 56 ms per image on CPU according to Ultralytics' documentation, still to verify. Objects such as phones, cups and food move slowly compared with the eyes.

## Decision
Run YOLO11n (COCO weights) on a dedicated thread on every third frame, about 5 Hz. The features use the latest result; results older than two object periods count as absent. Model weights are downloaded once at setup and verified by checksum; runtime makes no network calls.

## Licence
Ultralytics YOLO is AGPL-3.0. That is acceptable for a private educational project. If the code is ever distributed or published as a service, this decision must be revisited (risk R-18).

## Consequences
The eye path stays at full frame rate; object evidence lags by up to about 200 ms, which is acceptable for behaviours that last seconds.
