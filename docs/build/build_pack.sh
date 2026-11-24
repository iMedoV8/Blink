#!/usr/bin/env bash
# Build the Word documentation pack (`make docs`).
# 1. Concatenate every document in reading order, with a page break between documents.
# 2. Render every Mermaid diagram to PNG with mermaid-cli (pinned); fails on a syntax error.
# 3. Convert to .docx with pandoc, with a table of contents.
# Output: docs/build/out/Blink-Documentation-Pack.docx (git-ignored).
set -euo pipefail

MMDC_VERSION="11.17.1"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DOCS="$ROOT/docs"
OUT="$DOCS/build/out"

command -v pandoc >/dev/null || { echo "pandoc not found (brew install pandoc)" >&2; exit 1; }
command -v npx >/dev/null || { echo "npx not found (install Node.js)" >&2; exit 1; }

FILES=(
  README.md
  PROJECT_SUMMARY.md
  00-open-questions.md
  01-initiation/01-project-charter.md
  01-initiation/02-vision-and-scope.md
  01-initiation/03-feasibility-study.md
  01-initiation/04-stakeholder-register.md
  01-initiation/05-literature-review.md
  02-planning/06-project-management-plan.md
  02-planning/07-work-breakdown-structure.md
  02-planning/08-risk-management-plan.md
  02-planning/09-communication-plan.md
  02-planning/10-configuration-management-plan.md
  02-planning/11-quality-assurance-plan.md
  requirements.md
  03-requirements/12-stakeholder-requirements.md
  03-requirements/13-software-requirements-specification.md
  03-requirements/14-use-case-model.md
  03-requirements/15-user-stories.md
  03-requirements/16-non-functional-requirements.md
  03-requirements/17-traceability-matrix.md
  04-design/18-software-architecture-document.md
  04-design/19-software-design-description.md
  04-design/20-database-design.md
  04-design/21-data-flow-diagrams.md
  04-design/22-interface-control-document.md
  04-design/23-statistical-methods-specification.md
  04-design/24-ui-ux-design-specification.md
  adr/README.md
  04-design/26-threat-model.md
  05-research/27-study-protocol.md
  05-research/28-statistical-analysis-plan.md
  05-research/29-data-management-plan.md
  05-research/30-ethics-pack.md
  05-research/31-annotation-guidelines.md
  05-research/32-model-card-and-datasheet.md
  06-verification/33-master-test-plan.md
  06-verification/34-test-case-specification.md
  06-verification/35-acceptance-test-plan.md
  07-delivery/36-coding-standards.md
  07-delivery/37-release-and-deployment-plan.md
  07-delivery/38-demo-plan.md
  08-implementation/40-implementation-guide.md
  08-implementation/41-vision-lead.md
  08-implementation/42-app-lead.md
  08-implementation/43-statistics-lead.md
  08-implementation/44-research-lead.md
  decisions.md
  glossary.md
)
# The ADRs themselves follow their index.
ADRS=()
while IFS= read -r f; do ADRS+=("adr/$(basename "$f")"); done < <(ls "$DOCS"/adr/ADR-*.md | sort)

rm -rf "$OUT"
mkdir -p "$OUT"
COMBINED="$OUT/combined.md"
PAGEBREAK=$'\n\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'

: > "$COMBINED"
add() {
  [[ -f "$DOCS/$1" ]] || { echo "missing: docs/$1" >&2; exit 1; }
  cat "$DOCS/$1" >> "$COMBINED"
  printf '%s' "$PAGEBREAK" >> "$COMBINED"
}
for f in "${FILES[@]}"; do
  add "$f"
  [[ "$f" == "adr/README.md" ]] && for a in "${ADRS[@]}"; do add "$a"; done
done

echo "Rendering Mermaid diagrams with mermaid-cli $MMDC_VERSION ..."
npx --yes "@mermaid-js/mermaid-cli@$MMDC_VERSION" \
  -i "$COMBINED" -o "$OUT/rendered.md" -e png -b white -s 2 -q

echo "Converting to Word with pandoc ..."
pandoc "$OUT/rendered.md" \
  --from markdown+pipe_tables+tex_math_dollars+raw_attribute \
  --to docx \
  --toc --toc-depth=2 \
  --resource-path="$OUT" \
  --metadata title="Blink — Documentation Pack" \
  --metadata subtitle="Pre-code documentation suite (draft for team review)" \
  -o "$OUT/Blink-Documentation-Pack.docx"

DIAGRAMS=$(ls "$OUT"/rendered-*.png 2>/dev/null | wc -l | tr -d ' ')
echo "Done: $OUT/Blink-Documentation-Pack.docx ($DIAGRAMS diagrams rendered)"
