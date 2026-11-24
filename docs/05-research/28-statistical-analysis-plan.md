# Statistical Analysis Plan (Pre-registration)

| | |
|---|---|
| Document ID | BLK-DOC-28 |
| Version | 0.2 |
| Status | Draft — awaiting team review (to be frozen as v1.0 before Group E, tag `prereg-v1.0`) |
| Owner | Statistics lead |
| Reviewers | Whole team (second review required, RULES §3) |
| Related | [Study Protocol](27-study-protocol.md), [Methods Spec](../04-design/23-statistical-methods-specification.md), [RTM](../03-requirements/17-traceability-matrix.md) §3, [Literature Review](../01-initiation/05-literature-review.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure adapted from Gamble et al. (2017); sample size pending (phase 5) |
| 0.2 | 2026-11-24 | Drafted with Claude Code | Plain-language explanations added to every section; methods unchanged |

---

## 1. Administrative information

> **What this document is, in plain words:** the **Statistical Analysis Plan (SAP)** says, *before* we collect the main data, exactly which questions we will answer and which statistical methods we will use. Fixing it in advance (**pre-registration**) stops us from trying many analyses and reporting only the one that looks good. That is a common, often accidental, way studies mislead. Once frozen (Git tag `prereg-v1.0`), any change must be reported openly as a deviation.

| Item | Content |
|---|---|
| Study title | Blink: personalised, statistically calibrated webcam driver monitoring, a staged and real-fatigue evaluation |
| Protocol | [BLK-DOC-27](27-study-protocol.md) v0.1 |
| SAP version | 0.1 (draft). **v1.0 frozen before the first Group E session**; any later change is a documented deviation |
| Roles | Statistics lead (author), research & reporting lead (co-author), whole team (reviewers) `[TEAM TO FILL: names]` |
| Signatures | `[TEAM TO FILL]` at freeze |

## 2. Introduction

### 2.1 Background

See the [Literature Review](../01-initiation/05-literature-review.md). Common webcam drowsiness detectors use one fixed EAR threshold for everyone and report accuracy over correlated frames. Blink personalises thresholds, calibrates its probabilities, and evaluates on held-out participants, including against real fatigue.

### 2.2 Objectives and hypotheses

> **In plain words:** a **hypothesis** is a claim we test. **Confirmatory** hypotheses (H1–H3) are planned in advance, and we draw firm conclusions from them. **Exploratory** ones (H4) are interesting to look at, but treated as ideas for future work, not proof.

| ID | Type | Hypothesis |
|---|---|---|
| **H1** | Confirmatory (primary) | Personalised Level 1 parameters reduce **false Drowsy events per valid hour** compared with population ("fixed") parameters, **without** a reduction in Drowsy trial recall larger than the non-inferiority margin. |
| **H2** | Confirmatory (secondary) | Within participants, detected **PERCLOS** is positively associated with self-rated sleepiness (**KSS**) during the fatigue block. |
| **H3** | Confirmatory (secondary) | Participants with more **detected Drowsy time** in the fatigue block show a larger **slowing on the PVT-B** (post − pre). |
| **H4** | Exploratory | Trial-level accuracy is lower in **dim** light, at the **side** camera angle, and for participants wearing **glasses**. |

The brief's descriptive analyses (ANALYSIS) and accuracy metrics (ACCURACY) are pre-specified in §8.

## 3. Study methods

> **In plain words:** both detectors (personal and fixed thresholds) are run on **the same recordings**, so any difference comes from the thresholds, not from different people or sessions. That is called a **paired** comparison, and it is much more powerful.

| Item | Content |
|---|---|
| Design | Within-participant evaluation on held-out participants (Group E). The staged block is a crossover of behaviours (Williams square) × conditions (4×4 Latin square). The fatigue block is a single-arm repeated-measures design. |
| Allocation | Behaviour and condition orders assigned by participant number (protocol §6.1); no randomisation of people to treatments, since both detectors run on the same data (paired) |
| Framework | H1: superiority for false alerts plus non-inferiority for recall. H2/H3: association. H4: estimation. |
| Interim analyses | None. No Group E data is analysed before the last Group E participant is annotated. |
| Timing of final analysis | After all Group E sessions, double annotation and adjudication, and the export freeze (SHA-256 manifest) |
| Frozen inputs | `params_v1.json` (tagged before Group E); SAP v1.0; analysis code at a tagged commit |

## 4. Sample size

> **In plain words:** how many volunteers do we need? Too few, and a real improvement could be missed by bad luck. To find out, we use the **simulator**: R generates thousands of fake studies with a known 30% improvement, for different numbers of volunteers, and counts how often the analysis detects it. That share is the **power**. We pick the smallest number of volunteers that gives at least 80% power.

### 4.1 Method (fixed now)

**Simulation-based power analysis for H1** with `blinkstats::power_h1()` (SIMULATOR), using the Monte-Carlo simulator calibrated to Group T. For each candidate N in {6, 8, …, 20}, 1,000 simulated Group E studies are generated, and the full H1 decision rule (§7.1) is applied. Power is the proportion of simulations in which both H1 conditions hold.

**Assumptions** come from Group T data (not guessed):
- baseline false-alert rate under fixed parameters, λ₀
- between-participant variability of that rate, its negative-binomial dispersion
- the target rate ratio, **RR = 0.70** (a 30% reduction, `PROJECT_PLAN.md` §5C), with a sensitivity grid of 0.6 and 0.8
- Drowsy recall under both variants

**Rule:** choose the smallest N with power ≥ 0.80 at RR = 0.70, α = 0.05.

### 4.2 Result

`[TO BE FILLED in phase 5, before freeze]`: the table of power by N, and the chosen N. If the chosen N exceeds what the team can recruit, H1 is still tested, but the paper reports the achieved power and treats a non-significant result as inconclusive, not as evidence of no effect (OQ-13, R-05).

H2 and H3 are not powered separately. With N ≈ 10–12 participants and 6 KSS ratings each, H2 has limited precision, and H3 (one value per participant) is weak. Both are reported with intervals and interpreted cautiously.

## 5. Statistical principles

> **In plain words:**
> - A **95% confidence interval** is the range of plausible values for a result.
> - A **p-value below 0.05** means the result would be surprising if there were no real effect.
> - Testing several hypotheses raises the chance of a lucky "significant" result, so the **Holm correction** tightens the bar a little for each.
> - We always count **people or trials, never camera frames**: one person gives thousands of frames, but they are not thousands of independent pieces of evidence.

| Item | Rule |
|---|---|
| Significance level | Two-sided α = 0.05, except the non-inferiority bound in H1 (one-sided 0.025, i.e. the lower limit of a two-sided 95% interval) |
| Multiplicity | Confirmatory family H1, H2, H3, adjusted by **Holm**. H1's two conditions form one intersection–union test, so no adjustment within H1. H4 is exploratory: unadjusted intervals, labelled exploratory. |
| Estimates | Every estimate reported with a 95% interval and the number of participants and trials |
| Unit of analysis | Trial, event or participant; never the frame (RULES §3) |
| Clustering | Participant random effects or participant-clustered bootstrap (B = 2,000; seed recorded) |
| Exploratory analyses | Anything not in this SAP is labelled exploratory in the paper |
| Software | R ≥ 4.4 with renv-pinned packages: lme4, glmmTMB (negative-binomial GLMM), ordinal, rmcorr, pROC, exact2x2 (or `stats::mcnemar.test` with exact binomial), boot, yardstick, mgcv, survival, fitdistrplus, irr. Versions listed in the paper's appendix. |

### 5.1 Protocol deviations

Deviations from the protocol (§13 of the protocol) are tabulated. Trials marked as a deviation by the operator are kept in the primary analysis, labelled by their adjudicated true label, and excluded in a sensitivity analysis.

### 5.2 Analysis populations

> **In plain words:** an *analysis population* is just "whose data go into which analysis". For example, someone who skipped the second reaction test can't be used for the reaction-time question, but still counts for accuracy.

| Population | Definition | Used for |
|---|---|---|
| Evaluation set | All Group E participants with at least one completed staged block | H1, H4, ACCURACY |
| Fatigue set | Group E participants who completed ≥ 15 minutes of the fatigue block and ≥ 3 KSS ratings | H2 |
| PVT set | Group E participants with both PVT-B pre and post | H3 |
| All sessions | All sessions of all groups | ANALYSIS descriptive analyses (by group) |

## 6. Study population (reporting)

Report:
- recruitment and flow (a participant flow diagram: invited, consented, completed each block, withdrawn, with reasons)
- glasses (n)
- session start times
- room lux per condition
- calibration quality (accepted or insufficient) per participant

Demographics are **not** collected (data minimisation, DMP).

## 7. Analysis of hypotheses

### 7.1 H1 — personal versus fixed thresholds

> **In plain words:** does fitting the cut-off to each person reduce false alarms? We count **false Drowsy alarms per hour** while people were *not* asked to act drowsy, under both versions. A **negative-binomial mixed model** (a standard model for counts that gives each person their own baseline) estimates the **rate ratio**: 0.7 would mean 30% fewer false alarms. We also check that personal thresholds don't **miss** noticeably more real drowsiness (no more than 10 percentage points lower recall: the **non-inferiority margin**). H1 is supported only if both hold.

**Data:** the staged blocks of the evaluation set. Both variants are produced by `replay_detector()` on identical observations (Methods §10), with frozen `params_v1`.

**Outcome 1, false Drowsy events per valid hour:**
- *Exposure:* valid time during Normal trials and the rest gaps between trials (the time when the participant was not instructed to be drowsy).
- *False event:* a Drowsy event that does not overlap a Drowsy trial window, by ≥ 50% of the shorter one (Methods §8).
- *Model:* negative-binomial GLMM, `glmmTMB(false_events ~ variant + (1 | participant), offset = log(valid_hours), family = nbinom2)`. The estimate is the **rate ratio RR = personal / fixed** with a 95% Wald interval.
- *Fallback* if it does not converge: Poisson GLMM with an observation-level random effect. If that also fails, a paired participant-level comparison of rates with a participant-clustered bootstrap interval for the ratio of total rates.

**Outcome 2, Drowsy trial recall:**
- *Definition:* the share of Drowsy trials predicted Drowsy, at trial level (Methods §10).
- *Estimate:* the difference Δ = recall_personal − recall_fixed, with a participant-clustered bootstrap 95% interval.
- *Non-inferiority margin:* −0.10 (10 percentage points), chosen as the largest recall loss the team would accept for a 30% drop in false alerts.

**Decision rule:** H1 is supported if **upper 95% limit of RR < 1** AND **lower 95% limit of Δ > −0.10**.

**Secondary analyses for H1:**
- An exact McNemar test on paired trial-level correctness for Drowsy versus Normal trials.
- AUC of the Drowsy score (mean calibrated P(Drowsy) per trial) for Drowsy versus Normal trials under each variant, compared with the **DeLong test** (`pROC::roc.test`, paired).
- False Drowsy events per valid hour, plotted per participant (paired dot plot).

### 7.2 H2 — PERCLOS and KSS

> **In plain words:** when a person *says* they feel sleepier (KSS), are their eyes *measured* as more closed (PERCLOS)? We look at this **within each person** (repeated-measures correlation), because people differ a lot in their baseline. What matters is whether each person's own values move together.

**Data:** the fatigue set.
- For each KSS rating at time t, **PERCLOS** is averaged over the 5 minutes before t (valid time only). The minute-0 rating uses minutes 0–1 of the video plus the end of the break, or is excluded if there are fewer than 30 valid seconds.
- **Primary:** repeated-measures correlation `rmcorr::rmcorr(participant, perclos, kss)`, giving r_rm and its 95% interval. Supported if r_rm > 0 and its Holm-adjusted p < 0.05.
- **Secondary:** cumulative link mixed model `ordinal::clmm(factor(kss, ordered = TRUE) ~ perclos_z + (1 | participant))`, giving the odds ratio per SD of PERCLOS. A model with blink duration and yawn rate added is exploratory.
- **Secondary:** a linear mixed model `perclos ~ minute + (minute | participant)`, testing whether PERCLOS rises over the drive. Fallback: random intercept only.

### 7.3 H3 — detected drowsiness and PVT slowing

> **In plain words:** do people whom the camera saw as more drowsy during the drive also get slower on the reaction test afterwards? With only about 10–12 people, this is a rough check, so we report it with its uncertainty and don't over-interpret it.

**Data:** the PVT set.
- **Exposure:** the share of valid fatigue-block time in Drowsy events (live detector, personal parameters).
- **Outcomes:** the change in median reaction time (post − pre); the change in lapses (> 355 ms, OQ-01), where false starts are counted but not reaction times.
- **Primary:** Spearman correlation between the Drowsy time share and the change in median RT, with a 95% bootstrap interval. Supported if ρ > 0 and its Holm-adjusted p < 0.05.
- **Secondary:** the same with the change in lapses. A paired Wilcoxon signed-rank test of pre against post median RT (is there any slowing at all?), with effect size r.

### 7.4 H4 — conditions (exploratory)

> **In plain words:** is the system less accurate in dim light, at the side angle, or for people with glasses? A **mixed-effects logistic model** estimates how much each factor changes the chance of a correct answer, while allowing each person their own baseline.

**Data:** the evaluation set, all 24 trials per participant, under the live (personal) variant.
- **Model:** `glmer(correct ~ lighting + camera_angle + glasses + behavior + (1 | participant), family = binomial)`, giving odds ratios with 95% profile-likelihood intervals.
- **Fallback** for a singular fit: drop the random effect and use cluster-robust standard errors.
- Per-condition accuracy with Wilson intervals is shown descriptively.

## 8. Pre-specified descriptive and performance analyses (brief ANALYSIS, ACCURACY)

| Analysis | Method | Population |
|---|---|---|
| Behaviour frequencies and percentages | Event counts and % of valid time per behaviour; Wilson 95% intervals for proportions; χ² goodness-of-fit against the protocol's planned behaviour shares (staged block) | All sessions, by group |
| Number and duration of Drowsy and Distracted events per session | Counts per session; median duration with bootstrap 95% interval; candidate distributions (log-normal, gamma, Weibull) compared by AIC with `fitdistrplus` | All sessions |
| Phone, eating, drinking frequency | Events per valid hour with exact Poisson 95% intervals | All sessions |
| Time-based patterns | Heatmap of events by minute of session; GAM `mgcv::gam(event ~ s(minute) + s(participant, bs = "re"), family = binomial)` on 1-minute bins (fatigue block) | Fatigue set |
| Confidence distributions | Ridgeline or violin plots of `peak_posterior` by behaviour; Kruskal–Wallis with Dunn post-hoc (Holm) | All events |
| Session comparison | Negative-binomial GLM: events ~ session_type + condition + offset(log(valid_hours)); rate ratios | All sessions |
| Time to first Drowsy event in the fatigue block | Kaplan–Meier curve; Cox model with glasses (exploratory) | Fatigue set |
| Confusion matrix, accuracy, precision, recall, F1, macro averages | Trial level; participant-clustered bootstrap 95% intervals; Unknown as its own column | Evaluation set |
| Calibration of confidence | Multiclass Brier score; reliability diagram (5 equal-count bins, Wilson intervals); ECE | Evaluation set |
| Detection latency | Median and IQR per behaviour, from trial start | Evaluation set |
| Annotation agreement | Cohen's κ (A against B) with 95% interval, overall and per behaviour | All annotated trials |

## 9. Missing data

> **In plain words:** what we do when something is missing, decided now so we can't choose later whatever helps the results. For example, a trial where the face wasn't visible counts as *wrong* in the main analysis: the strict choice.

| Situation | Handling |
|---|---|
| Trial predicted Unknown (less than 50% valid window) | Primary: counted as incorrect. Sensitivity: excluded. The Unknown rate is reported. |
| Missing KSS rating | Available-case analysis (rmcorr and clmm handle unbalanced data); the number missing is reported |
| Missing PVT pre or post | Participant excluded from H3; the number is reported |
| Participant withdraws consent | All their data deleted and excluded; counted in the flow diagram |
| Session stopped early | Data up to the stop are used; populations per §5.2 |

No imputation is planned; the amount of missing data is expected to be small and mostly non-informative. If more than 20% of fatigue-block KSS ratings are missing, a multiple-imputation sensitivity analysis is added and labelled exploratory.

## 10. Sensitivity analyses

> **In plain words:** we repeat the main analysis with slightly different reasonable choices. If the conclusion stays the same, it is robust; if it changes, we say so.

1. Excluding operator-marked deviation trials.
2. Using annotator A's labels instead of adjudicated labels.
3. Event-matching overlap at 30% and 70% instead of 50% (H1 outcome 1).
4. Excluding participants whose calibration was insufficient (H1).
5. H1 with the random-forest emission benchmark instead of the deployed model (exploratory).

## 11. Reporting

- Results follow §7–§8 in order, with every pre-specified analysis reported, including null results.
- A table of deviations from this SAP, each with its reason.
- The paper states the achieved power for H1 at the observed N.
- All numbers are produced by code from the frozen export (QS-04).

## 12. References

Gamble et al. (2017) for SAP content; others in the [Literature Review](../01-initiation/05-literature-review.md).
