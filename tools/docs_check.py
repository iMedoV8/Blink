"""Consistency check for the documentation suite (`make docs-check`).

Fails (exit 1) when:
  1. a BLK-DOC document lacks its header table or change log;
  2. a relative Markdown link points to a missing file or a missing heading anchor;
  3. a requirement name in docs/requirements.md has no sub-requirements in the SRS
     (speed targets excepted), is missing from the RTM CSV, or has no test case there;
  4. a test case cited in the SRS or the RTM is missing from the test case catalogue;
  5. a document listed in docs/README.md is missing or carries a different Document ID.

Standard library only, so it runs in CI without extra packages.
"""

from __future__ import annotations

import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

# Source-of-truth files that predate the suite and have their own format.
HEADER_EXEMPT = {"PROJECT_PLAN.md", "requirements.md", "decisions.md"}

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
# Requirement names are upper-case words joined by hyphens, e.g. DROWSINESS, SPEED-FPS.
REQ_RE = re.compile(r"^\| ([A-Z]{3,}(?:-[A-Z]+)*) \|", re.M)
TC_RE = re.compile(r"TEST-[A-Z]+(?:-[A-Z]+)*-\d+")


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


def check_headers(files: list[Path]) -> list[str]:
    errors = []
    for f in files:
        if f.name in HEADER_EXEMPT or f.match("adr/ADR-*.md"):
            continue
        text = f.read_text(encoding="utf-8")
        if "| Document ID | BLK-DOC-" not in text:
            errors.append(f"{f.relative_to(ROOT)}: missing header table (Document ID)")
        if "## Change log" not in text:
            errors.append(f"{f.relative_to(ROOT)}: missing '## Change log'")
    return errors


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


def check_traceability() -> list[str]:
    errors = []
    req_ids = REQ_RE.findall((DOCS / "requirements.md").read_text(encoding="utf-8"))
    srs = (DOCS / "03-requirements/13-software-requirements-specification.md").read_text(
        encoding="utf-8"
    )
    with (DOCS / "03-requirements/rtm.csv").open(encoding="utf-8", newline="") as fh:
        rtm = {row["requirement"]: row for row in csv.DictReader(fh)}
    catalogue_text = (DOCS / "06-verification/34-test-case-specification.md").read_text(
        encoding="utf-8"
    )
    catalogue = set(re.findall(r"^\| (TEST-[A-Z]+(?:-[A-Z]+)*-\d+) \|", catalogue_text, re.M))

    for rid in req_ids:
        if not rid.startswith("SPEED") and not re.search(rf"^\| {rid}-\d+ \|", srs, re.M):
            errors.append(f"SRS: no sub-requirements for {rid}")
        row = rtm.get(rid)
        if row is None:
            errors.append(f"RTM: {rid} missing")
        elif not row["test_cases"].strip():
            errors.append(f"RTM: {rid} has no test cases")

    cited = set(TC_RE.findall(srs)) | {
        tc for row in rtm.values() for tc in TC_RE.findall(row["test_cases"])
    }
    for tc in sorted(cited - catalogue):
        errors.append(f"Test catalogue: {tc} cited but not specified")
    return errors


def check_index() -> list[str]:
    errors = []
    index = DOCS / "README.md"
    for doc_id, target in re.findall(
        r"^\| (BLK-DOC-\d+[ab]?) \| \[[^\]]+\]\(([^)]+)\)", index.read_text(encoding="utf-8"), re.M
    ):
        dest = (index.parent / target).resolve()
        if not dest.exists():
            errors.append(f"Index: {doc_id} -> {target} missing")
        elif f"| Document ID | {doc_id} |" not in dest.read_text(encoding="utf-8"):
            errors.append(f"Index: {target} does not carry Document ID {doc_id}")
    return errors


def main() -> int:
    files = sorted(
        p for p in DOCS.rglob("*.md") if not {"reference", "build"} & set(p.relative_to(DOCS).parts)
    )
    errors = (
        check_headers(files)
        + check_links(files + [ROOT / "README.md"])
        + check_traceability()
        + check_index()
    )
    for e in errors:
        print(f"docs-check: {e}")
    print(f"docs-check: {len(files)} documents, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
