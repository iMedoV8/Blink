# Statistics

Every statistic in Blink, what it is for, and how it is computed in R. This document is also our **analysis plan**: it is frozen with the Git tag `prereg-v1.0` **before** the first volunteer session ([EXPERIMENT](requirements.md)). Anything decided after seeing the data is labelled *exploratory* in the paper.

## 1. Three rules for every result

1. **The unit is the trial, the event or the person, never the frame.** Ten thousand frames from one person are not ten thousand independent facts.
2. **Uncertainty comes from people.** Confidence intervals resample **whole people** (cluster bootstrap) or use exact methods on counts per person or session.
3. **Every function is tested on known truth first:** simulated data or hand-made rows whose answer we worked out on paper ([testing.md](testing.md)).

## 2. The R package at a glance

| Function | What it returns | Requirement |
|---|---|---|
| `load_blink(path)` | The core SQLite tables as data frames | ANALYSIS |
| `simulate_session()`, `simulate_study()` | Simulated sessions with known true states | SIMULATOR |
| `fit_setup(setup_obs)` | One person's eye-openness cut-off and head-pose mean and SD, plus quality | CALIBRATION |
| `window_features(obs, me, fill, timing)` | 13 features per window, computed as in Python | STAT-MODELS |
| `train_model(windows, states, feature_names)` | The multinomial logistic model | STAT-MODELS |
| `export_params(...)` | Writes `models/params_vN.json` | STAT-MODELS |
| `lopo_refit(people, build, states, feature_names)`, `trial_predictions(...)` | Refits inside each held-out fold and produces one prediction per trial | ACCURACY, EXPERIMENT |
| `rates_by_behaviour(...)`, `brief_time_summary(...)`, `episode_summary(...)`, `compare_lighting(...)` | Event rates, time shares, episode summaries and within-person lighting contrasts | ANALYSIS, CONDITIONS |
| `accuracy_table(pred, states)`, `accuracy_intervals_by_state(...)` | Confusion matrix, accuracy, precision, recall, F1 and state-level precision and recall intervals | ACCURACY |
| `reliability_table(...)`, `brier_score(...)`, `calibration_passes(...)` | Reliability chart data, Brier score and the check for calling confidence calibrated | CONFIDENCE |
| `h1_per_person(personal, population)` | Per-person false alarms per Normal hour, Wilcoxon signed-rank test and recall check | CALIBRATION, EXPERIMENT |
| `h2_fatigue(ratings)` | Eye closure vs sleepiness within person | FATIGUE-STUDY |
| `ci_width_by_n(n_grid)` | Expected width of the accuracy interval at each sample size | SIMULATOR |
| `challenge_score(...)` | Exact interval and Bayesian accuracy curve | CHALLENGE |
| `outside_test(window_probs, events)` | The UTA-RLDD outside test (§11) | EXPERIMENT |

## 3. The personal set-up (CALIBRATION)

From the 23-second set-up ([D-023](decisions.md): look forward 10 s, blink normally 10 s, close eyes 3 s):

- **Eye-openness cut-off.** Eye openness (EAR) has two groups of values: open and closed. A **two-component Gaussian mixture** (`mclust::Mclust(ear, G = 2, modelNames = "E")`) finds each group's mean and size, with one shared spread. (Separate spreads fitted one real set-up better by BIC, but the few frames caught while the lids move stretched the closed curve, and the cut-off rose to 0.226, where the eyes only look down. With a shared spread the two real set-ups give 0.156 and 0.161; [D-031](decisions.md).) The cut-off is where the two weighted curves cross (found with `uniroot`). We also keep the open-eye mean and SD for the `ear_z` feature.
- **Normal head position.** The mean and SD of yaw and pitch during "look forward".
- **Minimum spreads.** `fit_setup()` keeps the personal means and applies `setup.min_sd` from `settings.yml` to open-eye EAR, yaw and pitch SDs.
- **Quality.** *Accepted* if there are at least 100 valid frames, at least 10 of them in the closed group, and the two means are clearly apart (the gap is more than twice the larger SD), and "look forward" gives a usable head position (yaw and pitch mean and SD, with SDs above 0). Otherwise *insufficient*, and the population values are used.
- **Population values:** the same fit on everyone's pooled set-up data. They are the fallback, and the "fixed" comparison for H1.

## 4. The six-state model (STAT-MODELS)

- **Planned v1 training data:** one-second windows (every half second) from the acted trials, labelled with the trial's instructed behaviour, plus Normal windows from the Normal blocks and the rest periods between trials. Trials the operator flagged are excluded. **Plus the outside training data** ([D-019](decisions.md)): DMD's clean classes (safe driving → Normal, texting or phone call → Using Phone, drinking → Drinking, its drowsiness labels → Drowsy), from the RGB face-camera clips, measured by the same Python code at `timing.observation_hz` and cut into the same windows in R. Outside people did no set-up, so their features always use the population values. Only if DMD access is refused, the 40 UTA-RLDD training people take DMD's place (§11).
- **Features.** R and Python use the same [13 formulas](design.md#5-detection-step-by-step). Over 3 s (`timing.memory_ms`), count complete blinks per minute and measure chewing, hand-to-mouth nearness and object cues. Other features use the short window. Nearness is `exp(-distance)`. Missing hands give zero nearness (`NO_HAND`).
- **Model.** R fits multinomial logistic regression with standardised features and Normal as the reference. The clip model learns 7 classes. Add the Yawning probability to Drowsy to keep the brief's six states.
- **Export.** R writes feature names, centres, scales, fills, intercepts and weights. Optional `model.classes` and `model.class_state` link classes to states.
- **Check:** probabilities computed from the exported numbers equal `predict(model, type = "probs")` within 1e-9 (this proves Python's softmax will match).
- **Planned v1 event settings:** `enter_prob`, `exit_prob` and `min_event_ms` are picked from a small grid (for example enter 0.5 / 0.6 / 0.7) as the combination with the best event-level F1, with at most one false event per hour of Normal time. They are picked by **nested** leave-one-person-out ([D-020](decisions.md)): inside each outer fold, an inner leave-one-person-out over the remaining volunteers chooses them, so the person being tested never helps choose the settings used on them. The deployed `params_v1` uses the settings chosen on all volunteers. If no setting meets the cap, the one with the fewest false events per Normal hour is used.
- **No two behaviours at once:** the six probabilities add up to 1, so two states can never both be above `enter_prob` (0.5 or more). A second event can open only while the first is fading out (still above `exit_prob`), so Blink does not claim "distracted *and* on the phone" ([D-020](decisions.md)).

### Development model

The simulator gave a resting mouth opening of 0.15 against 0.006 on a webcam. Hands appeared in 100% of frames against 13%. The old model gave Drinking 13% for a clear sip and Using Phone 0% for texting.

For [D-031](decisions.md), Blink measured Kinetics-600 validation clips with `tools/outside_clips.py`. We marked each second by eye before fitting `models/params_v0_2.json` (`calibrated: false`). We measured HMDB51 but left it out because the clips had 240 lines and some labels were wrong. Clips and rows stay in `~/blink-outside`, outside Git. A head turn over 28 degrees counted as Distracted.

The Drowsy rows are real Normal clips in which `close_eyes()` (`r/blinkstats/R/clips.R`) replaces the eye openness and the gaze together, copied from real closed-eye frames, and lowers the head by 0 to 12 degrees. Every other measurement stays real. They are constructed examples, not sleepy people.

We grouped cross-validation by source video. Each state has its own opening cut-off (`events.enter_by_state`), from 0.50 to 0.65 so that two states can never open together ([D-020](decisions.md)). `choose_enter()` picks the set that catches the highest mean share with at most 5 false events per 5 minutes, added up over the states, on these hard clips.

| Behaviour | Opens at | Cross-validated share caught | Set aside |
|---|---|---|---|
| Drowsy | 0.65 | 0.66 | 20/25 |
| Distracted | 0.50 | 0.77 | 5/6 |
| Using Phone | 0.50 | 0.87 | 5/5 |
| Eating | 0.50 | 0.82 | 5/7 |
| Drinking | 0.60 | 0.50 | No action lasting 2 s or more |
| False events per 5 minutes | | 5.0 | 11.6 |

On the first version's set-aside actions, the old simulated model caught 0/5 Using Phone, 1/9 Eating and 5/8 Distracted, with 16.8 false events per 5 minutes.

We drew 117 source videos to set aside and looked at them four times in total while choosing settings, and one live session by the Model lead guided the last changes (the eye cut-off, the closed-eye examples, the cut-off per state). That rules out a clean test. **The false-event goal (1 per 5 minutes) is not met on these clips.** These development results come from web videos. Study accuracy on a driver's webcam remains unmeasured.

## 5. Fair accuracy: leave-one-person-out (ACCURACY, EXPERIMENT)

For each volunteer in turn: train the model on everyone else, predict this person's trials. Every trial is therefore predicted by a model that never saw that person.

**Inside every fold, everything learned from people is refit without the left-out person** ([D-020](decisions.md)): the population values (the pooled set-up fit), the feature centre and scale, the model, and the event settings (§4). The outside training rows (§4) are in the training set of every fold and are never tested here; only our volunteers are tested.

- **Trial prediction:** the state with the highest average probability over the trial window, ignoring its first half second. `Unknown` if less than half the window has a visible face.
- **Metrics** (per trial, `Unknown` is its own column):

| Metric | Definition |
|---|---|
| Confusion matrix | Counts of (true, predicted) over trials |
| Accuracy | Correct ÷ trials (Unknown counts as wrong; also reported without Unknown) |
| Precision (state k) | Correct "k" predictions ÷ all "k" predictions |
| Recall (state k) | Correct "k" predictions ÷ all true "k" trials |
| F1 (state k) | 2 × precision × recall ÷ (precision + recall) |
| False alarms per hour | Events during the Normal blocks and Normal trials ÷ hours of that time; the exposure in minutes is reported next to every rate. Rest periods are left out (a rest right after a trial can still show the last behaviour, such as putting the bottle down), and the boring drive is never counted as Normal time |

- **Intervals:** 95% **cluster bootstrap**: resample people with replacement (all their trials), recompute, 2,000 times, take the 2.5% and 97.5% points.
- **The deployed model** (`params_v1`) is then trained on everyone, for the demo. Its accuracy is the leave-one-person-out estimate above, never an estimate on its own training data.

## 6. Checking the confidence (CONFIDENCE)

On the leave-one-person-out probabilities, **one prediction per trial** (the mean probability of each state over the trial's windows; overlapping half-second windows are not separate predictions):
- **Reliability chart:** group the predictions into 5 bins by their probability; plot the average probability against how often they were right, with an interval per bin that resamples people (cluster bootstrap). Points near the diagonal mean "80% means 80%".
- **Brier score:** (probability − outcome)² summed over the six states and averaged over trials (Brier 1950; 0 is perfect, 2 is the worst); lower is better. Compared with a "no-skill" model that always predicts the overall share of each state.

The exported `calibrated` flag is true only for a model trained on real data whose leave-one-person-out reliability check ran. Its Brier score must be strictly below the no-skill score, there must be at least one bin with five or more trials, and the cluster-bootstrap interval in every such bin must include that bin's mean predicted probability.

## 7. Hypotheses

| | Question | Test |
|---|---|---|
| **H1** (main) | Do personal set-up values give **fewer false alarms** than population values, without missing more risky trials? | Leave-one-person-out run twice, once with each person's own set-up and once with population values (each arm refit in full inside every fold, §5). **One number per volunteer:** false alarms per Normal hour with personal values minus with population values. **Wilcoxon signed-rank test** (`wilcox.test(d)`, one-sided: the differences are below 0) — the exact p-value when no two differences tie, otherwise the normal approximation with continuity correction, and the paper says which — on those differences; the effect is the mean difference with a cluster-bootstrap interval. People whose difference is exactly 0 are dropped by the test, and their number is reported. **Secondary:** per-person recall on risky trials (personal minus population), mean difference with a cluster-bootstrap interval, to show that fewer false alarms do not come from missing more. ([D-020](decisions.md)) |
| **H2** | Within each person, does **eye closure rise with sleepiness**? | For each sleepiness rating, eye closure = share of frames below the personal cut-off in the 5 minutes before it, counting only the drive (frames before the end of the last trial are left out, so the rating at the start of the drive has none and is dropped). **Repeated-measures correlation** (`rmcorr`) between eye closure and KSS, with its interval. Sleepiness and eye closure can both rise just because time passes, and `rmcorr` cannot tell the two apart; this is stated as a limit. *Exploratory:* one mixed model, eye closure ~ KSS + minute + (1 \| person), to see whether KSS still matters once time is in the model. |
| Conditions (exploratory) | How do dim and bright light compare? | Report held-out trial accuracy for each light with cluster-bootstrap intervals and list missed eating and drinking trials. Compare event rates separately within each person using the bright and dim trial blocks (§8, [D-028](decisions.md)). |

Significance level 0.05; H1 is the main question, so no multiplicity correction is needed for it. H2 is reported with its interval whatever the p-value.

## 8. What the brief asks for (ANALYSIS)

| The brief asks | How |
|---|---|
| Frequency and share of each behaviour | Episodes per behaviour (from `events`), and share of valid time per session; summarised across sessions with a bootstrap interval |
| Number and length of drowsy and distracted episodes per session | Count and median duration (with interquartile range) per session, from `events` |
| How often phone, eating, drinking happen | Episodes per **valid hour** (exposure = `valid_seconds`), with an exact Poisson interval (`poisson.test`) |
| When risky behaviour happens | Heat map of risky time per minute of session |
| Confidence per behaviour | Box plots of `peak_prob` per behaviour |
| Comparing sessions | Compare dim and bright within each participant ([D-028](decisions.md)). Use valid time from the first trial start through the last trial end of each lighting block, including its two-minute Normal trial and the rests between trials. Assign each event once by its onset. Fit a Poisson model of counts with lighting and participant fixed effects and an offset of log valid hours. Use quasi-Poisson if Pearson dispersion exceeds one. Report the dim/bright rate ratio with a 95% interval, or a note when the data are too sparse. |
| Accuracy, precision, recall, confusion matrix | §5 |

The summaries default to study sessions and exclude personal set-up using the saved observation markers. The session type can be selected explicitly for a demo. Counts come from `events`. For each risky behaviour with zero events and positive exposure, the rate is zero and has an exact Poisson interval.

## 9. Simulator and sample size (SIMULATOR)

- `simulate_session()` makes sessions with known true states, eye openness, head angles, hands, objects and missing frames. Overlapping cues, participant offsets, noisy measurements, object occlusions and face loss produce both missed and false events when an exported model and event rule are replayed. Trials and the simulator retain the true labels.
- **How many volunteers?** We do not run a formal power analysis. Instead `ci_width_by_n()` simulates studies with 8, 10, 12 and 14 people and reports how wide the 95% interval of the accuracy would be. We aim for 10–12 people (what the team can recruit) and report the expected width here before the study. The table shows the average interval width at each study size.

| People | Mean interval width | Half-width (percentage points) |
|---:|---:|---:|
| 8 | 0.137 | ±6.8 |
| 10 | 0.125 | ±6.3 |
| 12 | 0.117 | ±5.9 |
| 14 | 0.112 | ±5.6 |

We guessed a mean accuracy of 0.80, a standard deviation of 0.08 between people, and 24 trials per person. We will replace these guesses after the pilot and record the change here. The widths come from resampling people in simulated studies of trial outcomes, not from the full leave-one-person-out pipeline (which also refits the model in every fold), so they show the order of size, not the exact width we will get. Going from 10 to 14 people narrows the interval by less than one point. Section 12 reports that with 10 people the interval covered the true accuracy about 89.5% of the time, below the intended 95%.

## 10. Challenge Mode (CHALLENGE)

After n tries with x correct:
- **Exact interval** for the accuracy: Clopper–Pearson, `binom.test(x, n)$conf.int`.
- **Bayesian curve:** start from a **flat Beta(1, 1)** prior, so our own study's accuracy gives the curve no head start ([D-020](decisions.md)); after each try it becomes Beta(1 + x, 1 + n − x). The curve narrows with every try.

## 11. The outside test (UTA-RLDD)

A planned check that the model works on people filmed by someone else, on real tiredness rather than acting ([D-019](decisions.md)).

- **Data:** UTA-RLDD videos labelled alert or drowsy by the people filmed (low vigilance is dropped), measured by the same Python code at `timing.observation_hz`, with the population values (no set-up). The videos and the rows measured from them stay outside the repository.
- **Prediction:** the final model (trained on all our volunteers plus DMD) predicts every window; **one prediction per video**: the share of valid windows whose most probable state is Drowsy.
- **Result:** how well that share separates drowsy from alert videos (area under the ROC curve, with an interval that resamples people), and the Drowsy recall: the share of drowsy videos in which the deployed event rule (the enter, exit and minimum-duration settings of params_v1.json) opens at least one Drowsy event, reported next to the same share on alert videos. Unit: the video, intervals by person.
- **If DMD access is refused:** UTA-RLDD's people are split once, at random with a fixed seed, before the tag (`r/blinkstats/inst/scripts/split_outside.R`): 40 people join the training data (§4), the other 20 are the outside test. Nobody is in both.
- The result is reported whatever it is. Since the camera, room and labels differ from ours, a low score is a finding, not a failure to hide.

## 12. Limits we will state

Acted behaviours are not real driving; volunteers are students; a small sample; one camera; eating and drinking are hard to see. DMD is filmed from a car camera, not a laptop webcam, so it may help or hurt the model on our volunteers. In H2, sleepiness and eye closure may both simply rise with time. The percentile cluster bootstrap can under-cover with few people. Coverage was below the nominal 95% in our seeded checks: 89.5% for trial accuracy with 10 people and 90.5% for outside-test AUC with 20 people, each over 200 simulated studies. Run `Rscript r/blinkstats/inst/scripts/coverage_check.R` to reproduce both percentages. The model card in the paper says what Blink must **not** be used for: real driving, safety decisions, judging people.

## References

- Soukupová & Čech (2016), eye blink detection using facial landmarks (EAR): <https://vision.fe.uni-lj.si/cvww2016/proceedings/papers/05.pdf>
- Dinges & Grace (1998), PERCLOS: a valid psychophysiological measure of alertness: <https://rosap.ntl.bts.gov/view/dot/113>
- Åkerstedt & Gillberg (1990), the Karolinska Sleepiness Scale: <https://doi.org/10.3109/00207459008994241>
- Scrucca et al. (2016), mclust 5 (Gaussian mixtures in R): <https://doi.org/10.32614/RJ-2016-021>
- Venables & Ripley (2002), *Modern Applied Statistics with S* (`nnet::multinom`): <https://www.stats.ox.ac.uk/pub/MASS4/>
- Bakdash & Marusich (2017), repeated measures correlation: <https://doi.org/10.3389/fpsyg.2017.00456>
- Field & Welsh (2007), bootstrapping clustered data: <https://doi.org/10.1111/j.1467-9868.2007.00593.x>
- Wilcoxon (1945), individual comparisons by ranking methods (the signed-rank test): <https://doi.org/10.2307/3001968>
- Ortega et al. (2020), DMD: a large-scale multi-modal driver monitoring dataset: <https://dmd.vicomtech.org/>
- Ghoddoosian, Galib & Athitsos (2019), a realistic dataset and baseline temporal model for early drowsiness detection (UTA-RLDD): <https://sites.google.com/view/utarldd/home>
- Brier (1950), verification of forecasts expressed in terms of probability: <https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2>
