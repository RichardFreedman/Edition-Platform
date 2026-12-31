# MEI Music Archive

Static, interactive catalog of MEI-encoded works, built with Jekyll and
published on GitHub Pages. No user accounts, no backend.

## How it works

- `_data/metadata.csv`: one row per piece. This file drives the whole site.
- `assets/mei/`: the MEI files, named as in the CSV's `filename` column.
- `scripts/generate_works.py`: turns each CSV row into a page in `_works/` and
  writes the catalog's counts and labels to `_data/facets.json`.
- `scripts/sync_metadata.py`: downloads the published Google Sheet, checks it,
  and writes the CSV (or, with `--check`, only checks the CSV in the repository).
- `index.html` + `assets/js/catalog-filter.js`: the catalog, with corpus stats,
  search menus and sortable table.
- `_layouts/work.html`: a piece page, with metadata, citation, Verovio notation,
  MIDI playback and PDF export.
- `about.md`, `help.md`: the About and How to use pages.
- `.github/workflows/build.yml`: syncs the CSV from the Google Sheet, generates
  pages, builds and deploys on every push to `dev` (see below).

## The metadata columns

| Column         | Notes |
|----------------|-------|
| `composer`     | "Last, First". Required. |
| `title`        | Required (a warning is shown if empty). |
| `score_editor` | Who edited the score. Several names: separate with `;` |
| `mei_editor`   | Who encoded the MEI. Several names: separate with `;` |
| `filename`     | MEI file in `assets/mei/`. Required and unique; also the page URL. |
| `voices`       | Number of voices (a whole number). |
| `corpus`       | Grouping such as "Contrapuntal Duos". |
| `date`         | Free text, shown as written. For the date slider it is read as a range of years: `1725`, `ca. 1500` (±10 years), `1540-1550`, `1540-50`, `1590s`, `16th century`. Other text is shown but not filterable (the build warns). |

Example with two MEI editors: `Richard Freedman; Jane Doe`.

Any extra column you add (e.g. `date`, `source`) is shown automatically on each
piece page. To make a column searchable, counted, or multi-valued, or to add a
new editorial role, edit the settings at the top of
`scripts/generate_works.py` (`EDITOR_ROLES`, `FACET_FIELDS`, `FIELD_LABELS`,
`CITATION_PHRASES`).

## Editing the metadata in Google Sheets

The metadata is edited in a Google Sheet:
<https://docs.google.com/spreadsheets/d/1MPYFy7T0IFvBrfE70wNAFg0QSBwkGGjozimWJHGdZIc/edit?usp=sharing>

Both its view link and its "Publish to web" CSV link are set in `_config.yml`
(`metadata_sheet_url`, `metadata_sheet_csv_url`). The CSV in this repository is
what the site is built from, so every published version is recorded in git.

**How updates flow.** On every push to `dev`, and whenever you click
Actions > "Build and deploy Jekyll site" > Run workflow, the build:

1. downloads the published sheet and checks it (`scripts/sync_metadata.py`);
2. if it changed, commits it as `_data/metadata.csv` ("Sync metadata from
   Google Sheet");
3. builds and deploys the site from it.

So after editing the sheet, either push anything to `dev` or use Run workflow.
(Google can take a few minutes to refresh a published CSV after an edit.)

**If the sheet has a problem** (a missing MEI file, a duplicate filename, a
missing column, or far fewer rows than before), the build keeps the last good
CSV, still deploys, and shows a warning on the run saying which row is wrong.

Notes:

- Column headings: capitalisation and spaces don't matter ("Score Editor"
  becomes `score_editor`).
- Upload a piece's MEI file to `assets/mei/` before adding its row to the sheet.
- After a sync commit, run `git pull` before working locally.
- Check the sheet locally without changing anything:
  `python scripts/sync_metadata.py --dry-run`

## Running locally

```bash
conda activate jekyll        # or any env with Ruby + Bundler
pip install pandas
python scripts/generate_works.py
bundle install
bundle exec jekyll serve
```

Then visit http://localhost:4000/Edition-Platform/. Re-run
`generate_works.py` after editing the CSV; restart `jekyll serve` after editing
`_config.yml`.

## Site settings

`_config.yml` holds the title, the public URL, the repository link, the project
editor and start year (used in citations), and the top navigation links.
