"""Severity weighting + signal lead-time, in one streaming pass of FLAT_CMPL.

Addresses two questions raised in review:
 (2) Not all complaints cost the same. A steering complaint that caused a
     crash is a different exposure than one reporting a light drift. NHTSA
     carries structured severity fields (CRASH, FIRE, INJURED, DEATHS), so we
     weight complaints by them rather than guessing from free text.
 (4) How leading is the signal? Each record carries the incident date
     (FAILDATE), the date NHTSA received it (LDATE), and the date it went
     public in the file (DATEA). The gaps tell us how early the signal is
     readable versus when the issue is already public.

Severity flag: a complaint is "severe" if CRASH=Y or FIRE=Y or INJURED>0 or
DEATHS>0. Severity weight (stated so a reader can audit the assumption):
    1 (base) + 2*crash + 4*(injured>0) + 4*fire + 9*(deaths>0).

Outputs:
    output/severity_by_parent_month.csv  parent, ticker, month, complaints,
                                          severe, weighted
    output/mazda_steering_severity.csv    month, complaints, crashes, injuries,
                                          deaths
    output/lead_time.json                 filing / publishing / total lag stats
"""
import csv, collections, json, os, statistics

DATA = os.path.expanduser("~/alt-data-vehicle-quality/data")
OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")

EXCLUDE_SOURCES = {"EWR", "RC", "RP", "DP"}
PARENTS = {
    "TESLA": ("Tesla", "TSLA"), "FORD": ("Ford", "F"), "LINCOLN": ("Ford", "F"),
    "CHEVROLET": ("GM", "GM"), "GMC": ("GM", "GM"), "BUICK": ("GM", "GM"),
    "CADILLAC": ("GM", "GM"), "RIVIAN": ("Rivian", "RIVN"), "LUCID": ("Lucid", "LCID"),
    "TOYOTA": ("Toyota", "TM"), "LEXUS": ("Toyota", "TM"), "HONDA": ("Honda", "HMC"),
    "ACURA": ("Honda", "HMC"), "NISSAN": ("Nissan", "NSANY"), "INFINITI": ("Nissan", "NSANY"),
    "HYUNDAI": ("Hyundai", "HYMTF"), "GENESIS": ("Hyundai", "HYMTF"), "KIA": ("Kia", "KIMTF"),
    "JEEP": ("Stellantis", "STLA"), "RAM": ("Stellantis", "STLA"), "DODGE": ("Stellantis", "STLA"),
    "CHRYSLER": ("Stellantis", "STLA"), "VOLKSWAGEN": ("VW Group", "VWAGY"),
    "AUDI": ("VW Group", "VWAGY"), "PORSCHE": ("VW Group", "VWAGY"), "BMW": ("BMW", "BMWYY"),
    "MINI": ("BMW", "BMWYY"), "MERCEDES-BENZ": ("Mercedes", "MBGYY"),
    "MERCEDES BENZ": ("Mercedes", "MBGYY"), "SUBARU": ("Subaru", "FUJHY"),
    "MAZDA": ("Mazda", "MZDAY"), "VOLVO": ("Volvo Cars", "VLVCY"),
    "VINFAST": ("VinFast", "VFS"), "POLESTAR": ("Polestar", "PSNY"),
}

def days_between(a, b):
    """Whole days from YYYYMMDD a to b, or None if either is unusable."""
    from datetime import date
    try:
        da = date(int(a[:4]), int(a[4:6]), int(a[6:8]))
        db = date(int(b[:4]), int(b[4:6]), int(b[6:8]))
    except (ValueError, IndexError):
        return None
    return (db - da).days

sev_by_parent = collections.defaultdict(lambda: [0, 0, 0])  # counts, severe, weighted
mazda_steer = collections.defaultdict(lambda: [0, 0, 0, 0])  # complaints, crash, inj, death
file_lag, pub_lag, total_lag = [], [], []           # incident->received, received->public, incident->public
seen = set()

with open(f"{DATA}/FLAT_CMPL.txt", encoding="latin-1", newline="") as f:
    for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
        if len(row) < 21:
            continue
        odino, make, model, myear = row[1], row[3].strip().upper(), row[4].strip().upper(), row[5]
        crash, faildate, fire = row[6].strip(), row[7].strip(), row[8].strip()
        injured, deaths, comp = row[9].strip(), row[10].strip(), row[11].strip().upper()
        datea, ldate, cmpl_type = row[15].strip(), row[16].strip(), row[20].strip()
        prod_type = row[45].strip() if len(row) > 45 else ""
        if prod_type != "V" or cmpl_type in EXCLUDE_SOURCES:
            continue
        if len(ldate) != 8 or not ldate.isdigit() or ldate < "20000101":
            continue
        key = (odino, make, model, myear)
        if key in seen:
            continue
        seen.add(key)
        month = f"{ldate[:4]}-{ldate[4:6]}"

        inj_n = int(injured) if injured.isdigit() else 0
        dth_n = int(deaths) if deaths.isdigit() else 0
        is_severe = crash == "Y" or fire == "Y" or inj_n > 0 or dth_n > 0
        weight = 1 + 2 * (crash == "Y") + 4 * (inj_n > 0) + 4 * (fire == "Y") + 9 * (dth_n > 0)

        if make in PARENTS:
            parent, ticker = PARENTS[make]
            rec = sev_by_parent[(parent, ticker, month)]
            rec[0] += 1
            rec[1] += int(is_severe)
            rec[2] += weight
            if make == "MAZDA" and "STEERING" in comp:
                m = mazda_steer[month]
                m[0] += 1; m[1] += crash == "Y"; m[2] += inj_n; m[3] += dth_n

        # lead-time sample: recent complaints only (2024+ incidents), all makes
        if faildate >= "20240101" and faildate <= "20260731":
            d1 = days_between(faildate, ldate)
            d2 = days_between(ldate, datea)
            d3 = days_between(faildate, datea)
            if d1 is not None and 0 <= d1 <= 2000:
                file_lag.append(d1)
            if d2 is not None and 0 <= d2 <= 2000:
                pub_lag.append(d2)
            if d3 is not None and 0 <= d3 <= 2000:
                total_lag.append(d3)

with open(f"{OUT}/severity_by_parent_month.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["parent", "ticker", "month", "complaints", "severe", "weighted"])
    for (p, t, m), (c, s, wt) in sorted(sev_by_parent.items()):
        w.writerow([p, t, m, c, s, wt])

with open(f"{OUT}/mazda_steering_severity.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month", "complaints", "crashes", "injuries", "deaths"])
    for m, (c, cr, inj, dth) in sorted(mazda_steer.items()):
        w.writerow([m, c, cr, inj, dth])

def pct(v, q):
    return round(statistics.quantiles(v, n=100)[q - 1], 1)

lead = {
    "n_incidents_2024plus": len(total_lag),
    "incident_to_filing_days": {"median": round(statistics.median(file_lag), 1),
                                 "p25": pct(file_lag, 25), "p75": pct(file_lag, 75)},
    "filing_to_public_days": {"median": round(statistics.median(pub_lag), 1),
                               "p25": pct(pub_lag, 25), "p75": pct(pub_lag, 75)},
    "incident_to_public_days": {"median": round(statistics.median(total_lag), 1),
                                 "p25": pct(total_lag, 25), "p75": pct(total_lag, 75)},
}
json.dump(lead, open(f"{OUT}/lead_time.json", "w"), indent=1)

ms = [(m, *v) for m, v in sorted(mazda_steer.items()) if m >= "2026-01"]
tot = [sum(x) for x in zip(*[(c, cr, inj, dth) for _, c, cr, inj, dth in ms])] if ms else [0, 0, 0, 0]
print("Mazda steering, 2026 H1: complaints=%d crashes=%d injuries=%d deaths=%d"
      % (tot[0], tot[1], tot[2], tot[3]))
print("lead-time (2024+ incidents, n=%d):" % len(total_lag))
print("  incident -> public file, median %.0f days (p25 %.0f, p75 %.0f)"
      % (lead["incident_to_public_days"]["median"], lead["incident_to_public_days"]["p25"],
         lead["incident_to_public_days"]["p75"]))
