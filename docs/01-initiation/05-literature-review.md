# Literature Review

| | |
|---|---|
| Document ID | BLK-DOC-05 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, Vision lead |
| Related | [Statistical Methods Specification](../04-design/23-statistical-methods-specification.md), [Statistical Analysis Plan](../05-research/28-statistical-analysis-plan.md), [Glossary](../glossary.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

> **Verification note.** These references were compiled from the published literature for this draft, but the DOIs and links have not been re-checked one by one. Before any reference goes into the paper, a team member opens it and confirms the claim it supports (AGENTS.md: research from primary sources).

---

## 1. Purpose

To ground every measure, threshold and method Blink uses in published work, and to show where Blink goes beyond the usual approach. Each section ends with **what Blink takes from it**.

## 2. Measuring drowsiness from the eyes

### 2.1 Eye Aspect Ratio (EAR)

Soukupová and Čech (2016) defined the Eye Aspect Ratio from six eye landmarks, p1–p6:

EAR = (‖p2 − p6‖ + ‖p3 − p5‖) / (2 ‖p1 − p4‖)

EAR stays roughly constant while the eye is open and drops towards zero during a blink. They detected blinks with an SVM over a 13-frame window of EAR values, rather than a single threshold, because one fixed threshold does not suit every face. Their landmarks came from 68-point face models (such as dlib's); MediaPipe's 478-point mesh uses different points, so EAR values are on a different scale (OQ-02).

**Blink takes:** EAR as the core eye-openness signal; their own observation that a single fixed threshold is a weakness, which motivates the personal GMM threshold (CALIBRATION).

### 2.2 PERCLOS

PERCLOS, the proportion of time the eyes are at least 80% closed (often written P80), was proposed by Wierwille and colleagues in the 1990s (e.g. Wierwille & Ellsworth 1994). In a U.S. Department of Transportation study, Dinges and colleagues (1998) found it the most reliable of the ocular measures they compared for tracking lapses on the Psychomotor Vigilance Task. PERCLOS is usually computed over windows of one to several minutes.

**Blink takes:** PERCLOS over a 60-second sliding window, counting only valid (face-visible) time in the denominator. The window length is a declared, testable choice.

### 2.3 Blinks, yawning and head nodding

Longer blink durations, frequent yawning and head drooping or nodding are widely reported signs of sleepiness in driver-monitoring research. They are weaker on their own than PERCLOS but add information.

**Blink takes:** blink duration, Mouth Aspect Ratio (MAR) for yawns, and head-pitch drops as extra drowsiness features in the logistic model.

## 3. Ground truth for sleepiness

### 3.1 Karolinska Sleepiness Scale (KSS)

Åkerstedt and Gillberg (1990) introduced the KSS, a 9-point self-rating from 1 ("extremely alert") to 9 ("very sleepy, great effort to keep awake, fighting sleep"). It responds to sleep loss and time of day, and correlates with physiological sleepiness measures.

**Blink takes:** KSS every 5 minutes during the fatigue block as the subjective ground truth for H2. Asked verbally, so the participant keeps looking at the video (OQ-07).

### 3.2 Psychomotor Vigilance Task (PVT)

Dinges and Powell (1985) introduced a simple reaction-time task in which the participant presses a button as soon as a stimulus appears, at random intervals. Slowed reactions and lapses are sensitive markers of fatigue. The standard PVT lasts 10 minutes and counts a lapse at > 500 ms. Basner, Mollicone and Dinges (2011) validated a 3-minute version (PVT-B), whose recommended lapse threshold is 355 ms.

**Blink takes:** a 3-minute PVT-B before and after the fatigue block as the behavioural ground truth for H3. The lapse threshold is a parameter in R (OQ-01).

## 4. Distraction

Looking away from the road for long glances is linked to crash risk in naturalistic driving research, and regulations for driver distraction warning are built around how long and how often the gaze leaves the road. Head pose is only a proxy for gaze; iris position adds information about where the eyes point within the head.

**Blink takes:** head yaw/pitch plus the MediaPipe iris gaze ratio, judged by Mahalanobis distance from each driver's own forward-looking distribution, with a minimum duration, rather than fixed angle cut-offs.

## 5. Phone use, eating and drinking

Activity recognition from a single camera usually combines object detection with hand and pose cues over time. Public datasets such as the State Farm Distracted Driver Detection images and the AUC Distracted Driver dataset (Eraqi et al.) contain phone, drinking and other classes, but from a different camera angle than a laptop webcam.

**Blink takes:** object detection (phone, cup, bottle, food classes from COCO) plus hand-to-mouth and hand-to-ear distances over time, combined in a classifier trained in R on our own webcam data. Object presence alone never means use (blueprint test T06).

## 6. Computer-vision building blocks

- **MediaPipe** (Lugaresi et al. 2019) is Google's framework for real-time perception pipelines. Its **Face Mesh / Face Landmarker** (Kartynnik et al. 2019) estimates 468 3D face landmarks (478 with iris) from a single camera in real time. **MediaPipe Hands** (Zhang et al. 2020) estimates 21 hand landmarks.
- **YOLO** (Redmon et al. 2016) is a family of single-stage real-time object detectors. Ultralytics maintains current versions, including YOLO11, trained on **COCO** (Lin et al. 2014), whose 80 classes include *cell phone*, *cup*, *bottle*, *wine glass* and several foods.
- **Head pose** is commonly estimated with the Perspective-n-Point problem (OpenCV `solvePnP`), matching 2D landmarks to a generic 3D face model.

## 7. Statistical methods

### 7.1 Personalisation and mixture models

Gaussian mixture models estimate sub-populations within one distribution. The R package **mclust** fits them by maximum likelihood with model selection (Fraley & Raftery 2002; Scrucca et al. 2016). A 2-component mixture on a driver's EAR separates open and closed eyes; the threshold where both components are equally likely is a principled personal threshold.

### 7.2 Mahalanobis distance

Mahalanobis (1936) distance measures how far a point is from a multivariate distribution, accounting for correlation between variables. Under multivariate normality, its square follows a χ² distribution with as many degrees of freedom as variables, which gives a threshold with a known false-positive rate.

### 7.3 Sequential change detection

**CUSUM** (Page 1954) accumulates deviations from a target and signals when the sum exceeds a limit. It detects small sustained shifts quickly. Control-chart limits are chosen for a target **Average Run Length** (ARL), which sets the false-alarm rate by design. EWMA charts are an alternative. The R package **qcc** implements both.

### 7.4 Hidden Markov models

HMMs model a hidden state that switches over time and emits observations (Rabiner 1989). The forward algorithm gives the probability of each state at the current time from everything observed so far, which smooths frame-to-frame flicker in a principled way. R: **depmixS4** (Visser & Speekenbrink 2010).

### 7.5 Classifiers

Multinomial logistic regression (R `nnet::multinom`) gives interpretable class probabilities. Random forests (Breiman 2001; R `ranger`) capture interactions without manual feature engineering. Both are compared with leave-one-participant-out cross-validation to avoid leakage between people.

### 7.6 Probability calibration

A classifier's scores are not automatically probabilities. **Platt scaling** (Platt 1999) fits a logistic curve to the scores; **isotonic regression** (Zadrozny & Elkan 2002) fits a monotone step function. Calibration is checked with **reliability diagrams** and the **Brier score** (Brier 1950).

### 7.7 Evaluating detectors

- Confusion matrix, precision, recall, F1, and macro averages (R **yardstick**).
- **ROC/AUC** comparisons between correlated detectors with the **DeLong test** (DeLong et al. 1988; R **pROC**).
- Paired correctness on the same trials with the **McNemar test** (McNemar 1947).
- Inter-annotator agreement with **Cohen's κ** (Cohen 1960; R **irr**).
- Uncertainty when observations are clustered within participants: resample whole participants (**cluster bootstrap**; Field & Welsh 2007), or use **mixed-effects models** (R **lme4**; Bates et al. 2015).
- Multiple comparisons: **Holm** (1979).

### 7.8 Methods for the fatigue analysis

- **Repeated-measures correlation** for within-person association, such as PERCLOS with KSS (Bakdash & Marusich 2017; R **rmcorr**).
- **Cumulative link mixed models** for ordinal outcomes such as KSS (R **ordinal**; Christensen).
- **Generalized additive models** for smooth time trends (Wood 2017; R **mgcv**).
- **Survival analysis** for time to first drowsy event: Kaplan–Meier and Cox models (R **survival**).

### 7.9 Study design and reporting

- **Statistical analysis plans** written before seeing the data: content guidance by Gamble et al. (2017).
- **Pre-registration** separates confirmatory from exploratory analyses (Nosek et al. 2018).
- **Model Cards** (Mitchell et al. 2019) and **Datasheets for Datasets** (Gebru et al. 2021) document a model's intended use, evaluation conditions and data.

## 8. How Blink differs from the usual approach

| Usual student approach | Blink | Basis |
|---|---|---|
| One EAR threshold (often 0.2–0.25) for everyone | Personal threshold from a 2-component GMM | §2.1, §7.1 |
| Fixed head-angle cut-off | Mahalanobis distance from the personal forward distribution, χ² threshold | §4, §7.2 |
| Frame counters for "eyes closed for N frames" | CUSUM with ARL-based limits, plus PERCLOS | §2.2, §7.3 |
| Ad-hoc debounce | HMM forward filter | §7.4 |
| "Confidence" = raw score | Calibrated probability with a reliability diagram | §7.6 |
| Accuracy over all frames | Trial-level metrics, participant-clustered intervals, held-out participants | §7.7 |
| Acted drowsiness only | Real fatigue checked against KSS and PVT | §3 |

## 9. References

1. Åkerstedt, T., & Gillberg, M. (1990). Subjective and objective sleepiness in the active individual. *International Journal of Neuroscience*, 52(1–2), 29–37. https://doi.org/10.3109/00207459008994241
2. Bakdash, J. Z., & Marusich, L. R. (2017). Repeated measures correlation. *Frontiers in Psychology*, 8, 456. https://doi.org/10.3389/fpsyg.2017.00456
3. Basner, M., Mollicone, D., & Dinges, D. F. (2011). Validity and sensitivity of a brief psychomotor vigilance test (PVT-B) to total and partial sleep deprivation. *Acta Astronautica*, 69(11–12), 949–959. https://doi.org/10.1016/j.actaastro.2011.07.015
4. Bates, D., Mächler, M., Bolker, B., & Walker, S. (2015). Fitting linear mixed-effects models using lme4. *Journal of Statistical Software*, 67(1). https://doi.org/10.18637/jss.v067.i01
5. Breiman, L. (2001). Random forests. *Machine Learning*, 45, 5–32. https://doi.org/10.1023/A:1010933404324
6. Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3.
7. Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. https://doi.org/10.1177/001316446002000104
8. DeLong, E. R., DeLong, D. M., & Clarke-Pearson, D. L. (1988). Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. *Biometrics*, 44(3), 837–845. https://doi.org/10.2307/2531595
9. Dinges, D. F., Mallis, M. M., Maislin, G., & Powell, J. W. (1998). *Evaluation of techniques for ocular measurement as an index of fatigue and the basis for alertness management* (DOT HS 808 762). NHTSA.
10. Dinges, D. F., & Powell, J. W. (1985). Microcomputer analyses of performance on a portable, simple visual RT task during sustained operations. *Behavior Research Methods, Instruments, & Computers*, 17(6), 652–655. https://doi.org/10.3758/BF03200977
11. Eraqi, H. M., Abouelnaga, Y., Saad, M. H., & Moustafa, M. N. (2019). Driver distraction identification with an ensemble of convolutional neural networks. *Journal of Advanced Transportation*. https://heshameraqi.github.io/distraction_detection
12. Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B*, 69(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x
13. Fraley, C., & Raftery, A. E. (2002). Model-based clustering, discriminant analysis, and density estimation. *Journal of the American Statistical Association*, 97(458), 611–631. https://doi.org/10.1198/016214502760047131
14. Gamble, C., et al. (2017). Guidelines for the content of statistical analysis plans in clinical trials. *JAMA*, 318(23), 2337–2343. https://doi.org/10.1001/jama.2017.18556
15. Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92. https://doi.org/10.1145/3458723
16. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
17. Kartynnik, Y., Ablavatski, A., Grishchenko, I., & Grundmann, M. (2019). Real-time facial surface geometry from monocular video on mobile GPUs. arXiv:1907.06724. https://arxiv.org/abs/1907.06724
18. Lin, T.-Y., et al. (2014). Microsoft COCO: Common objects in context. *ECCV*. arXiv:1405.0312. https://arxiv.org/abs/1405.0312
19. Lugaresi, C., et al. (2019). MediaPipe: A framework for building perception pipelines. arXiv:1906.08172. https://arxiv.org/abs/1906.08172
20. Mahalanobis, P. C. (1936). On the generalised distance in statistics. *Proceedings of the National Institute of Sciences of India*, 2(1), 49–55.
21. McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157. https://doi.org/10.1007/BF02295996
22. Mitchell, M., et al. (2019). Model cards for model reporting. *Proceedings of FAT\* '19*, 220–229. https://doi.org/10.1145/3287560.3287596
23. Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *PNAS*, 115(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114
24. Page, E. S. (1954). Continuous inspection schemes. *Biometrika*, 41(1/2), 100–115. https://doi.org/10.1093/biomet/41.1-2.100
25. Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In *Advances in Large Margin Classifiers*. MIT Press.
26. Rabiner, L. R. (1989). A tutorial on hidden Markov models and selected applications in speech recognition. *Proceedings of the IEEE*, 77(2), 257–286. https://doi.org/10.1109/5.18626
27. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. *CVPR*. arXiv:1506.02640. https://arxiv.org/abs/1506.02640
28. Scrucca, L., Fop, M., Murphy, T. B., & Raftery, A. E. (2016). mclust 5: Clustering, classification and density estimation using Gaussian finite mixture models. *The R Journal*, 8(1), 289–317.
29. Soukupová, T., & Čech, J. (2016). Real-time eye blink detection using facial landmarks. *21st Computer Vision Winter Workshop*. https://vision.fe.uni-lj.si/cvww2016/proceedings/papers/05.pdf
30. Visser, I., & Speekenbrink, M. (2010). depmixS4: An R package for hidden Markov models. *Journal of Statistical Software*, 36(7). https://doi.org/10.18637/jss.v036.i07
31. Wierwille, W. W., & Ellsworth, L. A. (1994). Evaluation of driver drowsiness by trained raters. *Accident Analysis & Prevention*, 26(5), 571–581. https://doi.org/10.1016/0001-4575(94)90019-1
32. Wood, S. N. (2017). *Generalized Additive Models: An Introduction with R* (2nd ed.). CRC Press.
33. Zadrozny, B., & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. *Proceedings of KDD '02*. https://doi.org/10.1145/775047.775151
34. Zhang, F., et al. (2020). MediaPipe Hands: On-device real-time hand tracking. arXiv:2006.10214. https://arxiv.org/abs/2006.10214
