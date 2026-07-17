"""Complaint-velocity signal + spike->recall lead-lag validation.

Signal: for each parent-month, complaint *share* of all vehicle consumer
complaints (normalizes out market-wide reporting drift, e.g. NHTSA app
adoption), z-scored against that parent's trailing 24-month share.

Validation: does a z>=2 spike month raise the probability that the parent
files a major recall (>=100k potential units) within the next 90 days?
Permutation test: shuffle spike labels within parent, 2000 draws.
"""
import pandas as pd, numpy as np, os, json

OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")
rng = np.random.default_rng(7)

mk = pd.read_csv(f"{OUT}/monthly_by_parent.csv")
tot = pd.read_csv(f"{OUT}/monthly_total.csv").rename(columns={"complaints": "total"})
rcl = pd.read_csv(f"{OUT}/recall_campaigns.csv", dtype={"rcdate": str})

df = mk.merge(tot, on="month")
df["share"] = df["complaints"] / df["total"]
df["dt"] = pd.PeriodIndex(df["month"], freq="M")
df = df.sort_values(["parent", "dt"])

def zscores(g):
    g = g.set_index("dt").sort_index()
    # reindex to continuous months so trailing windows are calendar-true
    idx = pd.period_range(g.index.min(), g.index.max(), freq="M")
    g = g.reindex(idx)
    g["share"] = g["share"].fillna(0.0)
    g["complaints"] = g["complaints"].fillna(0)
    roll = g["share"].rolling(24, min_periods=18)
    mean, std = roll.mean().shift(1), roll.std().shift(1)
    g["base_mean_cnt"] = g["complaints"].rolling(24, min_periods=18).mean().shift(1)
    g["z"] = (g["share"] - mean) / std
    return g

frames = []
for p, g in df.groupby("parent"):
    ticker = g["ticker"].iloc[0]
    z = zscores(g[["dt", "share", "complaints"]].copy())
    z["parent"], z["ticker"] = p, ticker
    frames.append(z.reset_index(names="dt"))
Z = pd.concat(frames)
Z.to_csv(f"{OUT}/z_scores.csv", index=False)

# ---- current snapshot: Apr-Jun 2026 (last 3 full months) ----
snap = Z[Z["dt"].isin(pd.PeriodIndex(["2026-04", "2026-05", "2026-06"], freq="M"))]
snap_agg = (snap.groupby(["parent", "ticker"])
            .agg(mean_z=("z", "mean"), q2_complaints=("complaints", "sum"),
                 base_mean_cnt=("base_mean_cnt", "last"))
            .sort_values("mean_z", ascending=False))
snap_agg.to_csv(f"{OUT}/snapshot_2026Q2.csv")
print("=== Apr-Jun 2026 snapshot (mean z of monthly share vs trailing 24m) ===")
print(snap_agg.round(2).to_string())

# ---- validation: spike -> major recall within 90 days ----
rcl["rcdt"] = pd.to_datetime(rcl["rcdate"], format="%Y%m%d")
major = rcl[rcl["pot_affected"] >= 100_000]

V = Z[(Z["dt"] >= pd.Period("2012-01", "M")) & (Z["dt"] <= pd.Period("2025-12", "M"))].copy()
V = V[V["base_mean_cnt"] >= 20].dropna(subset=["z"])  # stable-base parents only
V["month_end"] = V["dt"].dt.to_timestamp(how="end").dt.normalize()

def outcome_within_90d(row):
    m = major[major["parent"] == row["parent"]]
    return ((m["rcdt"] > row["month_end"]) & (m["rcdt"] <= row["month_end"] + pd.Timedelta(days=90))).any()

V["recall_90d"] = V.apply(outcome_within_90d, axis=1)
V["spike"] = V["z"] >= 2

p_spike = V.loc[V["spike"], "recall_90d"].mean()
p_base = V.loc[~V["spike"], "recall_90d"].mean()
obs_diff = p_spike - p_base
n_spike = int(V["spike"].sum())

# permutation within parent
diffs = []
for _ in range(2000):
    perm = V.groupby("parent")["spike"].transform(lambda s: rng.permutation(s.values))
    diffs.append(V.loc[perm, "recall_90d"].mean() - V.loc[~perm, "recall_90d"].mean())
pval = float((np.array(diffs) >= obs_diff).mean())

val = {"n_parent_months": len(V), "n_spikes": n_spike,
       "p_recall90_given_spike": round(float(p_spike), 4),
       "p_recall90_no_spike": round(float(p_base), 4),
       "diff": round(float(obs_diff), 4), "perm_pvalue": pval}
print("\n=== validation ===\n", json.dumps(val, indent=1))
json.dump(val, open(f"{OUT}/validation.json", "w"), indent=1)

# ---- model-level hot spots: MY2024+, complaints in last 6 full months ----
md = pd.read_csv(f"{OUT}/monthly_by_model.csv")
recent = md[md["month"].isin(["2026-01","2026-02","2026-03","2026-04","2026-05","2026-06"])]
hot = (recent[recent["model_year"] >= 2024]
       .groupby(["parent", "make", "model", "model_year"])["complaints"].sum()
       .sort_values(ascending=False).head(15))
print("\n=== model-level hot spots (MY2024+, Jan-Jun 2026) ===")
print(hot.to_string())
hot.to_csv(f"{OUT}/model_hotspots.csv")
