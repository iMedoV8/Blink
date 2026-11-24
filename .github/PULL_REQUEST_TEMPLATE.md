<!-- One task per pull request. Read AGENTS.md and RULES.md §6 first. -->

## What changed

<!-- Two or three sentences, in your own words: the problem and what this does about it. -->

Spec: `specs/NNN-name/` <!-- or "none: small fix" -->

Requirement IDs that now pass (`docs/requirements.md`): <!-- e.g. EVENT-LOG, ANALYSIS -->

## How it was tested

<!-- The result of the local gate, and anything you checked by hand. -->

- [ ] `make check` passes
- [ ] `make security` passes
- [ ] The live app runs on the demo laptop (if it changed)
- [ ] `quarto render` rebuilds the paper and reports (if the analysis changed; not set up yet)

## Not tested

<!-- Say plainly what you could not run or check. -->

## Rules and performance

- Statistical-integrity and privacy rules touched (`RULES.md` §3): <!-- or "none" -->
- Numbers estimated by this change, and the R function that estimates each: <!-- or "none" -->
- Speed targets touched (`SPEED-…`), with the number before and after: <!-- or "none" -->
- Second review needed (split, pre-registration, metrics, personal data)? <!-- yes / no, and who reviewed -->

## Screenshots or plots

<!-- For a visible change: light and dark. For an analysis change: the figure before and after. -->

## Reversible?

<!-- Can this be undone by reverting the commit? What could break? -->

## Coding agent

<!-- Did you use one? Which, and for how much of the change? You are responsible for every line. -->
