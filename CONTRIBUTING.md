# Contributing to Blink

Thank you for looking. Blink is a finished course project, so replies may be slow, but bug reports, questions and small pull requests are welcome.

## Before you start

- **Open an issue first** for anything larger than a small fix.
- **Set up your computer** with [docs/guide/start-here.md](docs/guide/start-here.md), then check that `make check PY=.venv/bin/python` passes.
- **Read two short files:** [AGENTS.md](AGENTS.md) (how the project works) and [RULES.md](RULES.md) (what every change must respect).

## The rules that matter most

1. **Python measures, R decides.** Never write a cut-off, a weight or a duration in Python. Estimate it in `r/blinkstats` and export it in the params file.
2. **Test on people the model never saw.** Count trials, events or people, never frames.
3. **A missing face is `Unknown`,** never `Normal`, and a missing value is NULL, never 0.
4. **No personal data.** Never attach video, photos of people, databases or names to an issue, a test or a pull request. Use the simulator.
5. **Nothing may present Blink as a safety device.**

## Sending a change

1. Fork the repository and create a branch.
2. Write the test first and watch it fail. Then write the code.
3. Run `make check PY=.venv/bin/python` and `make security`.
4. Open a pull request and fill in the template. Say plainly what you did not test.

By contributing, you agree that your work is published under the [MIT licence](LICENSE).
