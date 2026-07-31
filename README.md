# alt-data-vehicle-quality

NHTSA consumer-complaint velocity as a leading quality signal for listed automakers.

## Headline result (as of 2026-07-31)

Mazda screens as the outlier at **z = +2.0** on Q2-2026 complaint share, driven by MY2024
CX-90 steering complaints: **~3/month (2022–2025) → 20–34/month (Jan–May 2026)** after the
Jan-2024 recall remedy (24V022) failed and NHTSA opened investigation RQ26002.

![Mazda steering complaint spike and cross-make z-score board](output/figure1.png)

**Is it material?** Mazda earned ¥35.1B (≈$235M) in FY-March-2026, down 69%, against a ~$4.2B
market cap. A steering-rack recall across MY2024–26 CX-90/CX-70 (~120–180K US vehicles)
plausibly costs the same order of magnitude as that entire year's net income, and CX-90 US
sales are already down ~40% YTD — an asymmetric negative for 7261.T into a dated catalyst.

**Severity check:** weighting complaints by NHTSA's crash/fire/injury/death fields shows the
2026 spike is high-volume but low-severity (5 crashes, 3 injuries in 147 H1 steering
complaints) — a scope-and-cost story, not an acute-injury one. Mazda holds near the top on
severity-weighted share (z=1.85) but drops to z=0.88 on severe-only complaints.

**Lead time:** across 163,719 recent complaints, the median gap from incident to public file
is **9 days**, and NHTSA publishes same-day — so the signal leads earnings disclosure by
weeks to months.

**Validation, reported honestly:** across 2,384 parent-months, a z≥2 spike is followed by a
≥100k-unit recall within 90 days **62.2% of the time vs a 54.0% base rate** (permutation
p = 0.10) — directionally supportive, not significant at 5%, and stated as such.

**Pre-registered check (end of Q1 2027):** RQ26002 escalates to a hardware recall (signal
validated), or Mazda steering complaints revert below 8/month (signal was publicity).

**Full write-up:** [output/vehicle_quality_signal_note.pdf](output/vehicle_quality_signal_note.pdf)

## Pipeline

1. `scripts/01_aggregate_complaints.py` — streams NHTSA ODI `FLAT_CMPL.txt` (1.5 GB, 2.23M rows) to monthly complaint counts by make/parent. Dedupes component-level rows by ODINO; keeps vehicles only; drops manufacturer EWR filings and recall-investigation complaint types (RC/RP/DP) to avoid reverse causality.
2. `scripts/02_aggregate_recalls.py` — `FLAT_RCL_POST_2010.txt` to one row per (campaign, parent) with max potential-units-affected.
3. `scripts/03_signal.py` — complaint-*share* z-scores vs trailing 24-month baseline per parent; Q2-2026 snapshot; spike→major-recall lead-lag test with within-parent permutation p-value; model-level hot spots.
4. `scripts/04_figure.py` — two-panel figure (Mazda steering time series + z-score board).
5. `scripts/05_note.py` — renders the PDF note (reportlab).
6. `scripts/06_severity_and_lag.py` — weights complaints by crash/fire/injury/death; measures incident→public lead time.
7. `scripts/07_timeseries_figure.py` — complaint-share z-score time series over total volume.

## Data

- Complaints: https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip (updated daily)
- Recalls: https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip
- Raw files are not committed (1.8 GB); `data/` holds the NHTSA data dictionaries.

*Research, not investment advice.*
