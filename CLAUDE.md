# SENTINEL AI

An Advanced Statistics university project: a webcam driver monitor where every decision is a statistical decision. Python runs the live detection; R estimates every rule it uses and does every analysis. Start with `docs/PROJECT_PLAN.md` and `docs/requirements.md`.

The rules for working here are in two files, loaded below. Follow them on every task.

@AGENTS.md
@RULES.md

**Statistical integrity, participant privacy and performance come first.** Every plan says which rules in `RULES.md` §3 and which `NFR-PERF` targets it touches, and every change passes the local gate in `RULES.md` §5 before it is pushed.

**The boundary rule (D-002): Python measures, R decides how to decide.** If you are about to write a threshold, a coefficient or a statistic in Python, stop: it belongs in `r/sentinelstats`, exported through `models/params_vX.json`.

**Before any design work** (the live window, the Shiny dashboard, a report theme), use the `impeccable` skill; it is required, not optional. Show new screens to the team as stills before building them.

## Skills in this project

Spec-kit is the build workflow here. Do not use the GSD skills or other planning workflows.

| Skill | Use it when |
|---|---|
| `speckit-*` | Building any task: specify, clarify, plan, tasks, analyze, implement |
| `impeccable` | Any design or interface work |
| `grill-me` (it runs `grilling`) | The team wants a plan, a study design or a decision stress-tested before it is recorded |
| `codebase-design` | Designing a module's interface (a Python package or an R function family) |
| `diagnosing-bugs` | Anything broken, failing or slow, including a statistic that looks wrong |
| `e2e` | End-to-end tests for the Shiny dashboard or the Quarto website |
| `pr` | Writing a pull request body (add the fields `RULES.md` §6 requires) |
| `handoff` | Ending a session; the lasting record goes in `docs/` (decisions in `docs/decisions.md`) |
| `codex-delegate` | Handing implementation, a second opinion or a code review to Codex. You stay the orchestrator. |

The principles of these skills that must hold all the time are written into `AGENTS.md` under "Working principles", so they apply without the skill being invoked.
