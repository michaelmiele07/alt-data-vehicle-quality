# alt-data-vehicle-quality

NHTSA consumer-complaint velocity as a leading quality signal for listed automakers.

**Deliverable:** [output/vehicle_quality_signal_note.pdf](output/vehicle_quality_signal_note.pdf)

## Pipeline

1. `scripts/01_aggregate_complaints.py` — streams NHTSA ODI `FLAT_CMPL.txt` (1.5 GB, 2.23M rows) to monthly complaint counts by make/parent. Dedupes component-level rows by ODINO; keeps vehicles only; drops manufacturer EWR filings and recall-investigation complaint types (RC/RP/DP) to avoid reverse causality.
2. `scripts/02_aggregate_recalls.py` — `FLAT_RCL_POST_2010.txt` to one row per (campaign, parent) with max potential-units-affected.
3. `scripts/03_signal.py` — complaint-*share* z-scores vs trailing 24-month baseline per parent; Q2-2026 snapshot; spike→major-recall lead-lag test with within-parent permutation p-value; model-level hot spots.
4. `scripts/04_figure.py` — two-panel figure (Mazda steering time series + z-score board).
5. `scripts/05_note.py` — renders the 1.3-page PDF note (reportlab).

## Data

- Complaints: https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip (updated daily)
- Recalls: https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip
- Raw files are not committed (1.8 GB); `data/` holds the NHTSA data dictionaries.

## Headline result (as of 2026-07-17)

Mazda screens at z = +2.0 on Q2-2026 complaint share, driven by MY2024 CX-90 steering
complaints (~3/month 2022–2025 → 20–34/month Jan–May 2026) after the Jan-2024 recall
remedy (24V022) failed and NHTSA opened RQ26002. Lead-lag validation is directionally
positive but not significant (62.2% vs 54.0% base rate of a ≥100k-unit recall within
90 days of a z≥2 spike month; permutation p = 0.10) — reported as such. Pre-registered
check due end of Q1 2027: RQ26002 escalates to a hardware recall, or Mazda steering
complaints revert below 8/month.
