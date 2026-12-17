# Oil & Gas Maintenance Control Tower

An enterprise-inspired maintenance planning and reliability portfolio application built with Python, Streamlit, Pandas, Plotly and scikit-learn. **All records, equipment tags and technicians are fictional.** This is a read-only analytics demonstration, not a CMMS, work authorization system or safety decision tool.

![Offline interactive dashboard preview](assets/dashboard-preview.png)

The screenshot is from the browser preview, not a live Streamlit session. Open `assets/preview.html` in a modern browser to explore the overview, filters, sorting and CSV download without installing Python. It bundles Plotly and the sample data; no Internet or API key is needed. The full Streamlit application has seven workspaces and more capabilities than the preview.

## Run locally

Use Python 3.11 or 3.12 (recommended). Extract the project and open a terminal in the folder containing `app.py`.

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Then:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the localhost URL printed in your terminal (usually http://localhost:8501). No credentials, database server, or external AI API are required. To regenerate the same fictional data and preview:

```bash
python -m tower.data
python -m tower.preview
```

## Workspaces

| Workspace | Capabilities |
|---|---|
| Control tower | Nine KPIs, status distribution, backlog, PM compliance, downtime and priority queue |
| Work orders | Search, sorting, filters, dates, technician, estimates, readiness and progress |
| Preventive maintenance | Due, complete, overdue and on-time PM; monthly trends; upcoming PM |
| Backlog | Remaining effort, priority, equipment, ageing, readiness and weekly reconstructed workload |
| Reliability | Availability, MTTR, MTBF, breakdown register, top downtime assets, monthly trends |
| Planning & scheduling | Weekly/monthly Gantt, reported progress overlay, P1 critical-priority markers |
| AI insights | Explainable rules, suggested planning queue and offline Isolation Forest anomaly screening |

Global filters apply across pages. CSV and multi-sheet Excel exports are available on every page. The Excel workbook includes work orders, KPI summary, PM trends, asset reliability, breakdown history and the planning queue.

## Synthetic data and calculation conventions

The fixed demo snapshot is **17 December 2026**. This avoids metrics changing merely because someone opens the application later. The seeded generator creates 720 orders across 64 assets and 542 independent breakdown events, covering pumps, compressors, motors, valves, heat exchangers, furnaces, vessels and fans. The planned-finish window spans 18 December 2025 to 16 January 2027. Breakdown events are separate synthetic history, not necessarily linked to individual corrective orders.

| Metric | Definition |
|---|---|
| Open / completed | All non-completed / completed orders in the filtered planned-finish window |
| Overdue | Open orders with planned finish strictly before the snapshot day |
| PM compliance | PM completed on or before planned finish / PM due through snapshot × 100; future PM excluded |
| Remaining backlog | Sum of estimated man-hours × (1 − progress/100), rounded per order; includes future open work |
| Ageing | Days since creation at snapshot, grouped in ageing bands |
| Availability | (Asset observation hours − overlapping breakdown downtime) / observation hours × 100 |
| MTTR | Mean duration of repairs both started and restored within the observation window |
| MTBF | Pooled asset uptime / failure starts within the observation window |
| Weekly backlog trend | Reconstructed original estimated workload for orders open at each week-end, not historical remaining labor |

Reliability assumes continuous 24-hour exposure and clips downtime to the date window, ending no later than the snapshot day. It excludes planned outage effects and is not production availability. Work-order status, priority, type and search select the associated reliability asset cohort; area/equipment filters select assets directly. Missing denominators display a dash rather than zero. Global dates filter orders by planned finish; the schedule then selects overlapping activities among those orders. P1 criticality is **not** a calculated CPM critical path. The Gantt progress overlay is a fraction of planned duration, not a measured actual start/finish timeline.

AI insights combine transparent rules with unsupervised Isolation Forest screening of asset downtime, failures and remaining backlog; this is not an LLM or a validated failure prediction model. The 90% PM threshold is illustrative. Recommendations need human review and cannot authorize or reprioritize real work. No external service receives data.

## Test the analytics

```bash
python -m unittest discover -s tests -v
```

Tests cover synthetic integrity, reproducibility, known-result PM/backlog calculations, known-result reliability calculations including clipped downtime, empty/future-only windows, filters, queue ordering, CSV/Excel round trips, chart serialization and insights. The offline browser preview was also checked in Chromium for default KPI values, priority filtering, reset, no-match search, CSV download and mobile horizontal overflow.

**Validation boundary:** the build environment did not have Streamlit installed and could not install it from PyPI. Python modules were syntax-checked; analytics and export tests passed; the browser preview was executed. The full Streamlit UI still needs an end-to-end smoke test after dependency installation. See `VALIDATION.md`.

## Deploy a public demo

1. Create a GitHub repository named `Oil-Gas-Maintenance-Control-Tower` (public for a public portfolio demo).
2. Upload the contents of this folder, preserving `tower/`, `data/`, `assets/`, `tests/`, and `.streamlit/`. Do not upload your `.venv` or credentials.
3. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub. Create an app using your repository, branch `main`, entrypoint `app.py` and a supported Python version compatible with the requirements.
4. Deploy and check all seven pages, filters, Gantt and both exports. Share the public app URL only after validating the live deployment. Community Cloud's free hosting is subject to platform limits and availability.

Alternatively, the offline preview can be hosted as a static HTML page; it does not replace the full Streamlit app.

## Project layout

```text
app.py                      Streamlit entrypoint and page composition
requirements.txt             Dependencies
.streamlit/config.toml       Dark theme
 tower/
   data.py                    Seeded synthetic data generator and loader
   analytics.py               Filters, KPIs, time series and Excel export
   charts.py                  Plotly figures and interactive Gantt
   insights.py                Rule-based recommendations and ML screening
   ui.py                      Shared dashboard styling and UI helpers
   preview.py                 Offline browser preview builder
 data/                        Fictional orders, equipment and breakdown CSVs
 assets/                      Preview source, standalone HTML and screenshot
 tests/test_analytics.py      Analytics and export tests
 VALIDATION.md                Test results and outstanding smoke checks
```

Built for portfolio demonstration. No real operational or company information is included.
