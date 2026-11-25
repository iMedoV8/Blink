# Statistics

Every statistic in Blink, what it is for, and how it is computed in R. This document is also our **analysis plan**: it is frozen with the Git tag `prereg-v1.0` **before** the first volunteer session ([EXPERIMENT](requirements.md)). Anything decided after seeing the data is labelled *exploratory* in the paper.

## 1. Three rules for every result

1. **The unit is the trial, the event or the person, never the frame.** Ten thousand frames from one person are not ten thousand independent facts.
2. **Uncertainty comes from people.** Confidence intervals resample **whole people** (cluster bootstrap) or use exact methods on counts per person or session.
3. **Every function is tested on known truth first:** simulated data or hand-made rows whose answer we worked out on paper ([testing.md](testing.md)).

## 2. The R package at a glance

| Function | What it returns | Requirement |
|---|---|---|
| `load_blink(path)` | Every table as a data frame (exists) | ANALYSIS |
| `simulate_session()`, `simulate_study()` | Fake sessions with known true states (exist) | SIMULATOR |
| `fit_setup(obs)` | One person's eye-openness cut-off and head-pose mean and SD, plus quality | CALIBRATION |
| `window_features(obs, setup, params)` | The ten features per window, exactly as Python computes them | STAT-MODELS |
| `train_model(features, labels)` | The multinomial logistic model | STAT-MODELS |
| `export_params(...)` | Writes `models/params_vN.json` | STAT-MODELS |
| `lopo_predict(data)` | Leave-one-person-out predictions for every trial | ACCURACY, EXPERIMENT |
| `brief_analyses(data)` | Every analysis the brief asks for | ANALYSIS |
| `accuracy_table(trials, preds)` | Confusion matrix, accuracy, precision, recall, F1, with intervals | ACCURACY |
| `reliability(preds)` | Reliability chart data and Brier score | CONFIDENCE |
| `h1_personal_vs_population(data)` | McNemar test and false alarms per hour | CALIBRATION, EXPERIMENT |
| `h2_fatigue(data)` | Eye closure vs sleepiness within person | FATIGUE-STUDY |
| `ci_width_by_n(n_grid)` | How precise our accuracy will be with N people | SIMULATOR |
| `challenge_score(tries, prior)` | Exact interval and Bayesian accuracy curve | CHALLENGE |

## 3. The personal set-up (CALIBRATION)

From the 30-second set-up (look forward, blink normally, close eyes):

- **Eye-openness cut-off.** Eye openness (EAR) has two groups of values: open and closed. A **two-component Gaussian mixture** (`mclust::Mclust(ear, G = 2, modelNames = "V")`) finds each group's mean, spread and size. The cut-off is where the two weighted curves cross (found with `uniroot`). We also keep the open-eye mean and SD for the `ear_z` feature.
- **Normal head position.** The mean and SD of yaw and pitch during "look forward".
- **Quality.** *Accepted* if there are at least 100 valid frames, at least 10 of them in the closed group, and the two means are clearly apart (the gap is more than twice the larger SD). Otherwise *insufficient*, and the population values are used.
- **Population values:** the same fit on everyone's pooled set-up data. They are the fallback, and the "fixed" comparison for H1.

## 4. The six-state model (STAT-MODELS)

- **Training data:** one-second windows (every half second) from the acted trials, labelled with the trial's instructed behaviour, plus Normal windows from the rest periods between trials. Trials the operator flagged are excluded.
- **Features:** the ten features in [design.md §5](design.md#5-detection-step-by-step), computed in R by `window_features()` with the **same formulas** as Python. Missing hand distances get a fill value (the 95th percentile of observed distances), which is exported so Python uses the same one.
- **Model:** a multinomial logistic regression, `nnet::multinom(state ~ ., data, decay = 0.01)`, with features standardised first (centre and scale exported). Normal is the reference class.
- **Exported** to the params file: feature names, centre, scale, fill values, intercepts and coefficients.
- **Check:** probabilities computed from the exported numbers equal `predict(model, type = "probs")` within 1e-9 (this proves Python's softmax will match).
- **Event settings:** `enter_prob`, `exit_prob` and `min_event_ms` are picked from a small grid (for example enter 0.5 / 0.6 / 0.7) as the combination with the best event-level F1 on leave-one-person-out predictions, with at most one false event per hour of Normal time.

**Before real data:** the same steps on simulated sessions produce `params_v0.json` with `"calibrated": false`, so the live app can be built and tested ([D-011](decisions.md)).

## 5. Fair accuracy: leave-one-person-out (ACCURACY, EXPERIMENT)

For each volunteer in turn: train the model on everyone else, predict this person's trials. Every trial is therefore predicted by a model that never saw that person.

- **Trial prediction:** the state with the highest average probability over the trial window, ignoring its first half second. `Unknown` if less than half the window has a visible face.
- **Metrics** (per trial, `Unknown` is its own column):

| Metric | Definition |
|---|---|
| Confusion matrix | Counts of (true, predicted) over trials |
| Accuracy | Correct ÷ trials (Unknown counts as wrong; also reported without Unknown) |
| Precision (state k) | Correct "k" predictions ÷ all "k" predictions |
| Recall (state k) | Correct "k" predictions ÷ all true "k" trials |
| F1 (state k) | 2 × precision × recall ÷ (precision + recall) |
| False alarms per hour | Events during Normal trials and rest periods ÷ hours of that time |

- **Intervals:** 95% **cluster bootstrap**: resample people with replacement (all their trials), recompute, 2,000 times, take the 2.5% and 97.5% points.
- **The deployed model** (`params_v1`) is then trained on everyone, for the demo. Its accuracy is the leave-one-person-out estimate above, never an estimate on its own training data.

## 6. Checking the confidence (CONFIDENCE)

On the leave-one-person-out probabilities:
- **Reliability chart:** group the predictions into 5 bins by their probability; plot the average probability against how often they were right, with an interval per bin. Points near the diagonal mean "80% means 80%".
- **Brier score:** the average of (probability − outcome)² over the six states; lower is better. Compared with a "no-skill" model that always predicts the overall share of each state.

## 7. Hypotheses

| | Question | Test |
|---|---|---|
| **H1** (main) | Do personal set-up values give **fewer false alarms** than population values, without missing more risky trials? | Leave-one-person-out run twice, once with each person's own set-up and once with population values. **McNemar test** on the paired trial outcomes (right/wrong); difference in false alarms per hour with a cluster-bootstrap interval. |
| **H2** | Within each person, does **eye closure rise with sleepiness**? | For each sleepiness rating, eye closure = share of frames below the personal cut-off in the 5 minutes before it. **Repeated-measures correlation** (`rmcorr`) between eye closure and KSS, with its interval. |
| Conditions (exploratory) | Is accuracy lower in dim light? | Accuracy per lighting level, with cluster-bootstrap intervals. Where eating and drinking fail is listed honestly. |

Significance level 0.05; H1 is the main question, so no multiplicity correction is needed for it. H2 is reported with its interval whatever the p-value.

## 8. What the brief asks for (ANALYSIS)

| The brief asks | How |
|---|---|
| Frequency and share of each behaviour | Episodes per behaviour (from `events`), and share of valid time per session; summarised across sessions with a bootstrap interval |
| Number and length of drowsy and distracted episodes per session | Count and median duration (with interquartile range) per session, from `events` |
| How often phone, eating, drinking happen | Episodes per **valid hour** (exposure = `valid_seconds`), with an exact Poisson interval (`poisson.test`) |
| When risky behaviour happens | Heat map of risky time per minute of session |
| Confidence per behaviour | Box plots of `peak_prob` per behaviour |
| Comparing sessions | Poisson regression of event counts with `offset(log(valid hours))`, by lighting; quasi-Poisson if the counts vary more than Poisson allows; reported as rate ratios with intervals |
| Accuracy, precision, recall, confusion matrix | §5 |

**Events are counted from the `events` table only, never by counting rows of observations.**

## 9. Simulator and sample size (SIMULATOR)

- `simulate_session()` makes sessions with known true states, eye openness, head angles, hands, objects and missing frames. Every function above is tested on it.
- **How many volunteers?** We do not run a formal power analysis. Instead `ci_width_by_n()` simulates studies with 8, 10, 12 and 14 people and reports how wide the 95% interval of the accuracy would be. We aim for 10–12 people (what the team can recruit) and report the expected width here before the study: `[TO FILL from ci_width_by_n() before prereg-v1.0]`.

## 10. Challenge Mode (CHALLENGE)

After n tries with x correct:
- **Exact interval** for the accuracy: Clopper–Pearson, `binom.test(x, n)$conf.int`.
- **Bayesian curve:** start from a Beta(a, b) prior (centred on our study's accuracy, or flat Beta(1, 1)); after each try it becomes Beta(a + x, b + n − x). The curve narrows with every try.

## 11. Limits we will state

Acted behaviours are not real driving; volunteers are students; a small sample; one camera; eating and drinking are hard to see. With only about 10 people, the percentile cluster bootstrap covers a little less than 95% (about 88% in one simulation of 200 studies while the guide was being tested); we report the coverage measured by our own check, and treat the intervals as slightly too narrow. The model card in the paper says what Blink must **not** be used for: real driving, safety decisions, judging people.

## References

- Soukupová & Čech (2016), eye blink detection using facial landmarks (EAR): <https://vision.fe.uni-lj.si/cvww2016/proceedings/papers/05.pdf>
- Dinges & Grace (1998), PERCLOS: a valid psychophysiological measure of alertness: <https://rosap.ntl.bts.gov/view/dot/113>
- Åkerstedt & Gillberg (1990), the Karolinska Sleepiness Scale: <https://doi.org/10.3109/00207459008994241>
- Scrucca et al. (2016), mclust 5 (Gaussian mixtures in R): <https://doi.org/10.32614/RJ-2016-021>
- Venables & Ripley (2002), *Modern Applied Statistics with S* (`nnet::multinom`): <https://www.stats.ox.ac.uk/pub/MASS4/>
- Bakdash & Marusich (2017), repeated measures correlation: <https://doi.org/10.3389/fpsyg.2017.00456>
- Field & Welsh (2007), bootstrapping clustered data: <https://doi.org/10.1111/j.1467-9868.2007.00593.x>
- Brier (1950), verification of forecasts expressed in terms of probability: <https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2>
