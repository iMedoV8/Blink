<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/blink-logo-dark.svg">
  <img src="docs/assets/blink-logo-light.svg" alt="Blink" height="84">
</picture>

**A webcam driver monitor where every alert is a statistical decision.**

[![MIT licence](https://img.shields.io/badge/licence-MIT-2F6FC0)](LICENSE) [![Python 3.11](https://img.shields.io/badge/Python-3.11-2F6FC0)](python_app) [![R 4.4 or newer](https://img.shields.io/badge/R-4.4%2B-2F6FC0)](r/blinkstats)

[How it works](#how-it-works) · [What we know](#what-we-know-so-far) · [Run it](#run-it) · [Documentation](docs/README.md) · [Contributing](CONTRIBUTING.md)

</div>

![Blink Live during a critical warning. The eyes have been closed for 4.4 seconds, the band at the top says Sleeping, and the panels show the six probabilities, the last events and the last minute of measurements.](docs/screens/live/live-sleeping-1920x1080.png)

<div align="center"><sub>Blink Live. The face is drawn and the measurements are scripted: no real person is shown.</sub></div>

Blink watches a seated person through an ordinary laptop webcam and tells six states apart: **Normal, Drowsy, Distracted, Using Phone, Eating** and **Drinking**. When a risky state lasts, it warns on screen, and with a sound if it is serious. Every event goes into a database, so you can open any warning later and see why it happened.

Most webcam monitors use cut-offs that somebody typed into the code. Blink estimates its cut-offs and weights from data in R, and the app only applies them.

> [!WARNING]
> **Blink is a student prototype, not a safety device.** Use it seated and stationary. Never use it while driving.

## How it works

**Python measures. R decides how to decide.**

```mermaid
flowchart LR
    cam([Webcam]) --> measure
    subgraph py [Python: Blink Live]
        measure["Measure<br/>eyes, mouth, head,<br/>hands, objects"] --> apply["Apply R's model<br/>six probabilities"] --> warn["Open an event<br/>and warn"]
    end
    warn --> db[(SQLite<br/>numbers only,<br/>no video)]
    subgraph r [R: blinkstats and Blink Lab]
        fit["Fit the set-up,<br/>the model and<br/>the cut-offs"] --> test["Test on people<br/>it never saw"]
    end
    db --> fit
    fit -- "params_vN.json" --> apply
```

1. **Your own set-up.** For 23 seconds you look ahead, blink, and close your eyes. R fits two bell curves to your eye openness, and your personal cut-off is where they cross.
2. **One model.** Twice a second, the latest measurements become 13 numbers. A multinomial logistic regression turns them into one probability per state.
3. **Two cut-offs per event.** An event opens above one probability and closes below a lower one, so the alarm does not flicker.
4. **A calm warning.** Info first, then Warning, then Critical. If the face is hidden, the state is `Unknown`, never `Normal`.

### The statistics inside

| Question | Method |
|---|---|
| Where is *your* eye cut-off? | Gaussian mixture on your own set-up |
| What are you doing now? | Multinomial logistic regression, six states |
| Does it work on a new person? | Leave-one-person-out testing |
| How sure are we of that accuracy? | Bootstrap that resamples people, not frames |
| Is "80% sure" right 80% of the time? | Reliability chart and Brier score |
| Does a personal set-up reduce false alarms? | Exact paired test, one number per person |
| Do eyes close more as people get sleepier? | Repeated-measures correlation |

The full plan is in [docs/statistics.md](docs/statistics.md).

## Blink Lab, the dashboard

| Calibration: how your cut-off was found | Black Box: the 20 seconds around any event |
|---|---|
| ![The Calibration page. Two fitted curves for closed and open eyes, with the personal cut-off between them, and the normal head position on the right.](docs/screens/blink-lab-calibration.png) | ![The Black Box page. A list of events on the left, and the probabilities, eye openness and head angles around one event on the right.](docs/screens/blink-lab-black-box.png) |

Both pictures show simulated people.

## What we know so far

**The study with volunteers has not been run.** There is no measured accuracy for real drivers yet.

| Tested on | Result | What it tells you |
|---|---|---|
| 6 **simulated** drivers, 144 trials, each tested by a model fitted without them | 87.5% right (95% interval 84.7% to 91.0%) | The method works from start to finish. It says nothing about real people |
| Public web videos kept out of training | Caught phone 5 of 5, distracted 5 of 6, eating 5 of 7, drowsy 20 of 25 | The model reacts to real actions. The counts are small, and the drowsy clips were constructed |
| Normal moments in the same videos | 11.6 false events per 5 minutes; our goal is 1 | It still warns far too often |

We checked those web videos four times while choosing settings, so treat them as development results. Their labels were made with an AI assistant, and no person has double-checked them. Drinking is the weakest state: cross-validation caught about half. Speed has not been measured with the current model. The app shows `UNCALIBRATED` for these reasons.

## Run it

You need **Python 3.11** and **R 4.4 or newer**. [Quarto](https://quarto.org) is only for the PDF reports. These commands are for macOS and Linux; for Windows, follow [the set-up guide](docs/guide/start-here.md#3-set-up-your-laptop-everyone-about-half-a-day).

**1. Get the code and the Python packages**

```bash
git clone https://github.com/iMedoV8/Blink.git && cd Blink
python3.11 -m venv .venv
.venv/bin/pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt
```

**2. Download the three vision models** (about 17 MB)

```bash
curl -L --create-dirs --output-dir python_app/models --remote-name-all \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task \
  https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt
```

**3. Install the R packages**

```bash
Rscript -e 'install.packages(c("bslib", "DBI", "ggplot2", "jsonlite", "knitr", "later", "mclust", "nlme", "nnet", "pkgload", "processx", "promises", "rmarkdown", "rmcorr", "RSQLite", "scales", "shiny", "testthat", "withr", "yaml"), repos = "https://cloud.r-project.org")'
```

**4. Start Blink Live**

```bash
.venv/bin/python -m python_app.main --session-type demo
```

Press <kbd>S</kbd> to start, then <kbd>C</kbd> straight away for your personal set-up. <kbd>Space</kbd> acknowledges a warning, <kbd>M</kbd> mutes, <kbd>H</kbd> hides the instruments and <kbd>?</kbd> lists every key. If your Mac picks an iPhone as the camera, add `--camera-device "MacBook Air Camera"` with your own camera's name.

**5. Open Blink Lab** in a second terminal, at <http://127.0.0.1:3838>

```bash
Rscript -e 'shiny::runApp("r/shiny", host = "127.0.0.1", port = 3838)'
```

### No webcam? Use simulated drivers

This simulates a whole study, fits the model on it, and opens the dashboard on the result.

```bash
make demo-data
BLINK_DB="$PWD/data/demo/study.sqlite" BLINK_RESULTS="$PWD/data/demo/results.rds" \
  Rscript -e 'shiny::runApp("r/shiny", host = "127.0.0.1", port = 3838)'
```

<details>
<summary><b>More commands and options</b></summary>

<br>

| Command | What it does |
|---|---|
| `make check PY=.venv/bin/python` | Every test: Python, R, dashboard, documentation |
| `make perf PY=.venv/bin/python` | Frames per second and warning delay on your laptop |
| `make export` | The event log as CSV |
| `make report` | The final report as a PDF. It needs `clips_results.rds` and `demo.sqlite` in `data/report/`, which are not in this repository |
| `quarto render r/quarto/session_report.qmd -P db:../../data/demo/study.sqlite -P session_id:S-P01` | The PDF report of one simulated session |

| Option of Blink Live | What it does |
|---|---|
| `--replay SESSION_ID` | Plays a recorded session again, without a camera |
| `--db PATH` | Uses another database. For Blink Lab, set `BLINK_DB` to the full path |
| `--params PATH` | Uses another params file written by R |
| `--session-type challenge` | Challenge Mode: keys <kbd>1</kbd> to <kbd>6</kbd> record what you really did |

</details>

## Privacy

- **No video is stored.** Frames are measured in memory and dropped.
- **The database is a local file** on your computer, and Git ignores it.
- **No names.** Participants are codes such as `P01`.

## Where things are

```text
python_app/      Blink Live: camera, measurements, model, warnings, storage, tests
r/blinkstats/    the R package: simulator, set-up, model, params export, every analysis
r/shiny/         Blink Lab, the dashboard
r/quarto/        the final report and the session report
models/          params_vN.json, the file R writes and Python reads
docs/            plan, requirements, design, statistics, decisions, build guides
specs/           one short spec per task
```

New here? Read [the documentation map](docs/README.md), then [the decisions](docs/decisions.md) to see why it is built this way.

## The team

Blink was made for a university Advanced Statistics course in 2026.

| | Role |
|---|---|
| **Ahmed Mohamed Hasan** | Team lead and Model lead |
| **Ammar Yasser** | Vision lead |
| **Yasmine Osama** | App lead |
| **Omar Amr** | Analysis lead |

AI assistants helped write code, tests and drafts of the documents.

## Licence

Our code and documents are under the [MIT licence](LICENSE).

**One thing to know before you reuse the app:** it depends on [Ultralytics YOLO](https://github.com/ultralytics/ultralytics), which is **AGPL-3.0**. If you distribute the whole app or offer it over a network, the AGPL applies to that combined work. The R package and the dashboard do not use it. Fonts, icons and other bundled work are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
