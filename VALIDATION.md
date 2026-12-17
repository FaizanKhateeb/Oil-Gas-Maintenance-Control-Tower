# Validation report

## Automated Python checks

8 test methods passed (`python -m unittest discover -s tests -v`).

- Data integrity: 720 unique orders, 64 assets, 542 breakdown events; valid references, ordered dates and non-overlapping failures.
- Deterministic generation with fixed seed.
- PM test: 1 on-time completion / 3 due = 33.333%; 60 remaining man-hours; 2 overdue orders.
- Reliability test: 96 exposure hours, 6 clipped downtime hours, 93.75% availability, 4-hour MTTR, 90-hour MTBF.
- Empty/future-only scopes, priority/status filters and queue ordering.
- CSV and multi-sheet XLSX round-trip validation.
- Plotly chart serialization (including empty data and Gantt), recommendation/ML execution.

## Default snapshot values

| KPI | Value |
|---|---:|
| Total work orders | 720 |
| Open | 122 |
| Completed | 598 |
| Overdue | 68 |
| PM compliance | 47.66% |
| Backlog | 2,551.0 mh |
| Availability | 97.86% |
| MTTR | 22.11 h |
| MTBF | 1,012.28 h |

## Offline browser preview

Chromium executed the standalone HTML via browser content injection (local file navigation is restricted in this environment). Default KPIs matched Python, P1 filtering returned 52 records, reset restored 720, a no-match search returned zero, CSV download emitted a file, no page errors were reported, and the mobile viewport had no horizontal page overflow. Screenshot captured from browser preview.

## Remaining validation

Streamlit is not installed in the build environment and installation was unavailable. Full application syntax compiled successfully but no live Streamlit server was exercised. Before sharing the deployed app, smoke-test every page, reset and global filters, empty scopes, the Gantt date views, and CSV/Excel downloads using the actual Streamlit runtime. No public deployment or GitHub upload was performed.
