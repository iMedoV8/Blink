# Annotation Guidelines

| | |
|---|---|
| Document ID | BLK-DOC-31 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, all annotators |
| Related | [Study Protocol](27-study-protocol.md) §6, [SAP](28-statistical-analysis-plan.md) §8, [UI spec S-07](../04-design/24-ui-ux-design-specification.md), [Glossary](../glossary.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft |

---

## 1. Purpose

Annotators decide **what the participant actually did** in each staged trial. These labels are the ground truth for every accuracy figure (ACCURACY, H1, H4), so they must be consistent between people and independent of the system's predictions.

## 2. Who annotates and how

| Role | Source | When | Blind to |
|---|---|---|---|
| **Annotator A** | The live session: the observer sits beside the operator and notes deviations in real time; labels are entered right after the session | Same day | The system's predictions (the observer does not watch the state card) |
| **Annotator B** | Consented clips plus operator notes, in the annotation form (S-07) | After the session | The instructed behaviour, the predictions, and annotator A's label |
| **Adjudicator** | Both labels plus notes (plus clip if available) | When A ≠ B | Predictions |

Without a consented clip, only annotator A labels that trial, and it is excluded from the κ calculation (OQ-06).

## 3. Labels

Each trial gets exactly **one** label: the behaviour that was **mainly** shown during the trial window.

| Label | Choose it when… | Typical cues |
|---|---|---|
| **Normal** | The participant faces the road position, hands at the desk edge or resting, natural blinking, no other behaviour for most of the window | Includes a phone or cup **visible but untouched** |
| **Drowsy** | Eyes closed for about 1 s or more at least once, or clearly slow and heavy blinks, head drooping or nodding, or a yawn, as the main behaviour | Acted tiredness counts: we label what was *shown*, not what was felt |
| **Distracted** | Head and/or eyes turned clearly away from the road position (mirror marker, side, over the shoulder) for about 1 s or more | Not a quick glance under about 0.5 s |
| **Using Phone** | The phone is held **and** used: at the ear, or looked at and touched | Picking it up without using it is Normal unless the use follows within the window |
| **Eating** | Food is brought to the mouth and bitten, or chewing is clearly visible | Holding food without biting: Normal |
| **Drinking** | A cup or bottle is raised to the mouth and tilted | Holding it at chest level: Normal |
| **Unknown** | The behaviour cannot be judged: face or hands out of view for most of the window, the participant left the frame, or the clip is missing and the live note is unclear | Use sparingly; explain in the note |

## 4. Decision rules for hard cases

1. **Two behaviours in one trial:** label the one that lasted longest. If they were about equal, use the priority Drowsy > Using Phone > Distracted > Drinking > Eating > Normal (the same priority as the display rule, CLASSIFY-3). Add a note.
2. **Instruction not followed:** label what was done, not what was asked. For example, "drink" was asked but the participant only held the bottle → Normal, with a note.
3. **Behaviour partly outside the window:** count only what falls inside the trial window shown in the form.
4. **Laughing or talking:** ignore unless it hides the face for most of the window (then Unknown).
5. **Glasses glare hiding the eyes:** judge the head and hands as usual. If the eyes cannot be seen during a Drowsy instruction, label Unknown.
6. **When in doubt** between a behaviour and Normal: choose the behaviour only if a neutral observer would clearly see it.

## 5. Procedure

1. **Training:** before real annotation, all annotators label the same 20 pilot trials (team members acting). Compare the labels and discuss every disagreement. Refine §3–§4 and raise the version. Repeat until κ ≥ 0.6 on the pilot (proposed threshold).
2. **Annotator A:** keeps a notes sheet during the session (trial number, deviation, comment) and enters the labels in the form within 24 hours.
3. **Annotator B:** labels in the form, one trial at a time. The form shows nothing about the instructed behaviour or predictions (QS-23).
4. **Adjudication:** the adjudicator reviews every disagreement and records `true_label` with a short reason. The adjudicator is not annotator A or B for that session, where possible.
5. **Freeze:** after adjudication, the labels are locked before any evaluation code runs on Group E (SAP §3).

## 6. Agreement

R computes **Cohen's κ** between A and B over the trials both labelled, overall and per behaviour, with 95% intervals (SAP §8). Interpretation follows the common Landis and Koch bands (0.61–0.80 substantial, above 0.80 almost perfect), used as a description, not a pass/fail rule. If κ < 0.6 in the first two Group E sessions, annotation pauses, the guidelines are revised, and those sessions are re-annotated (risk R-11).

## 7. Records

- Labels: `trials.label_a`, `trials.label_b`, `trials.true_label`.
- Notes: `trials.operator_note` (schema v2, G8) and the adjudication reason (to be added: `trials.adjudication_note`, part of OQ-17).
- The guideline version used is recorded with each annotation batch.
