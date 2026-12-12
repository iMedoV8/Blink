# Style sampler

The three looks the team chooses from before any slide is built (RULES §8, spec 031 decision 5). Each look is drawn in dark and light on two slides: the title and "23 seconds to learn your eyes".

| Look | In one line |
|---|---|
| **Night Recording** | Blink's own dark instrument world (DESIGN.md colours and fonts); a recording strip runs under every slide |
| **Cinematic Aurora** | Soft coloured light, a glowing face, big centred type, frosted cards for charts |
| **Lab Paper** | The deck as a journal article: serif type, running head, numbered figures and captions |

- Open `index.html?look=night|aurora|paper&theme=dark|light&slide=title|mixture` in Chrome (add `&still` for the final frame). The face blinks and turns slowly.
- **The team's pick (12 Dec): Night Recording light, with Aurora's light.** Add `&glow=soft` or `&glow=rich` to a `look=night&theme=light` address; `stills/blend-*.jpg` and `stills/blend-sheet.jpg` show both strengths.
- **Lighting round 2 (12 Dec):** the blob light was rejected. Three studies replace it: `&light=key` (one directional light), `&light=ribbon` (the eye-openness trace as blurred light), `&light=halo` (light only on the face). See `stills/light-sheet.jpg`.
- **Round 3 (12 Dec), the team's direction:** the lit face (`&light=halo`), with quieter face colour and the top bar and recording strip as floating rounded glass panels like the chart card. See `stills/litface-title.jpg` and `stills/litface-mixture.jpg`.
- **Round 4 (12 Dec):** the three floating panels clashed (equal weight, near-miss edges). Two calmer frames on one grid (40 px margin, 22 px radius, every left edge on 112 px): `&chrome=strip` (only the strip and the chart card are rounded) and `&chrome=open` (only the chart card is rounded; the bars are text over hairlines). See `stills/frame-sheet.jpg`.
- `stills/` holds the twelve pictures and `sheet.jpg` (all twelve). Redraw them with `./render_stills.sh` from this folder.
- The data is the simulated study (`make demo`), drawn by `make_sample_data.R`: P01's 115 set-up frames, the curves R fitted, and three cut-offs. It is labelled simulated.
- The face is MediaPipe's canonical face mesh (`face-mesh.js`, Apache 2.0): a generic average face, not a person.
- Fonts: Atkinson Hyperlegible, Inter and Roboto Mono (`../vendor/fonts`, OFL); Geist (`fonts/`, OFL) for Aurora. Lab Paper uses the Mac's own Iowan Old Style for the sampler only. If the team picks it, the deck will ship an OFL serif instead.
