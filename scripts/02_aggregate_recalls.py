"""FLAT_RCL_POST_2010.txt -> one row per (recall campaign, parent).

A campaign spans many make/model/year/component rows; dedup on CAMPNO.
POTAFF (potential units affected) is taken as the max seen per campaign
(it repeats per row; max is robust to blank component rows).
"""
import csv, os

DATA = os.path.expanduser("~/alt-data-vehicle-quality/data")
OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")
csv.field_size_limit(10**8)

PARENT_MAP = {
    "TESLA": ("Tesla", "TSLA"),
    "FORD": ("Ford", "F"), "LINCOLN": ("Ford", "F"),
    "CHEVROLET": ("GM", "GM"), "GMC": ("GM", "GM"), "BUICK": ("GM", "GM"), "CADILLAC": ("GM", "GM"),
    "RIVIAN": ("Rivian", "RIVN"), "LUCID": ("Lucid", "LCID"),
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
    "SUBARU": ("Subaru", "FUJHY"), "MAZDA": ("Mazda", "MZDAY"),
    "VOLVO": ("Volvo Cars", "VLVCY"), "VINFAST": ("VinFast", "VFS"), "POLESTAR": ("Polestar", "PSNY"),
}

camps = {}  # (campno, parent) -> [rcdate, potaff, rcltype]
with open(f"{DATA}/FLAT_RCL_POST_2010.txt", encoding="latin-1", newline="") as f:
    rdr = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
    for row in rdr:
        if len(row) < 17:
            continue
        campno, make, rcltype, potaff, rcdate = row[1], row[2].strip().upper(), row[10].strip(), row[11], row[15]
        if rcltype != "V" or make not in PARENT_MAP:
            continue
        if len(rcdate) != 8 or not rcdate.isdigit():
            continue
        parent, ticker = PARENT_MAP[make]
        pa = int(potaff) if potaff.strip().isdigit() else 0
        k = (campno, parent)
        if k in camps:
            camps[k][1] = max(camps[k][1], pa)
        else:
            camps[k] = [rcdate, pa, ticker]

with open(f"{OUT}/recall_campaigns.csv", "w") as f:
    w = csv.writer(f); w.writerow(["campno", "parent", "ticker", "rcdate", "pot_affected"])
    for (campno, parent), (rcdate, pa, ticker) in sorted(camps.items(), key=lambda x: x[1][0]):
        w.writerow([campno, parent, ticker, rcdate, pa])
print(f"campaign-parent rows: {len(camps):,}; latest: {max(v[0] for v in camps.values())}")
