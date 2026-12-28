# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

"Competence Portal" (Yetkinlik Portalı): a bilingual (EN/TR) Flask + Bokeh site for OSTİM Technical University that visualizes TÜBİTAK's field-based university competence analyses for 2021, 2023 and 2026.

## Commands

The virtualenv is `.venv` (Python 3.13, Windows layout).

```powershell
.venv\Scripts\python.exe app.py                              # serves http://127.0.0.1:8100, debug off (restart to see Python changes)
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

There is no test suite or linter. For a quick smoke test, use Flask's test client:

```powershell
.venv\Scripts\python.exe -c "from app import app; c = app.test_client(); print([(p, c.get(p).status_code) for p in ['/methodology', '/coverage', '/explore', '/rankings', '/universities-2026', '/ostim-2026', '/analytics']])"
```

`/` and `/services` are left out because every successful GET to them is recorded as a visit in `analytics.db`.

## Architecture

### Data

**`data/competence-results.sqlite3` is the only data file the app reads at runtime**, always read-only through `results_query()`. The Excel and JSON files in `data/` are not read by any code in the repo, so editing them changes nothing on the site. The script that built the database is not in the repo either.

| Table | Contents |
|---|---|
| `field_results` | One JSON payload per subfield, by `year` and `position`. The shape differs by year (see below). |
| `university_results_2026` | Quality and volume per university per subfield |
| `rankings_2021` | JSON for the 2021 university panel (bands, counts, tuple) |
| `report_2023`, `footnotes_2023` | Report page and verified university list per subfield; fields with subfields that have no published chart |
| `sources` | Report URLs (the app uses constants in `app.py` and `comparison.py` instead) |

2021 and 2023 data, along with the ranking and report lookups, is loaded into module globals (`DF21`, `DF23`, `UNIV_LOOKUP`, `REPORT_*`) at import. 2026 data is queried on each request.

The downloads in `frontend/static/` (`competence-<year>.xlsx`, `reports/tubitak-<year>.pdf`) are separate static copies and do not update when the database changes.

### 2021/2023 versus 2026

The two generations use different row shapes and mean different things:

- **2021/2023** rows have `alan`, `alt_alan`, `kp`, `hp`. A point is a subfield's workbook score. 
- **2026** rows have `field`, `label`, `quality`, `volume`, `n`, `ostim`. `quality` and `volume` are the **medians** across `n` universities. `ostim` is OSTİM's own `[quality, volume]`, or null when it has no score. `total`, `total_rank` and `quality_rank` accompany a non-null `ostim`.

Subfield names vary between years and sources, so joins go through alias maps: `RANKING_ALIASES` in `app.py` (2021/2023 and the ranking panel), and `FIELDS_2026` / `LABELS_2026` in `comparison.py` (2026 to earlier names). Keys are compared with `casefold()`. A missing alias shows up as an unmatched subfield, not an error.

`comparison.py` holds the year-matching logic (`build_rows`, `compare_2026`) and the change chart for `/coverage`. `ostim_quadrants()` in `app.py` groups OSTİM's 2026 subfields by position relative to the medians, and feeds both `/coverage` and `/ostim-2026`.

### Explore and Rankings pages

`/explore` puts all subfields on one graph, with year, field, subfield and university selection. `explore.py` joins the three years (`build_data()`, cached until restart) and builds two Bokeh figures with empty, named sources. `frontend/static/js/explore.js` holds all selection state, fills those sources by model name and keeps the state in the URL.

`/rankings` has three tabs (leaderboard, two-university comparison, 2021 workbook table) built by `rankings.js` as plain HTML, without Bokeh. Both pages embed the same `explore_data()` JSON; `common.js` turns its compact arrays into lookups and must be changed together with `build_data()`. "Listed" means in the 50–100 bands for 2021 and above both medians for 2023 and 2026. The 2021 table calculates its percentages from the counts instead of using the stored ones.

University names differ by year, so they are joined through `university_key()` and `UNIVERSITY_ALIASES`. Places differ in meaning: 2021 is the first number in the workbook code (`X-2-1-1-1` is 2nd overall), 2023 has none, and 2026 is calculated from quality + volume.

### Services page

`/services` shows the same main field and subfield in one section per year. `services.py` holds its texts and three charts with empty, named sources; `services.js` holds the state (kept in the URL), and fills charts, tables and university lists from the same `explore_data()` JSON. A tap picks the nearest point in JavaScript, because points overlap. 2026 is a median and is not like-for-like with 2021/2023, so no change to 2026 is calculated. Old links with `ana1`/`ana2`/`ana26` still select the field.

### Bokeh and templates

- Views pass `components()` output into templates as script/div strings, along with `CDN.render()`.
- Site colours, radius and the self-hosted Figtree font are defined at the top of `style.css`; `theme.py` gives Bokeh charts the same look and must be passed to every `components()` call.
- `charts.js` lets touch swipes that start on a chart scroll the page; include it on every page with a chart.
- `year_charts.html` is the chart section of both `/services` (all years) and `/` (2026 only). `year_charts_context(years)` in `app.py` fills it, and `page.years` tells `services.js` which years are on the page.
- `ostim_2026.html` is a partial, used by `/coverage` and `/ostim-2026`. The `/ostim-2026` page itself is `ostim_dashboard.html`, and `/services` renders `index.html`. There is no base template.

### Translations

The language is stored in `session['lang']` (default `en`) and switched by `/set-language/<lang>`. Text lives in `translations.py` (`t` in templates), `TEXT` in `comparison.py`, `TEXT` and `RANKINGS_TEXT` in `explore.py` (their pages and nav labels), `SERVICES_TEXT` in `services.py`, and inline `'…' if lang == 'tr' else '…'` expressions in the 2026 templates and views. The `score` template filter formats numbers with a decimal comma in Turkish. Any new text needs both languages.

A new page must also be added to the allowlist in `set_language()`, or switching language there redirects to home.

### Analytics and sessions

`analytics.py` creates and writes `analytics.db` (git-ignored) in the repo root. Only paths in `PAGE_PATHS` (`/`, `/services`) are logged and counted.

The session key is read from `$CREDENTIALS_DIRECTORY/session-key` if that variable is set. Otherwise it is random, so sessions reset on each restart. Session cookies are `Secure`.

### Not part of the web app

`code/grafikleri.py` is a standalone matplotlib script with hardcoded paths; matplotlib is not in `requirements.txt`. The `*.before-fixes-*` files are old backups.

## Terminology

- **Kalite P (`kp`)**: quality score, 0–60 (x-axis)
- **Hacim P (`hp`)**: volume score, 0–40 (y-axis)
- **MP**: the portal's own metric, sqrt(KP² + HP²). It is not TÜBİTAK's total score, which is quality + volume (`total` in 2026 data).
- **32% reference**: the point (19.2, 12.8), i.e. 32% of each axis maximum. It is a visual guide, not an official target or a median.
- **Ana Alan / Alt Alan**: main field / subfield
