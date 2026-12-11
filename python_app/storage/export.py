"""Export Blink's brief event log as CSV."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from python_app.storage.db import export_brief_csv


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--session", metavar="SESSION_ID")
    args = parser.parse_args()
    source = args.db.expanduser().resolve()
    output = args.out.expanduser().resolve()
    if output == source or (output.exists() and source.exists() and output.samefile(source)):
        parser.error("--out must be different from --db")
    try:
        with closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True)) as conn:
            count = export_brief_csv(conn, output, args.session)
    except (OSError, sqlite3.Error) as error:
        parser.exit(1, f"Could not export the event log: {error}\n")
    print(f"Exported {count} rows to {output}")


if __name__ == "__main__":
    main()
