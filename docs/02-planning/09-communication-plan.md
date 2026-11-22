# Communication Plan

| | |
|---|---|
| Document ID | BLK-DOC-09 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Stakeholder Register](../01-initiation/04-stakeholder-register.md), [SPMP](06-project-management-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

## 1. Principles

- **Decisions are written down.** A decision made in a meeting or chat is not final until it is in `decisions.md` with a D-number.
- **Work is discussed where it lives.** Code and document feedback goes in pull-request comments, not in chat, so it stays with the change.
- **No personal data in shared channels.** Participant names, faces and contact details never go in GitHub or group chats; only participant codes.
- **Ask early.** A blocker is raised the day it appears, not at the weekly meeting.

## 2. Channels

| Channel | Used for | Not used for |
|---|---|---|
| GitHub pull requests | Reviewing every change (code and documents) | Decisions not yet agreed |
| GitHub issues | Bugs, proposals, open questions that need discussion | Personal data |
| `docs/decisions.md` | The record of decisions | Discussion |
| `docs/00-open-questions.md` | Questions waiting for a team decision | — |
| Team chat `[TEAM TO FILL]` | Quick coordination, scheduling sessions | Decisions, personal data, files |
| Weekly meeting (in person or call) | Status, risks, decisions | Long technical debates (move to an issue) |
| Email to the instructor | Formal questions (ethics route, scope) and milestone updates | Day-to-day work |

## 3. Meetings and reports

| Event | When | Who | Agenda / content | Output |
|---|---|---|---|---|
| Kick-off | Once, at the start | Team | Approve the documents, assign roles (OQ-10), answer open questions | Decisions recorded |
| Weekly meeting | Weekly, 30–45 min `[TEAM TO FILL: day/time]` | Team | Work packages done/in progress/blocked; top risks; open questions; next week | Notes in `docs/meetings/YYYY-MM-DD.md`; status in the WBS |
| Milestone review | At M0–M8 | Team (+ instructor optional) | Exit evidence; deviations; re-plan | Milestone report |
| Study day briefing | Before each session block | Session staff | Protocol checklist, roles, props | Checklist signed |
| Pre-registration sign-off | Before Group E | Team | SAP review | SAP v1.0, D-number |
| Demo rehearsal | Twice before the demo | Team | Full run + fallback | Rehearsal notes |

## 4. Communication with stakeholders

| Stakeholder | What they need | How | When | Owner |
|---|---|---|---|---|
| Course instructor | Scope confirmation, ethics route, milestone progress, final demo invitation | Email; meeting if needed | Week 1 (scope + ethics), each milestone (optional), final | Research & reporting lead |
| Ethics / data-protection office | Ethics application, DPIA | Their process `[TEAM TO FILL]` | Before recruitment | Research & reporting lead |
| Participants | What the study involves, rights, how data is handled, results summary if wanted | Information sheet, consent form, debrief | Recruitment, session, after the study | Research & reporting lead |
| Annotators | Guidelines, schedule | Annotation guidelines; briefing | Before annotation | Research & reporting lead |

## 5. Escalation path

1. Raise it with the work package owner (chat or issue).
2. If not solved in 2 working days, bring it to the weekly meeting or an ad-hoc call.
3. If it affects scope, the study or the deadline, the team decides and records a D-number.
4. If it needs the university (ethics, assessment rules), the research & reporting lead emails the instructor.

## 6. Meeting notes template

```markdown
# Meeting YYYY-MM-DD
Present: …
## Done since last time
## In progress / blocked
## Risks (new, changed, triggered)
## Decisions (each becomes a D-number in decisions.md)
## Actions (owner, due)
```
