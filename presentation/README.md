# Blink presentation engine

Open `index.html` in Chrome from the folder. Keep the folder together when copying it. The slides are placeholders. They need no server, build or internet connection.

| Control | Action |
| --- | --- |
| →, Space, Enter, click right | Next beat, then next slide |
| ←, click left | Previous slide, finished |
| Home, End | First or last main slide |
| S | Presenter window with final previews, notes and clocks. Allow pop-ups. |
| N, O | Notes or overview. Select a backup there. Next after its beats or back returns to the main slide you left. |
| F, R | Fullscreen or replay |
| B, M | Bright room or sound (initially muted) |
| L, Esc | Toggle live on Challenge, or close overlays with Esc |

The first next action starts both clocks. Speaker time accumulates across turns, including Ahmed’s close. Reload to reset. Open with `?nogl` for 2-D only. Reduced motion shows final frames.

## Challenge

From the repository root run `Rscript -e 'shiny::runApp("r/shiny", port = 8765)'`. Press L on Challenge to open the loopback address in `config.js`. If the connection fails or loading takes over four seconds, the slide replays. Until the content is built, that replay is the placeholder. After clicking inside the iframe, use **Back to deck** because the iframe has keyboard focus.

## PDF

Run `presentation/tools/make_pdf.sh` from the repository root. Set `CHROME` to the executable if needed. This prints `index.html?print` to `presentation/out/deck.pdf`, including the six backups.

## Editing

- Keep the array in `content/slides.js` valid JSON for the Python checks. It supplies order, titles, speakers, minutes and notes.
- Replace each registration in `slides/placeholders.js` with one `BLINK.def(id, {html, build, draw, dim})`. Load any new scripts in `index.html`. In `build(t, h)`, use `h.beat(t, t.duration())` between GSAP beats.
- `deck.js` owns navigation, helpers and the replaceable `BLINK.transition(fromInfo, toInfo)`. Resolve it when the engine can swap slides. `deck.css` contains the tokens. Use the persistent `.strip` and the act and speaker data attributes on the body and stage.
- `three/stage.js` provides `BLINK3D.scene(id, {init(scene, camera, renderer), update(dt, t), dispose()})`. Times are seconds. Release scene resources in dispose and retain a 2-D fallback.
- `vendor/` holds GSAP, Three.js and local fonts with their licences.
