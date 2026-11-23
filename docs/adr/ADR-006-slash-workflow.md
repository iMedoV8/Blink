# ADR-006: Workflow copied from the Slash projects

- **Status:** Accepted (D-006, 2026-11-23)
- **Deciders:** Team

## Decision
Spec-kit per task, tests first, a local gate (`make check`, `make security`), CI `checks.yml` on every pull request, one task per pull request, squash merge.

## Consequences
Every code change is specified, reviewed and tested; documents follow the same pull-request flow.
