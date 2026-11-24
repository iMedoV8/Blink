# Blink — Documentation Map

| | |
|---|---|
| Document ID | BLK-DOC-00 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [PROJECT_PLAN.md](PROJECT_PLAN.md), [requirements.md](requirements.md), [decisions.md](decisions.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft of the documentation map |

---

This folder holds every document the project needs **before any code is written**. It follows the industry standards listed below, adapted to a university Advanced Statistics project. Every document is Markdown, with diagrams in Mermaid so they render on GitHub. `make docs` builds them all into one Word documentation pack (`docs/build/Blink-Documentation-Pack.docx`).

## Sources of truth

When two documents disagree, the one higher in this list wins, and the disagreement goes in [00-open-questions.md](00-open-questions.md):

1. The university brief: [reference/university-brief.pdf](reference/university-brief.pdf)
2. [requirements.md](requirements.md): the requirement names (DROWSINESS, DASHBOARD, …)
3. [decisions.md](decisions.md): what the team decided (D-numbers), mirrored in [adr/](adr/)
4. [PROJECT_PLAN.md](PROJECT_PLAN.md): the design

Every other document cites these. None of them rewords a requirement or a decision.

## Reading order

New to the project? Read these first, in order:
1. **[Project Summary](PROJECT_SUMMARY.md)**: the whole plan on a few pages
   - Ready to build? Go to the **[Implementation Guide](08-implementation/40-implementation-guide.md)**: from a fresh laptop to the finished project, step by step, with one guide per team member.
2. [Vision & Scope](01-initiation/02-vision-and-scope.md)
3. [Project Charter](01-initiation/01-project-charter.md)
4. [Software Requirements Specification](03-requirements/13-software-requirements-specification.md)
5. [Software Architecture Document](04-design/18-software-architecture-document.md)
6. [Glossary](glossary.md)

## The document set

| ID | Document | Standard or basis | Status |
|---|---|---|---|
| BLK-DOC-00 | Documentation map (this file) | — | Draft |
| BLK-DOC-00a | [Project summary](PROJECT_SUMMARY.md) | — | Draft |
| BLK-DOC-00b | [Open questions](00-open-questions.md) | — | Draft |
| BLK-DOC-39 | [Glossary & acronyms](glossary.md) | — | Draft |
| **01 Initiation** | | | |
| BLK-DOC-01 | [Project Charter](01-initiation/01-project-charter.md) | PMBOK | Draft |
| BLK-DOC-02 | [Vision & Scope](01-initiation/02-vision-and-scope.md) | Wiegers, *Software Requirements* | Draft |
| BLK-DOC-03 | [Feasibility Study](01-initiation/03-feasibility-study.md) | — | Draft |
| BLK-DOC-04 | [Stakeholder Register & RACI](01-initiation/04-stakeholder-register.md) | PMBOK | Draft |
| BLK-DOC-05 | [Literature Review](01-initiation/05-literature-review.md) | Academic | Draft |
| **02 Project management** | | | |
| BLK-DOC-06 | [Software Project Management Plan](02-planning/06-project-management-plan.md) | ISO/IEC/IEEE 16326 | Draft |
| BLK-DOC-07 | [Work Breakdown Structure](02-planning/07-work-breakdown-structure.md) | PMBOK | Draft |
| BLK-DOC-08 | [Risk Management Plan & Register](02-planning/08-risk-management-plan.md) | ISO 31000 style | Draft |
| BLK-DOC-09 | [Communication Plan](02-planning/09-communication-plan.md) | PMBOK | Draft |
| BLK-DOC-10 | [Configuration Management Plan](02-planning/10-configuration-management-plan.md) | IEEE 828 | Draft |
| BLK-DOC-11 | [Quality Assurance Plan](02-planning/11-quality-assurance-plan.md) | IEEE 730 | Draft |
| **03 Requirements** | | | |
| BLK-DOC-12 | [Stakeholder Requirements Specification](03-requirements/12-stakeholder-requirements.md) | ISO/IEC/IEEE 29148 | Draft |
| BLK-DOC-13 | [Software Requirements Specification](03-requirements/13-software-requirements-specification.md) | ISO/IEC/IEEE 29148 | Draft |
| BLK-DOC-14 | [Use-Case Model](03-requirements/14-use-case-model.md) | UML | Draft |
| BLK-DOC-15 | [User Stories & Acceptance Criteria](03-requirements/15-user-stories.md) | Agile / Gherkin | Draft |
| BLK-DOC-16 | [Non-Functional Requirements & Quality Scenarios](03-requirements/16-non-functional-requirements.md) | ISO/IEC 25010 | Draft |
| BLK-DOC-17 | [Requirements Traceability Matrix](03-requirements/17-traceability-matrix.md) | — | Draft |
| **04 Design** | | | |
| BLK-DOC-18 | [Software Architecture Document](04-design/18-software-architecture-document.md) | arc42 + C4 | Draft |
| BLK-DOC-19 | [Software Design Description](04-design/19-software-design-description.md) | IEEE 1016 | Draft |
| BLK-DOC-20 | [Database Design: ERD & Data Dictionary](04-design/20-database-design.md) | — | Draft |
| BLK-DOC-21 | [Data Flow Diagrams](04-design/21-data-flow-diagrams.md) | Yourdon/DeMarco | Draft |
| BLK-DOC-22 | [Interface Control Document](04-design/22-interface-control-document.md) | — | Draft |
| BLK-DOC-23 | [Algorithm & Statistical Methods Specification](04-design/23-statistical-methods-specification.md) | — | Draft |
| BLK-DOC-24 | [UI/UX Design Specification](04-design/24-ui-ux-design-specification.md) | — | Draft |
| BLK-DOC-25 | [Architecture Decision Records](adr/README.md) | Nygard ADR | Draft |
| BLK-DOC-26 | [Threat Model & Privacy by Design](04-design/26-threat-model.md) | STRIDE | Draft |
| **05 Research & ethics** | | | |
| BLK-DOC-27 | [Study Protocol](05-research/27-study-protocol.md) | — | Draft |
| BLK-DOC-28 | [Statistical Analysis Plan](05-research/28-statistical-analysis-plan.md) | Gamble et al. 2017 | Draft |
| BLK-DOC-29 | [Data Management Plan](05-research/29-data-management-plan.md) | — | Draft |
| BLK-DOC-30 | [Ethics Pack](05-research/30-ethics-pack.md) | University DPIA guidance | Draft |
| BLK-DOC-31 | [Annotation Guidelines](05-research/31-annotation-guidelines.md) | — | Draft |
| BLK-DOC-32 | [Model Card & Datasheet](05-research/32-model-card-and-datasheet.md) | Mitchell 2019, Gebru 2021 | Draft |
| **06 Verification** | | | |
| BLK-DOC-33 | [Master Test Plan](06-verification/33-master-test-plan.md) | ISO/IEC/IEEE 29119-3 | Draft |
| BLK-DOC-34 | [Test Case Specification](06-verification/34-test-case-specification.md) | ISO/IEC/IEEE 29119-3 | Draft |
| BLK-DOC-35 | [Acceptance Test Plan](06-verification/35-acceptance-test-plan.md) | — | Draft |
| **07 Delivery** | | | |
| BLK-DOC-36 | [Coding Standards & Dev Environment](07-delivery/36-coding-standards.md) | PEP 8, tidyverse style | Draft |
| BLK-DOC-37 | [Release & Deployment Plan](07-delivery/37-release-and-deployment-plan.md) | — | Draft |
| BLK-DOC-38 | [Demo & Presentation Plan](07-delivery/38-demo-plan.md) | — | Draft |
| **08 Implementation guide** | | | |
| BLK-DOC-40 | [Implementation Guide: start here](08-implementation/40-implementation-guide.md) | — | Draft |
| BLK-DOC-41 | [Vision lead guide](08-implementation/41-vision-lead.md) | — | Draft |
| BLK-DOC-42 | [App lead guide](08-implementation/42-app-lead.md) | — | Draft |
| BLK-DOC-43 | [Statistics lead guide](08-implementation/43-statistics-lead.md) | — | Draft |
| BLK-DOC-44 | [Research & reporting lead guide](08-implementation/44-research-lead.md) | — | Draft |

## Document control

- **Header.** Every document starts with the same header table (ID, version, status, owner, reviewers, related, last updated) and a change log. `make docs-check` fails if one is missing.
- **Status values.** `Draft — awaiting team review` → `Reviewed` (a second team member read it and the comments are resolved) → `Approved` (the team agreed; recorded in `decisions.md` when it settles something).
- **Versions.** 0.x while draft; 1.0 at approval; +0.1 for each later change, with a change-log line.
- **Placeholders.** Anything only the team can know (names, dates, the university's ethics route, the demo laptop) is written `[TEAM TO FILL]`. Unmeasured numbers are marked *proposed*. Nothing is invented.
- **Changes.** A document changes through a pull request like code (RULES.md §1). A change to a requirement or a decision changes `requirements.md` or `decisions.md` first.
- **IDs.** Documents `BLK-DOC-NN`; requirements as in `requirements.md`; sub-requirements `DROWSINESS-1`; use cases `UC-NN`; user stories `US-NN`; quality scenarios `QS-NN`; risks `R-NN`; test cases `TEST-<NAME>-<n>`; threats `T-NN`; open questions `OQ-NN`; ADRs `ADR-NNN`.

## Standards this set follows

| Area | Standard or template | How it is used here |
|---|---|---|
| Requirements | ISO/IEC/IEEE 29148:2018 | Structure of the StRS and SRS; qualities of a good requirement |
| Project management plan | ISO/IEC/IEEE 16326:2019 | Sections of the SPMP |
| Configuration management | IEEE 828 | CM plan |
| Quality assurance | IEEE 730 | QA plan |
| Software design | IEEE 1016-2009 | Design viewpoints in the SDD |
| Architecture | arc42 (12 sections) and the C4 model | Architecture document and its diagrams |
| Quality model | ISO/IEC 25010 | Non-functional requirements |
| Testing | ISO/IEC/IEEE 29119-3:2021 | Test plan and test case specification |
| Statistical analysis plan | Gamble et al., *JAMA* 2017 | SAP contents |
| ML documentation | Model Cards (Mitchell et al. 2019); Datasheets for Datasets (Gebru et al. 2021) | Model card and datasheet |
| Decisions | Nygard ADR format | `adr/` |
| Privacy | University DPIA guidance (biometric data is special-category data) | Ethics pack and threat model |

The ISO and IEEE standards are paid documents. These templates follow their public tables of contents and published summaries, not the full texts.
