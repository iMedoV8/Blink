"""Consistency check for the documentation (`make docs-check`).

Fails (exit 1) when:
  1. a relative Markdown link points to a missing file or a missing heading anchor;
  2. a requirement name in docs/requirements.md has no test in docs/testing.md,
     or testing.md names a requirement that does not exist;
  3. a document in docs/ is not listed in docs/README.md (the documentation map),
     or the map lists a file that does not exist.

Standard library only, so it runs in CI without extra packages.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
# Requirement names are upper-case words joined by hyphens, e.g. DROWSINESS, SPEED-FPS.
REQ_RE = re.compile(r"^\| ([A-Z]{3,}(?:-[A-Z]+)*) \|", re.M)
# A row of the test list: | TEST-NAME-n | REQUIREMENT | ...
TEST_ROW_RE = re.compile(r"^\| TEST-[A-Z]+(?:-[A-Z]+)*-\d+ \| ([A-Z]{3,}(?:-[A-Z]+)*) \|", re.M)


def slugify(heading: str) -> str:
    """GitHub-style anchor for a heading."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)  # inline code keeps its text
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # links keep their text
    text = text.strip().lower()
    out = []
    for ch in text:
        if ch in " -":
            out.append("-")
        elif ch == "_" or ch.isalnum() or unicodedata.category(ch).startswith("L"):
            out.append(ch)
    return "".join(out)


def anchors(md: Path) -> set[str]:
    found: set[str] = set()
    counts: dict[str, int] = {}
    in_code = False
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        m = None if in_code else HEADING_RE.match(line)
        if m:
            slug = slugify(m.group(2))
            n = counts.get(slug, 0)
            found.add(slug if n == 0 else f"{slug}-{n}")
            counts[slug] = n + 1
    return found


def strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def check_links(files: list[Path]) -> list[str]:
    errors = []
    cache: dict[Path, set[str]] = {}
    for f in files:
        for target in LINK_RE.findall(strip_code(f.read_text(encoding="utf-8"))):
            if re.match(r"^[a-z]+:", target) or target.startswith("mailto:"):
                continue
            path_part, _, anchor = target.partition("#")
            dest = f if not path_part else (f.parent / path_part).resolve()
            if not dest.exists():
                errors.append(f"{f.relative_to(ROOT)}: broken link -> {target}")
                continue
            if anchor and dest.suffix == ".md":
                if dest not in cache:
                    cache[dest] = anchors(dest)
                if anchor not in cache[dest]:
                    errors.append(f"{f.relative_to(ROOT)}: missing anchor -> {target}")
    return errors


def check_tests_cover_requirements() -> list[str]:
    errors = []
    reqs = set(REQ_RE.findall((DOCS / "requirements.md").read_text(encoding="utf-8")))
    tested = set(TEST_ROW_RE.findall((DOCS / "testing.md").read_text(encoding="utf-8")))
    for name in sorted(reqs - tested):
        errors.append(f"testing.md: no test for requirement {name}")
    for name in sorted(tested - reqs):
        errors.append(f"testing.md: test names unknown requirement {name}")
    return errors


def check_index(files: list[Path]) -> list[str]:
    errors = []
    index = DOCS / "README.md"
    listed = set()
    for target in LINK_RE.findall(index.read_text(encoding="utf-8")):
        path_part = target.partition("#")[0]
        if path_part.endswith(".md") and not re.match(r"^[a-z]+:", path_part):
            listed.add((index.parent / path_part).resolve())
    for f in files:
        if f != index and f.resolve() not in listed:
            errors.append(f"docs/README.md: {f.relative_to(ROOT)} is not in the documentation map")
    return errors


def main() -> int:
    files = sorted(
        p for p in DOCS.rglob("*.md") if not {"reference", "build"} & set(p.relative_to(DOCS).parts)
    )
    errors = (
        check_links(files + [ROOT / "README.md"])
        + check_tests_cover_requirements()
        + check_index(files)
    )
    for e in errors:
        print(f"docs-check: {e}")
    print(f"docs-check: {len(files)} documents, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
