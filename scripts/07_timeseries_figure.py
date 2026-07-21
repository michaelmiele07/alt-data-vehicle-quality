"""Time-series figure: complaint-share z-score over time for selected makers
(lines, left axis) over total consumer-complaint volume (bars, right axis).

Raw parent share is dominated by the high-volume makers, so a small maker's
move is invisible in share space. The signal is each maker's share z-scored
against its own trailing 24-month baseline; plotted as a time series, Mazda's
2026 break above the z=2 line is visible while peers stay in their normal
band. Total monthly volume (bars) sits underneath so the lines are not
misread as volume drift.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")

Z = pd.read_csv(f"{OUT}/z_scores.csv")
Z["dt"] = pd.to_datetime(Z["dt"].astype(str).str.replace(r"([0-9]{4}-[0-9]{2}).*", r"\1-01", regex=True))
# smooth to a trailing 3-month mean z (matches the Q2 snapshot methodology,
# which averages three months; single-month z is too noisy to read)
Z = Z.sort_values(["parent", "dt"])
Z["z3"] = Z.groupby("parent")["z"].transform(lambda s: s.rolling(3, min_periods=2).mean())
Z = Z[Z["dt"] >= "2019-01-01"]
tot = pd.read_csv(f"{OUT}/monthly_total.csv").rename(columns={"complaints": "total"})

# the current top movers plus Mazda, Mazda drawn last and bold
show = ["Toyota", "Hyundai", "Volvo Cars", "Mazda"]
show = [p for p in show if p in set(Z["parent"])]

fig, ax = plt.subplots(figsize=(9.2, 4.3), dpi=200)
ax2 = ax.twinx()

tv = tot.copy(); tv["dt"] = pd.to_datetime(tv["month"] + "-01")
tv = tv[tv["dt"] >= "2019-01-01"]
ax2.bar(tv["dt"], tv["total"], width=22, color="#ecebe3", zorder=0)
ax2.set_ylabel("total consumer complaints / month (bars)", fontsize=8, color="#9a988f")
ax2.tick_params(axis="y", labelsize=7, colors="#9a988f")
ax2.set_ylim(0, tv["total"].max() * 1.25)

palette = ["#8f9bb3", "#c8a06a", "#a98fb0", "#0b0b0b"]
for parent, color in zip(show, palette):
    g = Z[Z["parent"] == parent].sort_values("dt")
    is_mazda = parent == "Mazda"
    ax.plot(g["dt"], g["z3"], color="#c0392b" if is_mazda else color,
            lw=2.6 if is_mazda else 1.2, zorder=6 if is_mazda else 3,
            label=f"{parent} ({g['ticker'].iloc[0]})")

ax.axhline(2, color="#9a988f", lw=0.9, ls="--", zorder=2)
ax.text(pd.Timestamp("2019-02-01"), 2.1, "z = 2 spike threshold",
        fontsize=6.8, color="#7a7870")
ax.set_ylim(-3, 4.2)
ax.set_zorder(ax2.get_zorder() + 1)
ax.patch.set_visible(False)
ax.set_ylabel("complaint-share z-score, trailing 3-mo mean (lines)", fontsize=8)
ax.tick_params(labelsize=7)
ax.set_title("Complaint-share signal over time — Mazda clears the spike line in 2026",
             fontsize=11, loc="left")
ax.legend(fontsize=6.8, ncol=3, loc="upper left", frameon=False,
          handlelength=1.4, columnspacing=1.1)
ax.spines["top"].set_visible(False); ax2.spines["top"].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/figure2.png", bbox_inches="tight")
print("wrote", f"{OUT}/figure2.png", "| shown:", show)
