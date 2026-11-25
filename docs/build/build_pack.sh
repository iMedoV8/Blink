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
  PROJECT_PLAN.md
  requirements.md
  design.md
  statistics.md
  study.md
  testing.md
  team-plan.md
  decisions.md
  00-open-questions.md
  glossary.md
  guide/start-here.md
  guide/vision-lead.md
  guide/app-lead.md
  guide/statistics-lead.md
  guide/research-lead.md
)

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
for f in "${FILES[@]}"; do add "$f"; done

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
  --metadata subtitle="Plan, design, study and build guide (draft for team review)" \
  -o "$OUT/Blink-Documentation-Pack.docx"

DIAGRAMS=$(ls "$OUT"/rendered-*.png 2>/dev/null | wc -l | tr -d ' ')
echo "Done: $OUT/Blink-Documentation-Pack.docx ($DIAGRAMS diagrams rendered)"
