# Configuration Management Plan

| | |
|---|---|
| Document ID | BLK-DOC-10 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Statistics lead, Research & reporting lead |
| Related | [RULES.md](../../RULES.md) §1, §6; [AGENTS.md](../../AGENTS.md); [Interface Control Document](../04-design/22-interface-control-document.md); [Release Plan](../07-delivery/37-release-and-deployment-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure after IEEE 828 |

---

## 1. Purpose

To keep every artefact that affects Blink's behaviour or results identified, versioned and reproducible: code, documents, the schema, the params file, the environment, and the data. A result in the paper must be traceable to the exact code, params and data that produced it.

## 2. Configuration items (CIs)

| CI | Location | Versioned by | Owner |
|---|---|---|---|
| Python source | `python_app/` | Git | App lead |
| R package | `r/blinkstats/` (`DESCRIPTION` version) | Git + package version | Statistics lead |
| Shiny app, Quarto sources | `r/shiny/`, `r/quarto/` | Git | Research & reporting lead |
| Database schema | `python_app/storage/schema.sql` + `schema_version` | Git + schema version number | App lead |
| Params file | `models/params_vX.json` | File version `X`, `params_version` field, Git | Statistics lead |
| Python environment | `python_app/requirements.txt`, `requirements-dev.txt` | Exact pins (`==`) once working | App lead |
| R environment | `r/renv.lock` | renv snapshot | Statistics lead |
| CI and gate | `.github/workflows/`, `Makefile` | Git | App lead |
| Documents | `docs/` | Git + document version in header | Document owner |
| Pre-registration | `docs/05-research/28-statistical-analysis-plan.md` | Git tag `prereg-v1.0` at freeze | Statistics lead |
| Study data | `data/blink.sqlite` (local only) | Not in Git; checksums + export versions | Research & reporting lead |
| Anonymised export | `data/export/blink_export_vN/` | Export version + SHA-256 manifest | Statistics lead |
| Model artefacts (YOLO weights) | Downloaded by script | Exact model name and checksum | Vision lead |

## 3. Version control

- **Repository:** GitHub `iMedoV8/Blink`, private.
- **Branches:**
  - `main` is protected: it always runs, and always rebuilds the analysis.
  - Each task gets one branch, `task/<task-id>-<short-name>`, from `main` (AGENTS.md).
  - Stacked branches only when one task truly depends on an unmerged one; otherwise wait for the merge.
- **Commits:** imperative summary under 72 characters; body says why; one logical change.
- **Merging:** pull request only; required checks green (RULES §6); review; squash merge.
- **Never committed:** participant data, the database, raw video, secrets, build outputs (`.gitignore`; gitleaks in the local gate and CI).

## 4. Versioning schemes

| Item | Scheme | Rule |
|---|---|---|
| Releases of the app and package | Semantic versioning `MAJOR.MINOR.PATCH` | Tag `vX.Y.Z` on `main` at each milestone release |
| Params file | Integer `params_vN.json`, plus the `params_version` field inside | New N for any change in values or structure; never edit a released file |
| Schema | Integer `schema_version` stored in the database | Each change adds a migration script `python_app/storage/migrations/NNN_<name>.sql` |
| Documents | `0.x` draft, `1.0` approved, then `+0.1` | Change-log line per version |
| Data exports | `blink_export_vN` | New N per export; manifest with SHA-256 of each file |

## 5. The params file lifecycle (the R → Python contract)

```mermaid
stateDiagram-v2
    [*] --> Draft: R training run
    Draft --> Validated: JSON Schema + R self-tests pass
    Validated --> Released: committed as params_vN.json, logged in decisions.md
    Released --> Frozen: tagged before Group E (prereg-v1.0)
    Released --> Superseded: params_vN+1 released
    Frozen --> Superseded: only after the study, as exploratory
    Superseded --> [*]
```

- Every session and event records the `params_version` it ran with (schema).
- `params_v1` is frozen before Group E; Group E is evaluated only with frozen params (RULES §3, R-20).
- The schema of the params file is defined in the [ICD](../04-design/22-interface-control-document.md).

## 6. Change control

| Change | Process |
|---|---|
| Code or document | Pull request; local gate; CI; review |
| Requirement | Edit `requirements.md` first, then SRS and RTM, in one pull request (SPMP §5.1) |
| Decision | New D-number; the old one is marked superseded, never deleted |
| Schema | Migration script + updated data dictionary + test, in one pull request |
| Params structure | ICD updated + both sides (R export, Python loader) + agreement test, in one pull request |
| Pre-registered analysis | Not changed after freeze; deviations are listed in the paper |

## 7. Builds and releases

- **Local gate:** `make check`, `make security` before every push (RULES §5).
- **CI:** `checks.yml` on every pull request and push to `main`.
- **Reproducible environment:**
  - Python: `pip install -r` with exact pins.
  - R: `renv::restore()`.
- **Documentation pack:** `make docs` builds the Word pack from the tagged commit.
- **Release:** see the [Release & Deployment Plan](../07-delivery/37-release-and-deployment-plan.md).

## 8. Status accounting and audits

- The RTM shows, per requirement, which tests cover it and whether they pass.
- At each milestone, the CM owner checks that the tag, the params version, the schema version and the export manifest match what the milestone report claims.
- The paper's reproducibility appendix lists: git commit, params version, schema version, export version, Python and R package versions.
