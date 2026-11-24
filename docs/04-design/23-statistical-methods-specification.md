# Algorithm & Statistical Methods Specification

| | |
|---|---|
| Document ID | BLK-DOC-23 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Statistics lead |
| Reviewers | Vision lead, App lead |
| Related | [ICD](22-interface-control-document.md), [params.schema.json](params.schema.json), [SAP](../05-research/28-statistical-analysis-plan.md), [Literature Review](../01-initiation/05-literature-review.md), [ADR-011](../adr/ADR-011-layered-detection-pipeline.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

## 1. Purpose and structure

This document defines, mathematically, every measurement and every statistical model Blink uses. For each it gives:
- the **definition**
- its **assumptions**
- **who computes it** (Python measures; R estimates, D-002)
- the **parameters exported** (ICD §2)
- the **validation test** that proves the implementation correct

The hypothesis tests of the study are in the [SAP](../05-research/28-statistical-analysis-plan.md); this document covers detection and the metric definitions the SAP uses.

### 1.1 The layered pipeline (ADR-011)

```mermaid
flowchart TB
  L0[Level 0 - Measurements, per frame<br/>EAR, MAR, head pose, gaze, hand and object distances] --> L1
  L1[Level 1 - Personalised evidence features<br/>GMM-standardised EAR, P80 closure, PERCLOS,<br/>blink and yawn statistics, CUSUM, Mahalanobis D², interaction features] --> L2
  L2[Level 2 - Emission model, per 1-s window step<br/>6-class multinomial logistic → P state given features] --> L3
  L3[Level 3 - HMM forward filter<br/>smoothed posterior over 6 states] --> L4
  L4[Level 4 - Probability calibration<br/>Platt or isotonic per state → confidence] --> L5
  L5[Level 5 - Event segmentation and alert policy<br/>hysteresis, minimum durations, escalation]
```

Personalisation enters at Level 1: each driver's own baseline turns raw measurements into standardised evidence. The emission model, the HMM and the calibration map are shared across people and estimated on Group T. H1 compares the full pipeline with **personal** Level 1 parameters against the same pipeline with **population** Level 1 parameters.

## 2. Level 0 — Measurements (Python)

Landmark indices refer to the MediaPipe Face Landmarker 478-point topology. The commonly used index sets below are to be **confirmed in spike S4** before use.

### 2.1 Eye Aspect Ratio

For each eye with landmarks p1 (outer corner), p2, p3 (upper lid), p4 (inner corner), p5, p6 (lower lid):

$$\mathrm{EAR} = \frac{\lVert p_2 - p_6\rVert + \lVert p_3 - p_5\rVert}{2\,\lVert p_1 - p_4\rVert}$$

- Commonly used indices: right eye (33, 160, 158, 133, 153, 144); left eye (362, 385, 387, 263, 373, 380).
- Distances use 2D image coordinates in pixels; EAR is dimensionless.
- `ear_avg` is the mean over visible eyes; `NULL` if neither eye is visible (visibility below the landmark quality floor in `policy`).
- **Test:** TEST-DROWSINESS-1 computes EAR on a fixture of hand-placed landmarks against a hand-computed value (tolerance 1e-9).

### 2.2 Mouth Aspect Ratio

$$\mathrm{MAR} = \frac{\lVert m_{13} - m_{14}\rVert}{\lVert m_{61} - m_{291}\rVert}$$

This is inner-lip opening over mouth width (MediaPipe indices 13, 14, 61, 291). **Test:** TEST-DROWSINESS-6.

### 2.3 Head pose

OpenCV `solvePnP` (iterative) matches six 2D landmarks to a generic 3D face model:
- the six landmarks: nose tip 1, chin 152, right eye outer corner 33, left eye outer corner 263, right mouth corner 61, left mouth corner 291
- the camera matrix: focal length equal to the image width, principal point at the image centre, no distortion

The rotation vector is converted to Euler angles (yaw, pitch, roll) with the conventions in ICD §5. **Test:** TEST-DISTRACTION-1 projects a synthetic 3D model at known angles to 2D, then recovers the angles within 2°.

### 2.4 Gaze ratio

The iris centre is the mean of the iris landmarks (468–472 for one eye, 473–477 for the other; to confirm). For each eye:

$$g_x = \frac{(c - p_{\text{inner}})\cdot u}{\lVert p_{\text{outer}} - p_{\text{inner}}\rVert}, \quad u = \frac{p_{\text{outer}} - p_{\text{inner}}}{\lVert p_{\text{outer}} - p_{\text{inner}}\rVert}$$

g_y is defined analogously between the upper- and lower-lid midpoints. The two eyes are averaged. **Test:** TEST-DISTRACTION-2.

### 2.5 Hand and object geometry

- **Hand–mouth distance:** the minimum distance from any fingertip (MediaPipe hand landmarks 4, 8, 12, 16, 20) to the mouth centre, divided by inter-ocular distance.
- **Hand–ear distance:** the minimum fingertip distance to the nearer ear landmark (face mesh 234 / 454).
- **Object–mouth distance:** from the object box centre to the mouth centre, divided by inter-ocular distance.
- **Hand–object IoU:** intersection over union of the hand's landmark bounding box and the object box.

**Test:** TEST-PHONE-1 with synthetic boxes and points.

## 3. Level 1 — Eye evidence (R estimates, Python applies)

### 3.1 Personal EAR mixture (CALIBRATION)

During calibration, EAR samples $e_1,\dots,e_n$ come from steps with the eyes open and closed. They are modelled as a two-component Gaussian mixture:

$$f(e) = \pi\,\phi(e;\mu_c,\sigma_c) + (1-\pi)\,\phi(e;\mu_o,\sigma_o), \quad \mu_c < \mu_o$$

- **Estimation:** maximum likelihood by EM, `mclust::Mclust(e, G = 2, modelNames = "V")` (unequal variances).
- **Threshold** $t$ is the root, between $\mu_c$ and $\mu_o$, of

$$\pi\,\phi(t;\mu_c,\sigma_c) = (1-\pi)\,\phi(t;\mu_o,\sigma_o),$$

  which reduces to a quadratic in $t$. If $\sigma_c=\sigma_o$ it is linear.
- **Quality rating** (CALIBRATION-3):
  1. *Accepted* if valid n ≥ `n_min` (proposed 150 samples), ≥ 20 samples assigned to each component, and Ashman's $D = \sqrt{2}\,|\mu_o-\mu_c|/\sqrt{\sigma_o^2+\sigma_c^2} > 2$ (clean separation).
  2. Otherwise *insufficient*, and the population mixture is used.
- **Population mixture:** the same fit on pooled Group T calibration samples, after standardising each person by their open-eye median, then mapped back. A simple pooled fit is the fallback, recorded.
- **Exported:** `ear` = {closed_mu, closed_sd, open_mu, open_sd, closed_weight, threshold}.
- **Tests:** TEST-CALIBRATION-1 simulates mixtures with known parameters and requires recovery within 10% relative error for n = 300. TEST-CALIBRATION-2 gives too few closed samples and requires "insufficient".

### 3.2 Eye closure and PERCLOS (P80)

An eye is "closed" in the P80 sense when it is at least 80% closed relative to that person's range:

$$\text{closed}_t = \mathbb{1}\!\left[\,e_t \le \mu_c + (1-0.8)\,(\mu_o-\mu_c)\,\right]$$

$$\mathrm{PERCLOS}_t = \frac{\sum_{s\in W_t} \text{closed}_s\,\Delta_s}{\sum_{s\in W_t} \text{valid}_s\,\Delta_s}$$

- $W_t$ is the window of the last `window_s` seconds (60 s), and $\Delta_s$ the frame's duration from monotonic timestamps.
- Frames without a visible eye are excluded from both sums.
- PERCLOS is undefined (NULL) until the window holds at least 50% valid time.

**Exported:** `perclos.window_s`, `perclos.closure_fraction`. **Test:** TEST-DROWSINESS-3 uses synthetic EAR sequences with known closed fractions, including missing frames.

### 3.3 Blinks

A blink is a maximal run of `closed` frames, with total duration in [`blink.min_ms`, `blink.max_ms`], followed by open frames. Longer runs are closure candidates, not blinks.
- **Estimated:** `min_ms` and `max_ms` are the 1st and 99th percentiles of closed-run durations in the "blink normally" calibration step, pooled over Group T.
- **Per window:** the blink rate per valid minute and the mean blink duration.
- **Test:** TEST-DROWSINESS-2.

### 3.4 Yawns

A yawn is MAR above `mar_threshold` for at least `min_ms`.
- **Estimated:** the threshold is chosen in R as the MAR value that best separates labelled yawns from speech and chewing in Group T data, by maximising Youden's J on the ROC curve. `min_ms` is the 5th percentile of labelled yawn durations.
- **Test:** TEST-DROWSINESS-6.

### 3.5 CUSUM on the EAR deficit

Let $z_t = (\tilde\mu_o - e_t)/\tilde\sigma_o$ be the standardised drop of EAR below the personal open-eye level, where $\tilde\mu_o$, $\tilde\sigma_o$ come from 3.1. The one-sided upper CUSUM (Page 1954) is:

$$C_0 = 0, \qquad C_t = \max\bigl(0,\; C_{t-1} + z_t - k\bigr), \qquad \text{signal if } C_t > h.$$

- **k** is set to half the shift to detect fast (δ = 1 SD ⇒ k = 0.5).
- **h** is chosen so the in-control Average Run Length is $\mathrm{ARL}_0$ samples, the false-alarm budget. The proposal is one false signal per hour of normal driving at 15 Hz, i.e. ARL₀ = 54,000.
- **Autocorrelation:** EAR samples are autocorrelated, and blinks are frequent, legitimate excursions. So h is **calibrated by simulation**, not taken from independent-sample tables. Block-bootstrap Normal segments from Group T (block length ≈ 2 s), run the CUSUM, and search h by bisection until the mean run length matches ARL₀. The CUSUM statistic itself (not only its signal) is passed to the emission model as a feature.
- **Exported:** `cusum` = {k, h, arl0_samples, sample_hz}.
- **Test:** TEST-SIMULATOR-3 requires that on simulated in-control AR(1) data, the h found gives a simulated ARL within ±10% of the target.

## 4. Level 1 — Head and gaze evidence

### 4.1 Forward-looking distribution

During the "look at the road" calibration step, $x_t = (\text{yaw}, \text{pitch}, g_x)$ is modelled as multivariate normal $N(\mu, \Sigma)$.
- **Estimation:** robust, by the minimum covariance determinant (`robustbase::covMcd`, or `MASS::cov.rob`), so that a few glances do not inflate Σ.
- **Population version:** pooled over Group T, after centring each person on their own mean.
- **Exported:** `forward_pose` = {mean, cov}.

### 4.2 Look-away rule

$$D_t^2 = (x_t-\mu)^\top \Sigma^{-1} (x_t-\mu), \qquad \text{look-away}_t = \mathbb{1}\bigl[D_t^2 > \chi^2_{3,\,1-\alpha}\bigr]$$

- Under the in-control normal model, the frame-level false look-away rate is α (proposed α = 0.01, threshold 11.34).
- **Minimum duration:** a look-away becomes evidence for Distracted after it lasts longer than `min_ms`. This duration is chosen on Group T by maximising event-level F1 for Distracted subject to ≤ 1 false Distracted event per valid hour.
- **Features** passed to Level 2: $D_t^2$ (log-transformed) and the current look-away run length.
- **Exported:** `distraction` = {alpha, d2_threshold, min_ms}.
- **Test:** TEST-DISTRACTION-3 simulates in-control MVN data and requires a false look-away rate within the 99% binomial interval of α.

### 4.3 Head-pose category (brief's Head_Pose)

With standardised components $z_{\text{yaw}} = (\text{yaw}-\mu_1)/\sqrt{\Sigma_{11}}$ and $z_{\text{pitch}} = (\text{pitch}-\mu_2)/\sqrt{\Sigma_{22}}$:

| Condition | Category |
|---|---|
| $\lvert z_{\text{yaw}}\rvert \le z_{\text{side}}$ and $z_{\text{pitch}} \ge -z_{\text{down}}$ | Forward |
| $\lvert z_{\text{yaw}}\rvert \le z_{\text{side}}$ and $z_{\text{pitch}} < -z_{\text{down}}$ | Down |
| $\lvert z_{\text{yaw}}\rvert > z_{\text{side}}$ and $z_{\text{pitch}} \ge -z_{\text{down}}$ | Side |
| $\lvert z_{\text{yaw}}\rvert > z_{\text{side}}$ and $z_{\text{pitch}} < -z_{\text{down}}$ | Down/Side |

The proposed cut-off is $z_{\text{side}} = z_{\text{down}} = \Phi^{-1}(0.995) = 2.58$. The event category is the most frequent category during the event. **Test:** TEST-DISTRACTION-5.

## 5. Level 2 — Emission model

### 5.1 Window features

Every `hmm.step_ms` (100 ms), a feature vector is computed over the last `window_ms` (1000 ms) of valid frames. If less than 50% of the window is valid, the vector is `None` and the state is `Unknown`.

| Group | Features (names as in `emission_model.features`) |
|---|---|
| Eyes | `ear_z_mean` (EAR standardised by personal open level), `closed_frac`, `closed_run_ms`, `perclos`, `blink_rate`, `blink_dur_mean`, `cusum_stat` |
| Mouth | `mar_mean`, `yawn_active`, `chew_power` (MAR periodogram power in 1–2 Hz over the last 4 s) |
| Head and gaze | `log_d2`, `lookaway_run_ms`, `pitch_z`, `yaw_abs_z`, `pitch_drop_rate` |
| Hands and objects | `p_phone_obj` (max score of *cell phone*), `p_cup_obj` (max of cup/bottle/wine glass), `p_food_obj` (max over COCO food classes), `hand_ear_min`, `hand_mouth_min`, `obj_mouth_min`, `hand_obj_iou_max` |

### 5.2 Model

A multinomial logistic regression with Normal as the reference class:

$$P(S=k \mid x) = \frac{\exp(\beta_{0k} + \beta_k^\top \tilde x)}{\sum_{j}\exp(\beta_{0j} + \beta_j^\top \tilde x)}, \qquad \tilde x = (x - c)/s,\quad \beta_{\text{Normal}} = 0.$$

- **Estimation:** `nnet::multinom` with weight decay λ, on Group T windows labelled by the trial ground truth (Normal windows from rest gaps and Normal trials). Classes are weighted inversely to frequency.
- **Selection:** λ by leave-one-participant-out cross-validation (LOPO-CV) on multiclass log-loss.
- **Benchmark:** a random forest (`ranger`, 500 trees) under the same LOPO-CV. It is reported in the paper but not deployed unless OQ-16 decides otherwise.
- **Exported:** `emission_model` = {features, scaling c and s, intercepts, coefficients (6 × p), class_priors}.
- **Test:** TEST-DROWSINESS-7 requires the Python `emission_probs()` to equal R's `predict(type = "probs")` on 1,000 random vectors (max abs diff < 1e-9).

## 6. Level 3 — HMM forward filter

### 6.1 Model

- The hidden state $S_t \in \{1..6\}$ evolves as a first-order Markov chain with transition matrix $A$ ($a_{ij} = P(S_t=j \mid S_{t-1}=i)$) at step `hmm.step_ms`, and initial distribution π.
- The emission model gives posteriors $q_t(k) = P(S_t=k \mid x_t)$. These are turned into **scaled likelihoods** by dividing by the training class priors $\rho_k$: $\ell_t(k) \propto q_t(k)/\rho_k$ (the standard hybrid-HMM device).

### 6.2 Forward recursion

$$\alpha_1 \propto \pi \odot \ell_1, \qquad \alpha_t \propto (\alpha_{t-1}^\top A) \odot \ell_t, \qquad \textstyle\sum_k \alpha_t(k) = 1.$$

When $x_t$ is `None` (invalid window), the step only predicts: $\alpha_t = \alpha_{t-1}^\top A$. The displayed state is then `Unknown`, and no probabilities are logged for that step.

### 6.3 Estimating A

From Group T labelled sequences resampled to the step rate:
- Count the transitions $n_{ij}$.
- Smooth with a Dirichlet(1) prior, $\hat a_{ij} = (n_{ij}+1)/(\sum_j n_{ij} + 6)$.
- Check that the implied mean dwell time $1/(1-\hat a_{ii})$ steps matches the observed mean episode length per state. If they disagree by more than 25%, adjust the diagonal to the observed dwell time and renormalise. This is recorded.

**Exported:** `hmm` = {step_ms, initial, transition}. **Test:** TEST-PYTHON-R-MATCH-1 requires that the Python `HmmFilter` and R's reference implementation agree within 1e-6 on simulated sequences, including missing steps (RULES §2).

## 7. Level 4 — Probability calibration (CONFIDENCE)

For each state k, the filtered posterior $\alpha_t(k)$ is mapped by a one-vs-rest calibration function $g_k$ fitted on Group T LOPO-CV predictions; the results are then renormalised:

$$\hat p_t(k) = \frac{g_k(\alpha_t(k))}{\sum_j g_j(\alpha_t(j))}$$

- **Platt:** $g_k(p) = \sigma(a_k\,\mathrm{logit}(p) + b_k)$.
- **Isotonic:** a monotone step function by the pool-adjacent-violators algorithm, stored as knots (x, y) and linearly interpolated.
- **Choice:** the method with the lower LOPO-CV Brier score. If calibration makes Brier worse, `identity` is used.
- **Logged confidence:** $\hat p_t$ goes into `observations.p_*`, and the event maximum into `events.peak_posterior`.
- **Evaluation** (on Group E, SAP):
  - multiclass Brier score $\frac{1}{N}\sum_i\sum_k(\hat p_{ik} - y_{ik})^2$
  - reliability diagram with 5 equal-count bins and Wilson intervals per bin
  - expected calibration error (ECE)
- **Test:** TEST-CONFIDENCE-1 checks that the Python calibration equals R's on a grid. TEST-CONFIDENCE-2 simulates perfectly calibrated scores and requires ECE near 0 and a Brier score matching the analytic value.

## 8. Level 5 — Event segmentation

For each risky state k, an event:
- **opens** when $\hat p_t(k) \ge$ `enter_prob` continuously for `min_event_ms`, with its start backdated to the first step above the threshold
- **closes** when $\hat p_t(k) <$ `exit_prob` continuously for `min_gap_ms`
- has `exit_prob` < `enter_prob` (hysteresis)

Different states may have overlapping events (multi-label, CLASSIFY-3). Invalid steps neither open nor close an event. More than `min_gap_ms` of invalid time closes the event with a quality flag.

- **Estimated:** `enter_prob`, `exit_prob`, `min_event_ms` and `min_gap_ms` are chosen on Group T by grid search, maximising mean event-level F1 across states subject to ≤ 1 false event per valid hour.
- **Event matching:** an event is a true positive if it overlaps a ground-truth trial window of the same state by at least 50% of the shorter one.
- **Test:** TEST-CLASSIFY-4 (counted once, durations exact on synthetic posteriors); TEST-CLASSIFY-5 (incomplete at stop).

## 9. Policy parameters (design choices, not estimates)

Alert timing and sampling rates are **chosen**, not estimated. They are kept in the `policy` section of the params file, written by R from a reviewed configuration file. This way Python still contains no constants, and every choice is versioned and visible.

| Parameter | Proposed value | Rationale |
|---|---|---|
| `warning_after_ms` | 1500 | Escalate INFO → WARNING if the event persists past 1.5 s |
| `critical_after_ms` | 4000 | Escalate to CRITICAL after 4 s for `critical_states` |
| `critical_states` | Drowsy, Distracted | The two behaviours most directly tied to crash risk in the brief |
| `cooldown_ms` | 10000 | No new alert for the same state within 10 s of the last clearing |
| `observation_hz` | 10 | Logging rate (schema) |
| `object_hz` | 5 | YOLO rate (feasibility §3.2) |
| `visibility_floor` | 0.5 | Below this landmark visibility a measurement is NULL (to tune in spike S1) |

## 10. Offline replay detectors for H1 (R)

`replay_detector(obs, params, variant)` reruns Levels 1–5 in R on the stored observations:
- `variant = "personal"` uses each participant's accepted calibration
- `variant = "fixed"` uses the population parameters (OQ-02)

It writes `predictions` rows for every trial. The **trial-level prediction** is the state with the highest mean calibrated probability over the trial window, excluding the first 500 ms. It is `Unknown` if less than 50% of the window is valid. Latency is the time from trial start to the first event of the predicted state.

Agreement: TEST-PYTHON-R-MATCH-1 also checks that `replay_detector(variant = "personal")` reproduces the live app's logged posteriors for a recorded test session within 1e-6. This proves the offline comparison evaluates the same system that ran live.

## 11. Metric definitions (used by ACCURACY and the SAP)

| Metric | Definition | Unit |
|---|---|---|
| Confusion matrix | Counts of (true label, predicted label) over trials; `Unknown` is its own predicted column | trials |
| Accuracy | Correct ÷ trials (Unknown counts as wrong; also reported excluding Unknown) | — |
| Precision (k) | TP_k ÷ (TP_k + FP_k) | — |
| Recall (k) | TP_k ÷ (TP_k + FN_k) | — |
| F1 (k) | 2·P·R ÷ (P + R); undefined if P + R = 0 (reported as NA) | — |
| Macro average | Unweighted mean over the six states | — |
| False alerts per valid hour | Events not matched to a same-state trial ÷ valid hours of Normal time | 1/h |
| Detection latency | Event start − trial start for matched events; median and IQR | ms |
| Unknown rate | Trials predicted Unknown ÷ trials | — |
| Cohen's κ | $(p_o - p_e)/(1 - p_e)$ between annotators A and B | — |
| AUC | Area under the ROC of the Drowsy score, Drowsy versus Normal trials | — |

**Uncertainty:** 95% percentile intervals from a participant-clustered bootstrap, with B = 2000. Whole participants are resampled with replacement, with all their trials. If a resample has no trials of a class, that class metric is NA for that resample, and the number of such resamples is reported. **Test:** TEST-ACCURACY-3 checks interval coverage on simulated clustered data (93–97% over 1000 simulations).

## 12. Monte-Carlo simulator (SIMULATOR)

`simulate_session()` (implemented, `r/blinkstats/R/simulate.R`) is a semi-Markov generative model:
- **State sequence:** Normal sojourns are exponential, with a drowsiness hazard that rises linearly with session time (fatigue). Risky episodes have gamma-distributed durations.
- **Emissions:** EAR from open or closed Gaussian levels with a participant random effect, and blinks as a Bernoulli process. Head pose, MAR, hand and object features depend on the state. A share of frames has no face (`missing_prob`).

The simulator supports:
- known-truth tests of every analysis (RULES §2)
- recovery tests for 3.1, 3.5 and 6.3
- the H1 power analysis (SAP §9)

Planned extension: the simulator should emit at 15 Hz with `micro_events` and per-participant calibration samples, so that it exercises the whole pipeline.
