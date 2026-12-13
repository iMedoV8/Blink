# Blink: the team presentation

An animated deck for the talk of about 17 minutes ([spec 031](../specs/031-presentation/spec.md)): 22 slides and 8 backups, four speakers (Ahmed, Ammar, Yasmine, Omar). It opens offline from this folder. Chrome is the tested browser. **Every number comes from the simulated study**, through R (`data/numbers.js`). The slides carry no "simulated" label (spec 031, decision 12); the speaker notes say it, including that the study has not run.

## Open it

Serve the folder and open it in Chrome (WebGL and fonts load reliably this way):

```bash
python3 -m http.server 8790 --directory presentation
```

Then open `http://localhost:8790` and press **F** for fullscreen. Opening `index.html` directly from the folder also works in most browsers.

| Key | What it does |
| --- | --- |
| →, Space, Enter, click right | Next beat; at the end of a slide, the next slide. A press while a beat is still playing finishes that beat. |
| ←, click left | Previous slide, shown finished |
| S | Presenter window: notes, next slide, total time and each speaker's time against their budget (allow pop-ups) |
| N · O | Notes · overview (the backups are at the end of the overview) |
| F · R | Fullscreen · replay this slide |
| B · M | Bright room · sound (off at start) |
| L | On "Your turn, Doctor": the live Blink Lab panel; Esc or L returns |

`?nogl` draws without WebGL; reduced motion and `?print` show each slide's final frame.

## The live Challenge

Start Blink Lab on the same laptop: `Rscript -e 'shiny::runApp("r/shiny", port = 8765)'` (the address is in `config.js`), and Blink Live with `--session-type challenge`. The Challenge is a backup slide (decision 21): open it from the overview (**O**), then press **L**. If Blink Lab does not answer within 4 seconds, the slide stays on its replay and says so. After clicking inside the live page, use **Back to deck**.

## Refresh the numbers

```bash
Rscript presentation/tools/export_numbers.R --dir=data/demo --out=presentation/data/numbers.js
```

When the real study exists, point `--dir` at its results; the slides redraw from the new file. The deck computes no statistic.

## Check the layout

Open `http://localhost:8790/?print` in a 1600×900 window, paste `tools/check_layout.js` into the console, and read the result. It lists any text under the type floor, any two text boxes that overlap and any text that runs into the recording strip, slide by slide; `clean` means none. It is a manual check, not part of `make check`.

## PDF backup

`presentation/tools/make_pdf.sh` prints `index.html?print` to `presentation/out/deck.pdf` (one page per slide).

## Where things are

| Path | What |
| --- | --- |
| `CHOREOGRAPHY.md` | How every slide moves, and why |
| `content/slides.js` | Order, titles, speakers, minutes and speaker notes (valid JSON) |
| `deck.js` · `deck.css` | The engine (beats, keys, presenter, print) and the look |
| `chrome.js` | The top bar, the live recording strip, the blink between speakers |
| `particles.js` | The particle engine every slide uses (`BLINK.swarm`) |
| `three/` | The 3-D face (`face.js`, MediaPipe's canonical mesh in `face-mesh.js`) and the state cloud (`cloud.js`) |
| `slides/brain.js`, `eyes.js`, `voice.js`, `trial.js`, `backup.js` | Each act's slides |
| `tools/export_numbers.R` | Writes `data/numbers.js` from the simulated study |
| `tools/check_layout.js` | The layout check (type floor, overlaps) for the final frames |
| `research.md` | Sources, the doctor's likely questions, draft notes |
| `sampler/` | The style sampler the team chose from |
| `vendor/` | GSAP 3.12.5, Three.js r159 and the fonts, with their licences |
