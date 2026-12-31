"""
Sync _data/metadata.csv from a Google Sheet published as CSV, or check the
local CSV. Standard library only.

    # Download the published sheet, check it, and write _data/metadata.csv
    python scripts/sync_metadata.py --url "https://docs.google.com/.../pub?output=csv"

    # Only check the CSV already in the repository (used by the build)
    python scripts/sync_metadata.py --check

The sheet URL is taken from, in order: --url, the METADATA_SHEET_CSV_URL
environment variable, or `metadata_sheet_csv_url` in _config.yml.

Before writing, the sheet is normalised (header names lower-cased with
underscores, blank rows and unnamed columns dropped, cells trimmed) and
checked. Problems that would break the site are errors, and nothing is written:
  * a required column is missing
  * a row has no filename, or two rows share a filename
  * a filename has no matching file in assets/mei/
  * the sheet has far fewer rows than the current CSV (likely an accident;
    pass --allow-shrink to accept it)
Other issues (an empty title, a non-numeric voice count, ...) are warnings.

When run inside GitHub Actions, writes changed=true|false to $GITHUB_OUTPUT.
"""

import argparse
import csv
import io
import os
import re
import sys
import urllib.request
from pathlib import Path

from dates import parse_date

REPO_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = REPO_ROOT / "_data" / "metadata.csv"
MEI_DIR = REPO_ROOT / "assets" / "mei"
CONFIG_PATH = REPO_ROOT / "_config.yml"

REQUIRED_COLUMNS = ["composer", "title", "filename"]
EXPECTED_COLUMNS = ["score_editor", "mei_editor", "voices", "corpus", "date"]
SHRINK_LIMIT = 0.5  # refuse if the new sheet has fewer than half the rows

IN_ACTIONS = os.environ.get("GITHUB_ACTIONS") == "true"


def warn(msg):
    print(f"::warning::{msg}" if IN_ACTIONS else f"WARNING: {msg}")


def error(msg):
    print(f"::error::{msg}" if IN_ACTIONS else f"ERROR: {msg}")


def normalize_header(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def parse(text: str):
    """Return (columns, rows) with headers normalised and blank rows dropped."""
    reader = csv.reader(io.StringIO(text.lstrip("﻿")))
    try:
        header = next(reader)
    except StopIteration:
        return [], []
    keep = [i for i, h in enumerate(header) if h.strip()]  # drop unnamed columns
    columns = [normalize_header(header[i]) for i in keep]
    rows = []
    for raw in reader:
        cells = [(raw[i].strip() if i < len(raw) else "") for i in keep]
        if any(cells):
            rows.append(dict(zip(columns, cells)))
    return columns, rows


def serialize(columns, rows) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def validate(columns, rows, previous_count=None, allow_shrink=False) -> bool:
    ok = True
    if not rows:
        error("The sheet has no data rows.")
        return False

    for col in REQUIRED_COLUMNS:
        if col not in columns:
            error(f"Required column '{col}' is missing. Columns found: {', '.join(columns)}")
            ok = False
    for col in EXPECTED_COLUMNS:
        if col not in columns:
            warn(f"Column '{col}' is missing; the site will work without it.")
    if len(set(columns)) != len(columns):
        error("Two columns have the same heading.")
        ok = False
    if not ok:
        return False

    seen = {}
    for n, row in enumerate(rows, start=2):  # row 1 is the header
        name = row.get("filename", "")
        if not name:
            error(f"Row {n}: no filename.")
            ok = False
            continue
        if name in seen:
            error(f"Row {n}: filename '{name}' is also used in row {seen[name]}.")
            ok = False
        seen[name] = n
        if not (MEI_DIR / name).is_file():
            error(f"Row {n}: '{name}' not found in assets/mei/. Upload the MEI file first.")
            ok = False
        if not row.get("title"):
            warn(f"Row {n} ({name}): no title.")
        date = row.get("date", "")
        if date and not parse_date(date):
            warn(
                f"Row {n} ({name}): date '{date}' isn't in a recognised form "
                "(e.g. 1725, ca. 1500, 1540-1550, 1590s, 16th century); "
                "it will be shown but not used by the date filter."
            )
        voices = row.get("voices", "")
        if voices and not voices.isdigit():
            warn(f"Row {n} ({name}): voices '{voices}' is not a whole number.")
        for col, value in row.items():
            if ";;" in value.replace(" ", ""):
                warn(f"Row {n} ({name}): '{col}' has an empty name between semicolons.")

    if previous_count and len(rows) < previous_count * SHRINK_LIMIT and not allow_shrink:
        error(
            f"The sheet has {len(rows)} rows but the current CSV has {previous_count}. "
            "If this is intended, run with --allow-shrink."
        )
        ok = False
    return ok


def describe_changes(old_rows, new_rows):
    old = {r.get("filename"): r for r in old_rows}
    new = {r.get("filename"): r for r in new_rows}
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(k for k in set(old) & set(new) if old[k] != new[k])
    for label, items in (("Added", added), ("Removed", removed), ("Changed", changed)):
        if items:
            print(f"{label} ({len(items)}): {', '.join(items)}")


def set_output(changed: bool):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"changed={'true' if changed else 'false'}\n")


def url_from_config() -> str:
    """Read metadata_sheet_csv_url from _config.yml (simple one-line value)."""
    if not CONFIG_PATH.exists():
        return ""
    text = CONFIG_PATH.read_text(encoding="utf-8")
    match = re.search(r"^metadata_sheet_csv_url:\s*[\"']?([^\"'\s#]+)", text, re.MULTILINE)
    return match.group(1) if match else ""


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "metadata-sync"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        content_type = resp.headers.get("Content-Type", "")
        body = resp.read().decode("utf-8")
    if "html" in content_type or body.lstrip().lower().startswith(("<!doctype", "<html")):
        raise ValueError(
            "The URL returned a web page, not CSV. In Google Sheets use "
            "File > Share > Publish to web, choose the sheet and 'Comma-separated values (.csv)', "
            "and copy that link."
        )
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default=os.environ.get("METADATA_SHEET_CSV_URL") or url_from_config())
    parser.add_argument("--check", action="store_true", help="only check the local CSV")
    parser.add_argument("--dry-run", action="store_true", help="check the sheet but do not write")
    parser.add_argument("--allow-shrink", action="store_true", help="accept a large drop in rows")
    args = parser.parse_args()

    current_text = CSV_PATH.read_text(encoding="utf-8") if CSV_PATH.exists() else ""
    old_columns, old_rows = parse(current_text)

    if args.check:
        ok = validate(old_columns, old_rows)
        print(f"{CSV_PATH.name}: {len(old_rows)} rows, {'OK' if ok else 'problems found'}")
        sys.exit(0 if ok else 1)

    if not args.url:
        error("No sheet URL. Set metadata_sheet_csv_url in _config.yml, or pass --url.")
        sys.exit(2)

    try:
        text = fetch(args.url)
    except Exception as exc:  # network errors, HTML instead of CSV, bad encoding
        error(f"Could not download the sheet: {exc}")
        sys.exit(1)

    columns, rows = parse(text)
    if not validate(columns, rows, previous_count=len(old_rows), allow_shrink=args.allow_shrink):
        print("Nothing was written.")
        set_output(False)
        sys.exit(1)

    new_text = serialize(columns, rows)
    changed = new_text != current_text
    if changed:
        describe_changes(old_rows, rows)
        if old_columns != columns:
            print(f"Columns: {', '.join(columns)}")
    print(f"{len(rows)} rows; {'changes found' if changed else 'no changes'}.")

    if changed and not args.dry_run:
        CSV_PATH.write_text(new_text, encoding="utf-8")
        print(f"Wrote {CSV_PATH.relative_to(REPO_ROOT)}")
    set_output(changed and not args.dry_run)


if __name__ == "__main__":
    main()
