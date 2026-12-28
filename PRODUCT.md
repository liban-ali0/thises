# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Two primary audiences (confirmed):

- **University leadership** at OSTİM Technical University: managers and planners who look at the university's research areas.
- **Researchers and academics** who check how their field or university places compared with others.

## Product Purpose

Competence Portal (Yetkinlik Portalı) presents TÜBİTAK's field-based university competence analyses for 2021, 2023 and 2026. Its main goal (confirmed): a visitor can follow change over time and understand how research fields moved between those years.

## Operating Context

- Data comes from TÜBİTAK's published reports and the project's Excel workbooks, stored in one read-only database.
- Visitors move between graphs, university lists and tables, and open the original TÜBİTAK reports to check figures.

## Capabilities and Constraints

- Pages: home, Services (a graph per year), Explore (all subfields on one graph), Rankings (leaderboard, university comparison, 2021 table), data coverage and change, OSTİM 2026, university lists 2026, methodology, visitor analytics.
- The years do not measure the same thing. 2021 and 2023 points are workbook scores per subfield; 2026 points are medians across universities. Only 2026 has quality and volume scores for each university.
- Places: 2021 comes from a ranking workbook that lists only the 50–100 bands, 2023 has no numbered places, and 2026 is calculated from quality + volume. Changes in place are not like-for-like.
- Terms: Quality (Kalite P, 0–60), Volume (Hacim P, 0–40), MP (the portal's own combined score), main field (Ana Alan), subfield (Alt Alan). The 32% reference is a visual guide, not an official target.
- Built with Flask, Bokeh and plain JavaScript.

## Brand Commitments

- Keep the OSTİM logo and the university's official name (confirmed).
- Undecided: whether the current blue and orange are fixed. They were not chosen as something that must stay.

## Evidence on Hand

- TÜBİTAK reports for 2021, 2023 and 2026: `frontend/static/reports/`
- Downloadable data: `frontend/static/competence-2021.xlsx`, `competence-2023.xlsx`, `competence-2026.xlsx`
- Logo: `frontend/static/img/ostim_logo.png`
- There are no testimonials, user studies or usage claims. Do not invent any.

## Product Principles

1. Make change between years easy to follow.
2. Never imply a comparison the data does not support; say where years or places differ in meaning.
3. Keep sources and method notes visible next to the numbers they explain (confirmed).
4. Serve both a quick overview for leadership and a detailed lookup for researchers.

## Accessibility & Inclusion

- Every page is available in Turkish and English (confirmed).
- No formal accessibility standard has been set.
