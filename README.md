# heat-meter-spf-ranking-resolvability
Code, derived tables and pre-specification documents for the manuscript *How well do heat meters resolve heat pump performance rankings? Error propagation through one year of data from 203 monitored systems*.

## Data
Raw monitoring data are **not** included. They are public on HeatpumpMonitor.org under CC BY 4.0 and can be re-downloaded with `code/b2_fetch.py` / `code/p2_fetch.py` (≥ 1.2 s between requests, honest user agent). `logs/fetch_log.tsv` lists every request made.
We acknowledge the HeatpumpMonitor.org contributors and the OpenEnergyMonitor community.

## Layout
- `code/` — all analysis scripts, in stage order: `b*` (exploration year), `p0_*`–`p4_*`. Scripts `p0_novelty.py`, `p0_refs.py`, `p0_venue_oa.py`, `p3_ate_refs.py`, `p3_abstracts.py` need an OpenAlex helper (`_tools/frontier_common.py`) that is not included; they only support the literature search.
- `data/P2` — derived tables of the analysis year (per-system summaries, Monte Carlo results, rank intervals).
- `data/P3`, `data/P4` — drift sensitivity, further exploratory checks (E1–E14); `data/P5` — E15/E16 sensitivity to q_p and power factor and the numbers used in the paper (`data/P5/numbers_v5b.json`, rendered to `paper/numbers.tex`).
- `paper/` — LaTeX source of the submitted manuscript and supplementary material (same files as the journal submission, without the corresponding-author e-mail line).
- `prespecification/` — the six pre-specification documents with SHA-256 hashes and time stamps.
- `bench/` — digitised bench data with sources.

## Reproduce from derived tables
Python 3.11 with numpy, pandas, scipy, statsmodels, matplotlib, pymupdf. From `code/`: `p2_e1.py`, `p2_mc.py`, `p2_sens.py` need the cached time series; `p3_numbers.py`, `p3_tables.py`, `p4_numbers.py`, `p4_tables.py`, `p4_e12.py` and the `p4b_*` scripts run from the derived tables in `data/` after adjusting the paths at the top of each script.

## Reproduce the paper numbers (from derived tables)
```
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install numpy pandas scipy statsmodels matplotlib pymupdf
cd code
python p4b_e14.py && python p4b_numbers.py && python p4b_tables.py   # E14, macros, tables
python p4b_e13.py && python p4b_diag.py                                # need p2_mc.py inputs (cached series)
cd ../paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```
Paths at the top of each script point to the original layout (`P2/`, `P3/`, `P4/`); map them to `data/P2`, `data/P3`, `data/P4`.

## Attribution
Monitoring data: HeatpumpMonitor.org contributors, CC BY 4.0 (https://heatpumpmonitor.org). Bench data: OpenEnergyMonitor community forum thread t/27306 and BRE (2016) report for DECC; see `bench/SOURCES.md`.

## Licence
Code: MIT. Derived tables and documents: CC BY 4.0 (they derive from CC BY 4.0 data).
