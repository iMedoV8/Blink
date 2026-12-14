# Blink documentation

Short documents and a build guide ([D-013](decisions.md)). Start with the plan.

## Read in this order

| # | Document | What it answers |
|---|---|---|
| 1 | [Project plan](PROJECT_PLAN.md) | What we build, why it stands out, how it works, the phases (one-minute summary at the top) |
| 2 | [Requirements](requirements.md) | Everything Blink must do, with a "done when" check for each |
| 3 | [Build guide](guide/start-here.md) | How to build it, step by step, one guide per role |
| 4 | [Design](design.md) | The app, the database, the params file, the detection steps, the screens |
| 5 | [Statistics](statistics.md) | Every statistic and test; also our analysis plan (frozen before the study) |
| 6 | [Study](study.md) | Volunteers, the session, the agreement, data handling |
| 7 | [Testing](testing.md) | The test for every requirement; acceptance and speed checks |
| 8 | [Team plan](team-plan.md) | Roles, timeline, how we work, risks, the demo |
| 9 | [Decisions](decisions.md) | What the team decided, and why |
| 10 | [Open questions](00-open-questions.md) | What the team still has to decide |
| 11 | [Glossary](glossary.md) | Every word and concept, explained simply |
| 12 | [Acceptance report](acceptance-report.md) | What has been verified and which study and demo checks remain |

**The build guide, one file per person:** [Start here](guide/start-here.md) · [Vision lead](guide/vision-lead.md) · [App lead](guide/app-lead.md) · [Model lead](guide/model-lead.md) · [Analysis lead](guide/analysis-lead.md)

**The screens:** [DESIGN.md](../DESIGN.md) (colours, fonts, warnings) and [design/README.md](../design/README.md) (every screen as a still image, and how to build it).

**Reference material:** the university brief belongs to the university, so it is not in this repository. [requirements.md](requirements.md) says in our own words what it asks for. Team members keep their copy at `docs/reference/university-brief.pdf`, which Git ignores.

## Sources of truth

If two documents disagree, this order wins, and the disagreement is reported to the team:
1. The university brief
2. [requirements.md](requirements.md)
3. [decisions.md](decisions.md)
4. [PROJECT_PLAN.md](PROJECT_PLAN.md)

## Keeping the documents right

- A document changes through a pull request, like code.
- A change to a requirement or a decision changes `requirements.md` or `decisions.md` first.
- Anything only the team can know (names, dates) is written `[TEAM TO FILL]`; unmeasured numbers say so. Nothing is invented.
- `make docs-check` checks that every link works, every requirement has a test in [testing.md](testing.md), and every document is listed on this page.
- `make docs` builds all of them into one Word file, `docs/build/out/Blink-Documentation-Pack.docx` (needs pandoc and Node.js).
