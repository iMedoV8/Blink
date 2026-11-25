# Blink

An Advanced Statistics university project: a webcam driver monitor where every decision is a statistical decision. Python runs the live detection; R estimates every rule it uses and does every analysis. Start with `docs/PROJECT_PLAN.md` and `docs/requirements.md`.

The rules for working here are in two files, loaded below. Follow them on every task.

@AGENTS.md
@RULES.md

**Statistical integrity, participant privacy and performance come first.** Every plan says which rules in `RULES.md` §3 and which speed targets (`SPEED-…`) it touches, and every change passes the local gate in `RULES.md` §5 before it is pushed.

**The boundary rule (D-002): Python measures, R decides how to decide.** If you are about to write a threshold, a coefficient or a statistic in Python, stop: it belongs in `r/blinkstats`, exported through `models/params_vN.json`.

**Before any design work** (the live window, the Shiny dashboard, a report theme), use the `impeccable` skill to meet `RULES.md` §8: show new screens to the team as stills before building them.

**Team documents stay tool-neutral.** Not every teammate uses an AI assistant; write guides and plans so every step can be done by hand.

## Skills in this project

Every task needs a one-page spec (`RULES.md` §1). Spec-kit is the optional way to produce it (D-014). Do not use the GSD skills or other planning workflows.

| Skill | Use it when |
|---|---|
| `speckit-*` | Optional: drafting a task's spec, plan and task list, then implementing it |
| `impeccable` | Any design or interface work |
| `grill-me` (it runs `grilling`) | The team wants a plan, a study design or a decision stress-tested before it is recorded |
| `codebase-design` | Designing a module's interface (a Python package or an R function family) |
| `diagnosing-bugs` | Anything broken, failing or slow, including a statistic that looks wrong |
| `e2e` | End-to-end tests for the Shiny dashboard |
| `pr` | Writing a pull request body (add the fields `RULES.md` §6 requires) |
| `handoff` | Ending a session; the lasting record goes in `docs/` (decisions in `docs/decisions.md`) |
| `codex-delegate` | Handing implementation, a second opinion or a code review to Codex. You stay the orchestrator. |

The principles of these skills that must hold all the time are written into `AGENTS.md` under "Working principles", so they apply without the skill being invoked.
