"""
Generates the site's data from the metadata CSV. Run this before
`jekyll build` / `jekyll serve`.

It writes:
  * one Jekyll collection page per CSV row:  _works/<id>.md
  * facet counts for the catalog's stats and search menus:  _data/facets.json
  * each piece's date as a range of years:  _data/date_ranges.json

Dates: the free-text `date` column ("1725", "ca. 1500", "1540-1550",
"16th century", ...) is shown as written and converted to a range of years
for the date slider; see scripts/dates.py for the accepted forms.

Multi-value fields: columns listed in MULTI_VALUE_FIELDS may hold several
names separated by semicolons, e.g. "Richard Freedman; Jane Doe". Each name
is then counted, searched and linked separately.

Editorial roles: each role (score editor, MEI editor, ...) is its own column,
listed in EDITOR_ROLES. To credit a new role, add a column to the CSV and add
it to EDITOR_ROLES and FIELD_LABELS below.

Usage:
    python scripts/generate_works.py
"""

import json
from pathlib import Path

import pandas as pd

from dates import parse_date

REPO_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = REPO_ROOT / "_data" / "metadata.csv"
FACETS_PATH = REPO_ROOT / "_data" / "facets.json"
DATE_RANGES_PATH = REPO_ROOT / "_data" / "date_ranges.json"
DATE_FIELD = "date"
WORKS_DIR = REPO_ROOT / "_works"

# Editorial-role columns, in display order. Each may name several people.
EDITOR_ROLES = ["score_editor", "mei_editor"]

# Columns that may contain several values separated by SEPARATOR.
MULTI_VALUE_FIELDS = EDITOR_ROLES
SEPARATOR = ";"

# Columns summarised on the home page and offered as search menus, in order.
FACET_FIELDS = ["composer", "corpus", "voices"] + EDITOR_ROLES
NUMERIC_FIELDS = {"voices"}

# Human-readable labels: [singular, plural]. Columns not listed here are
# labelled automatically ("date_composed" -> "Date composed").
FIELD_LABELS = {
    "composer": ["Composer", "Composers"],
    "title": ["Title", "Titles"],
    "score_editor": ["Score editor", "Score editors"],
    "mei_editor": ["MEI editor", "MEI editors"],
    "filename": ["MEI file", "MEI files"],
    "voices": ["Number of voices", "Number of voices"],
    "corpus": ["Corpus", "Corpora"],
    "date": ["Date", "Dates"],
}

# How each editorial role is credited in a piece's citation.
CITATION_PHRASES = {
    "score_editor": "Edited by",
    "mei_editor": "MEI encoding by",
}


def escape_yaml(value: str) -> str:
    """Wrap a value in double quotes, escaping backslashes and quotes."""
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def split_values(text: str) -> list[str]:
    return [part.strip() for part in str(text).split(SEPARATOR) if part.strip()]


def values_for(field: str, text: str) -> list[str]:
    """All values a cell contributes to a facet (one, several, or none)."""
    if field in MULTI_VALUE_FIELDS:
        return split_values(text)
    text = str(text).strip()
    return [text] if text else []


def get_value(row, *names):
    for name in names:
        if name in row.index:
            value = row[name]
            if pd.notna(value):
                text = str(value).strip()
                if text:
                    return text
    return ""


def sort_key(field):
    def key(item):
        name = item[0]
        if field in NUMERIC_FIELDS:
            try:
                return (0, float(name), "")
            except ValueError:
                return (1, 0.0, name.lower())
        return (0, 0.0, name.casefold())
    return key


def build_facets(df: pd.DataFrame) -> dict:
    facets = {}
    for field in FACET_FIELDS:
        if field not in df.columns:
            continue
        counts: dict[str, int] = {}
        unspecified = 0
        for text in df[field]:
            values = set(values_for(field, text))
            if not values:
                unspecified += 1
            for value in values:
                counts[value] = counts.get(value, 0) + 1
        items = sorted(counts.items(), key=sort_key(field))
        facets[field] = {
            "values": [{"name": name, "count": count} for name, count in items],
            "distinct": len(items),
            "unspecified": unspecified,
        }
    # Everyone credited in any editorial role, counted once each.
    people = set()
    for role in EDITOR_ROLES:
        if role in df.columns:
            for text in df[role]:
                people.update(split_values(text))

    labels = {k: {"one": v[0], "many": v[1]} for k, v in FIELD_LABELS.items()}
    date_summary = summarize_dates(df)
    return {
        "total": len(df),
        "separator": SEPARATOR,
        "multi_value_fields": MULTI_VALUE_FIELDS,
        "editor_roles": [r for r in EDITOR_ROLES if r in df.columns],
        "editors_distinct": len(people),
        "citation_phrases": CITATION_PHRASES,
        "labels": labels,
        "fields": facets,
        "dates": date_summary,
    }


def date_ranges(df: pd.DataFrame) -> dict:
    """filename -> {"start": year, "end": year} for every dated piece."""
    ranges = {}
    if DATE_FIELD not in df.columns:
        return ranges
    for _, row in df.iterrows():
        parsed = parse_date(row[DATE_FIELD])
        if parsed:
            ranges[row["filename"]] = {"start": parsed[0], "end": parsed[1]}
    return ranges


def century_label(c: int) -> str:
    suffix = "th" if 10 <= c % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(c % 10, "th")
    return f"{c}{suffix} century"


def summarize_dates(df: pd.DataFrame):
    """Overall range, undated count and counts per century (by midpoint)."""
    if DATE_FIELD not in df.columns:
        return None
    ranges = list(date_ranges(df).values())
    if not ranges:
        return {"min": None, "max": None, "dated": 0, "undated": len(df), "centuries": []}
    per_century = {}
    for r in ranges:
        c = (r["start"] + r["end"]) // 2 // 100 + 1
        per_century[c] = per_century.get(c, 0) + 1
    return {
        "min": min(r["start"] for r in ranges),
        "max": max(r["end"] for r in ranges),
        "dated": len(ranges),
        "undated": len(df) - len(ranges),
        "centuries": [
            {"name": century_label(c), "start": (c - 1) * 100, "end": (c - 1) * 100 + 99, "count": n}
            for c, n in sorted(per_century.items())
        ],
    }


def main():
    df = pd.read_csv(CSV_PATH, dtype=str).fillna("")
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    WORKS_DIR.mkdir(exist_ok=True)

    # Remove stale generated pages so pieces dropped from the CSV disappear.
    for existing in WORKS_DIR.glob("*.md"):
        existing.unlink()

    for index, row in df.iterrows():
        composer = get_value(row, "composer", "composer_name")
        title = get_value(row, "title", "work_title")
        mei_file = get_value(row, "mei_file", "filename")
        page_id = get_value(row, "id")

        if not page_id and mei_file:
            page_id = Path(mei_file).stem
        if not page_id:
            page_id = f"work-{index + 1}"

        fields = {
            "composer": composer,
            "title": title or f"Untitled ({page_id})",
            "mei_file": mei_file,
        }
        # Pass every other CSV column (editor roles, voices, corpus, and
        # anything added later) straight through, as page.<column>.
        for column in df.columns:
            if column not in fields and column not in ("filename", "id"):
                value = get_value(row, column)
                if column in MULTI_VALUE_FIELDS:
                    value = "; ".join(split_values(value))
                fields[column] = value

        # Jekyll reserves `date` in front matter for publication dates (and
        # rejects values like "ca. 1500"), so store the text as date_text.
        date_text = fields.pop(DATE_FIELD, "")
        if date_text:
            fields["date_text"] = date_text
        lines = [f"{key}: {escape_yaml(value)}" for key, value in fields.items()]
        parsed = parse_date(date_text)
        if parsed:
            lines += [f"date_start: {parsed[0]}", f"date_end: {parsed[1]}"]
        # Multi-value fields also get a list, e.g. page.score_editor_list.
        for field in MULTI_VALUE_FIELDS:
            items = split_values(fields.get(field, ""))
            lines.append(f"{field}_list: [{', '.join(escape_yaml(v) for v in items)}]")

        page_content = "---\n" + "\n".join(lines) + "\n---\n"
        (WORKS_DIR / f"{page_id}.md").write_text(page_content, encoding="utf-8")

    DATE_RANGES_PATH.write_text(
        json.dumps(date_ranges(df), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    FACETS_PATH.write_text(
        json.dumps(build_facets(df), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Generated {len(df)} work pages in {WORKS_DIR} and {FACETS_PATH.name}")


if __name__ == "__main__":
    main()
