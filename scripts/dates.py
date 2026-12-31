"""
Turn the free-text `date` column into a numeric range of years.

The text is shown on the site exactly as entered; the range is used for the
catalog's date slider, sorting and the "by century" counts.

    parse_date("1725")            -> (1725, 1725)
    parse_date("ca. 1500")        -> (1490, 1510)   # +/- CIRCA_MARGIN
    parse_date("c1500"), parse_date("circa 1500"), parse_date("1500?")  -> same
    parse_date("1540-1550")       -> (1540, 1550)   # also en dash, "to"
    parse_date("1540-50")         -> (1540, 1550)   # abbreviated end year
    parse_date("ca. 1540-1550")   -> (1530, 1560)
    parse_date("1590s")           -> (1590, 1599)
    parse_date("16th century")    -> (1500, 1599)
    parse_date("")                -> None           # undated
    parse_date("unknown")         -> None           # unreadable (warned about)

Standard library only, so both scripts/generate_works.py and
scripts/sync_metadata.py can use it.
"""

import re

CIRCA_MARGIN = 10  # years either side of a "ca." date

_CIRCA = re.compile(r"^\s*(?:circa|approx\.?|about|ca\.?|c\.?)\s*", re.IGNORECASE)
_YEAR = r"(\d{3,4})"
_RANGE = re.compile(rf"^{_YEAR}\s*(?:-|–|—|to)\s*(\d{{1,4}})$", re.IGNORECASE)
_SINGLE = re.compile(rf"^{_YEAR}(\?)?$")
_DECADE = re.compile(r"^(\d{3})0s$")
_CENTURY = re.compile(r"^(\d{1,2})(?:st|nd|rd|th)\s+c(?:entury|ent\.?|\.)?$", re.IGNORECASE)


def parse_date(text):
    """Return (start_year, end_year), or None if empty or unreadable."""
    if text is None:
        return None
    s = str(text).strip()
    if not s:
        return None

    circa = False
    m = _CIRCA.match(s)
    if m:
        circa = True
        s = s[m.end():].strip()

    result = None
    if m := _SINGLE.match(s):
        year = int(m.group(1))
        circa = circa or bool(m.group(2))
        result = (year, year)
    elif m := _RANGE.match(s):
        start, end_text = int(m.group(1)), m.group(2)
        if len(end_text) < len(m.group(1)):  # "1540-50" -> 1550
            prefix = m.group(1)[: len(m.group(1)) - len(end_text)]
            end = int(prefix + end_text)
        else:
            end = int(end_text)
        if end >= start:
            result = (start, end)
    elif m := _DECADE.match(s):
        start = int(m.group(1)) * 10
        result = (start, start + 9)
    elif m := _CENTURY.match(s):
        c = int(m.group(1))
        result = ((c - 1) * 100, (c - 1) * 100 + 99)

    if result and circa:
        result = (result[0] - CIRCA_MARGIN, result[1] + CIRCA_MARGIN)
    return result


if __name__ == "__main__":
    for sample in ["1725", "ca. 1500", "c1500", "circa 1500", "1500?", "1540-1550",
                   "1540–50", "ca. 1540-1550", "1590s", "16th century", "16th c.",
                   "1926 to 1939", "", "unknown", "1550-1540"]:
        print(f"{sample!r:20} -> {parse_date(sample)}")
