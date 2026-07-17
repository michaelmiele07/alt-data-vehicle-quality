"""Two-panel figure for the research note (light surface, print)."""
import json, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT = os.path.expanduser("~/alt-data-vehicle-quality/output")

INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, BASE, SURF = "#e1e0d9", "#c3c2b7", "#fcfcfb"
BLUE, RED = "#2a78d6", "#e34948"

plt.rcParams.update({
    "font.family": "Helvetica", "font.size": 8.5,
    "text.color": INK, "axes.edgecolor": BASE, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "figure.facecolor": SURF, "axes.facecolor": SURF,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.9), width_ratios=[1.35, 1])

# --- Panel A: Mazda steering complaints ---
s = json.load(open(f"{OUT}/mazda_steering_monthly.json"))
ser = pd.Series(s); ser.index = pd.to_datetime(ser.index, format="%Y-%m")
ser = ser.asfreq("MS", fill_value=0)
full, partial = ser.iloc[:-1], ser.iloc[-2:]
ax1.plot(full.index, full.values, color=BLUE, lw=2, solid_capstyle="round")
ax1.plot(partial.index, partial.values, color=BLUE, lw=2, ls=(0, (2, 2)))
ax1.annotate("Jul is partial", xy=(partial.index[-1], partial.values[-1]),
             xytext=(-2, -11), textcoords="offset points", fontsize=7, color=MUTED, ha="right")
for xd, label, ytxt in [("2024-01-10", "Recall 24V022 filed\n(grease remedy)", 26),
                        ("2026-01-26", "NHTSA opens\nRQ26002", 36)]:
    x = pd.Timestamp(xd)
    ax1.axvline(x, color=MUTED, lw=0.8, ls=":", zorder=1)
    ax1.annotate(label, xy=(x, ytxt), xytext=(-4, 0), textcoords="offset points",
                 fontsize=7, color=INK2, ha="right", va="top")
ax1.set_title("Mazda steering complaints per month (all models)", fontsize=9, color=INK, loc="left", pad=8)
ax1.xaxis.set_major_locator(mdates.YearLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax1.set_ylim(0, 40)
ax1.grid(axis="x", visible=False)
for sp in ("top", "right"):
    ax1.spines[sp].set_visible(False)

# --- Panel B: Q2 2026 z-score board ---
snap = pd.read_csv(f"{OUT}/snapshot_2026Q2.csv")
snap = snap[snap["base_mean_cnt"] >= 20].sort_values("mean_z")
colors = [RED if z > 0 else BLUE for z in snap["mean_z"]]
bars = ax2.barh(snap["ticker"], snap["mean_z"], color=colors, height=0.62, zorder=2)
for b, z in zip(bars, snap["mean_z"]):
    off = 0.07 if z >= 0 else -0.07
    ax2.text(z + off, b.get_y() + b.get_height() / 2, f"{z:+.1f}",
             va="center", ha="left" if z >= 0 else "right", fontsize=7, color=INK2)
ax2.axvline(0, color=BASE, lw=1, zorder=1)
ax2.set_title("Complaint-share z-score, Apr–Jun 2026 avg", fontsize=9, color=INK, loc="left", pad=8)
ax2.set_xlim(-1.7, 2.6)
ax2.grid(axis="y", visible=False)
ax2.tick_params(axis="y", length=0, labelsize=7.5)
for sp in ("top", "right", "left"):
    ax2.spines[sp].set_visible(False)

fig.tight_layout(w_pad=2.5)
fig.savefig(f"{OUT}/figure1.png", dpi=220, bbox_inches="tight", facecolor=SURF)
print("saved", f"{OUT}/figure1.png")
