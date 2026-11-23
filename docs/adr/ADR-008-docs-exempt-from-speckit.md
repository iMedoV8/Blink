# ADR-008: Documentation work is exempt from spec-kit

- **Status:** Accepted (D-008, 2026-11-23)
- **Deciders:** Team

## Context
Spec-kit features need requirements and design documents as inputs. Writing those documents through spec-kit would be circular.

## Decision
Work packages that only produce documents in `docs/` skip spec-kit. They still go through pull requests and review.

## Consequences
Code work always cites these documents; the documents cite the brief, `requirements.md` and `decisions.md`.
