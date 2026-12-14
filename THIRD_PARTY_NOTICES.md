# Third-party software, models and data

The [MIT licence](LICENSE) covers the code and documents the Blink authors wrote. It does not change the licences of the work listed here.

## Read this before you build on Blink: Ultralytics YOLO is AGPL-3.0

Blink Live imports [Ultralytics](https://github.com/ultralytics/ultralytics) and loads its YOLO26n weights to find phones, cups and food. Both are under **AGPL-3.0**, and you install them yourself; this repository contains neither. If you distribute the whole app, or let people use it over a network, the AGPL's terms apply to that combined work. To avoid them, replace the detector or get a commercial licence from Ultralytics.

The R package, the dashboard and the analysis do not use Ultralytics.

## Copied into this repository

| What | Where | Licence |
|---|---|---|
| Atkinson Hyperlegible, Inter, Roboto Mono | `design/fonts/`, `r/shiny/www/fonts/` | SIL Open Font License 1.1 (the `OFL-*.txt` beside the fonts) |
| Lucide icons (drawn in the app, the dashboard and the logo) | `python_app/ui/theme.py`, `r/shiny/app.R`, `docs/assets/` | [ISC](LICENSES/ISC-lucide.txt) |
| GitHub Spec Kit | `.specify/`, `.claude/skills/speckit-*` | [MIT](LICENSES/MIT-spec-kit.txt) |
| Matt Pocock's skills | `.claude/skills/` (`codebase-design`, `diagnosing-bugs`, `grill-me`, `grilling`, `handoff`, `pr`) | [MIT](LICENSES/MIT-mattpocock-skills.txt) |
| TesterArmy's `e2e` skill, and HumanLayer's `show-me` text inside `pr` | `.claude/skills/e2e`, `.claude/skills/pr` | [Apache-2.0](LICENSES/Apache-2.0.txt), with their [notices](LICENSES/Apache-2.0-NOTICES.txt) |

## Installed or downloaded by you

| What | Licence |
|---|---|
| [Ultralytics](https://github.com/ultralytics/ultralytics) and the YOLO26n weights | **AGPL-3.0** |
| [PySide6](https://doc.qt.io/qtforpython-6/) | LGPL-3.0, GPL-2.0 or GPL-3.0 |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Apache-2.0 for the code; read the model cards for the face and hand models |
| [OpenCV](https://opencv.org/license/) | Apache-2.0 |
| R and its packages | Mostly GPL; run `packageDescription("name")$License` for each |

## Data

- **Kinetics-600.** `models/params_v0_2.json` was fitted on measurements of public clips from this collection. It holds model coefficients only. The clips and the rows measured from them are not here, and the videos belong to the people who made them.
- **DMD and UTA-RLDD** are named in the plan. No data from either is here.
- **The study database and the screenshots** show simulated people.
