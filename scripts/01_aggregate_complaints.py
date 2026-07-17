"""Stream FLAT_CMPL.txt -> monthly consumer-complaint counts by make/parent.

Dedup rule: ODINO repeats once per component within a complaint; we count
unique ODINOs per (make, month). Filters: vehicles only (PROD_TYPE=V),
consumer-origin sources only (exclude EWR manufacturer filings and RC/RP
recall-investigation complaints, which spike mechanically *after* a recall
and would contaminate a leading-indicator claim).
"""
import csv, sys, collections, json, os

DATA = os.path.expanduser("~/alt-data-vehicle-quality/data")
OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")
os.makedirs(OUT, exist_ok=True)

EXCLUDE_SOURCES = {"EWR", "RC", "RP", "DP"}

# make -> (parent, ticker); built after surveying MAKETXT values
PARENTS = {
    "TESLA": ("Tesla", "TSLA"),
    "FORD": ("Ford", "F"), "LINCOLN": ("Ford", "F"),
    "CHEVROLET": ("GM", "GM"), "GMC": ("GM", "GM"), "BUICK": ("GM", "GM"), "CADILLAC": ("GM", "GM"),
    "RIVIAN": ("Rivian", "RIVN"),
    "LUCID": ("Lucid", "LCID"),
    "TOYOTA": ("Toyota", "TM"), "LEXUS": ("Toyota", "TM"),
    "HONDA": ("Honda", "HMC"), "ACURA": ("Honda", "HMC"),
    "NISSAN": ("Nissan", "NSANY"), "INFINITI": ("Nissan", "NSANY"),
    "HYUNDAI": ("Hyundai", "HYMTF"), "GENESIS": ("Hyundai", "HYMTF"),
    "KIA": ("Kia", "KIMTF"),
    "JEEP": ("Stellantis", "STLA"), "RAM": ("Stellantis", "STLA"),
    "DODGE": ("Stellantis", "STLA"), "CHRYSLER": ("Stellantis", "STLA"),
    "VOLKSWAGEN": ("VW Group", "VWAGY"), "AUDI": ("VW Group", "VWAGY"), "PORSCHE": ("VW Group", "VWAGY"),
    "BMW": ("BMW", "BMWYY"), "MINI": ("BMW", "BMWYY"),
    "MERCEDES-BENZ": ("Mercedes", "MBGYY"), "MERCEDES BENZ": ("Mercedes", "MBGYY"),
    "SUBARU": ("Subaru", "FUJHY"),
    "MAZDA": ("Mazda", "MZDAY"),
    "VOLVO": ("Volvo Cars", "VLVCY"),
    "VINFAST": ("VinFast", "VFS"),
    "POLESTAR": ("Polestar", "PSNY"),
}

# Counters
monthly_make = collections.Counter()          # (parent, ticker, YYYY-MM) -> complaints
monthly_model = collections.Counter()         # (parent, make, model, modelyear, YYYY-MM)
monthly_total = collections.Counter()         # YYYY-MM -> all vehicle consumer complaints (all makes)
seen = set()                                  # ODINO dedup (per make-month key handled below)
make_survey = collections.Counter()

n_rows = n_kept = 0
with open(f"{DATA}/FLAT_CMPL.txt", encoding="latin-1", newline="") as f:
    rdr = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
    for row in rdr:
        n_rows += 1
        if len(row) < 21:
            continue
        odino, mfr, make, model, myear = row[1], row[2], row[3].strip().upper(), row[4].strip().upper(), row[5]
        ldate, cmpl_type, prod_type = row[16], row[20].strip(), (row[45].strip() if len(row) > 45 else "")
        if prod_type != "V" or cmpl_type in EXCLUDE_SOURCES:
            continue
        if len(ldate) != 8 or not ldate.isdigit() or ldate < "20000101":
            continue
        month = f"{ldate[:4]}-{ldate[4:6]}"
        key = (odino, make, model, myear)      # dedup component rows of same complaint
        if key in seen:
            continue
        seen.add(key)
        n_kept += 1
        make_survey[make] += 1
        monthly_total[month] += 1
        if make in PARENTS:
            parent, ticker = PARENTS[make]
            monthly_make[(parent, ticker, month)] += 1
            if myear.isdigit() and int(myear) >= 2023:
                monthly_model[(parent, make, model, myear, month)] += 1

with open(f"{OUT}/monthly_by_parent.csv", "w") as f:
    w = csv.writer(f); w.writerow(["parent", "ticker", "month", "complaints"])
    for (p, t, m), c in sorted(monthly_make.items()):
        w.writerow([p, t, m, c])
with open(f"{OUT}/monthly_by_model.csv", "w") as f:
    w = csv.writer(f); w.writerow(["parent", "make", "model", "model_year", "month", "complaints"])
    for (p, mk, md, my, m), c in sorted(monthly_model.items()):
        w.writerow([p, mk, md, my, m, c])
with open(f"{OUT}/monthly_total.csv", "w") as f:
    w = csv.writer(f); w.writerow(["month", "complaints"])
    for m, c in sorted(monthly_total.items()):
        w.writerow([m, c])
with open(f"{OUT}/make_survey.json", "w") as f:
    json.dump(make_survey.most_common(60), f, indent=1)

print(f"rows={n_rows:,} kept_unique_complaint_products={n_kept:,}")
print("last 3 months totals:", sorted(monthly_total.items())[-3:])
