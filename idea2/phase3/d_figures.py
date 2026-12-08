"""Summary figures: reliability of every measure (fig6) and the class shift in the wave drill (fig7)."""
import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import *
A = json.load(open(TABLES / "A_results.json")); B = json.load(open(TABLES / "B_results.json")); B2 = json.load(open(TABLES / "B2_results.json"))
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "font.size": 11,
                     "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
rows = [("Game: raw pressure rate (65 OL, halves by game)", A["rel_split_half_game"]["y"]["mean"], "g"),
        ("Game: pressure over expected (POE)", A["rel_split_half_game"]["oe"]["mean"], "poe"),
        ("Game: POE, continuous outcome", A["ppoe_reliability"], "g"),
        ("Combine: wave push-off, 1st vs 2nd half of reversals (99 OL)", B["rel"]["push|halves"]["rel"], "w"),
        ("  same, after removing Combine-class offset", B2["push|position_and_class"]["rel"], "w"),
        ("Combine: wave push-off, same-type pairs (only 50 OL)", B["rel"]["push|same_type_alt"]["rel"], "w"),
        ("Combine: wave braking, 1st vs 2nd half", B["rel"]["brake|halves"]["rel"], "g"),
        ("Combine: wave push-off adjusted for entry speed", B["rel"]["push_adj|halves"]["rel"], "g"),
        ("Combine: push-off at y-reversals (Phase II tool)", B["rel"]["push_yreversal|halves"]["rel"], "g"),
        ("Combine: whole-shuffle peak accel (Phase II lead)", B["rel"]["whole_shuffle_peak_accel|halves"]["rel"], "g")]
rows = rows[::-1]
fig, ax = plt.subplots(figsize=(10, 5.6))
for i, (lab, v, k) in enumerate(rows):
    col = IU_RED if k in ("poe", "w") else ("#A9B2BA" if v < 0.6 else INK)
    ax.barh(i, max(v, 0), color=col, height=.62)
    ax.text(max(v, 0) + .02, i, f"{v:.2f}", va="center", fontsize=10, color=INK)
ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=9.5)
ax.axvline(.6, color=INK, ls="--", lw=1); ax.text(.61, len(rows) - .45, "gate 0.60", fontsize=9)
ax.set_xlim(0, 1.0); ax.set_xlabel("Reliability of the player average (Spearman-Brown)")
ax.set_title("POE and the wave push-off both sit near 0.5, short of the 0.60 gate", loc="left")
fig.text(0.01, 0.005, "Crimson: the two measures in the link. Grey: below gate. Source: BDB 2027 tracking, 2023 to 2025.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .025, 1, 1)); fig.savefig(FIG / "fig6_reliability_all.png", dpi=200); plt.close()

S = pd.read_parquet(OUT / "wave_subreps.parquet").join(pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id"), on="nfl_id")
fig, ax = plt.subplots(1, 2, figsize=(10, 4.6))
for j, (col, lab) in enumerate([("push", "Push-off peak acceleration (yd/s$^2$)"), ("entry", "Speed entering the reversal (yd/s)")]):
    for i, (yr, g) in enumerate(S.groupby("draft_year")):
        v = g[col].to_numpy(); jit = np.random.default_rng(i).normal(0, .06, len(v))
        ax[j].scatter(np.full(len(v), i) + jit, v, s=10, color="#A9B2BA", alpha=.7)
        ax[j].plot([i - .3, i + .3], [v.mean()] * 2, color=IU_RED, lw=3); ax[j].text(i, v.max() + .15, f"{v.mean():.1f}", ha="center", color=IU_RED, fontsize=10)
    ax[j].set_xticks(range(3), [f"{y} class" for y in sorted(S.draft_year.unique())]); ax[j].set_ylabel(lab, fontsize=10)
fig.suptitle("The same drill produces lower push-off and entry speed in each later class, with the same 40 speed", x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Each dot is one reversal. Crimson line is the class mean. Wave run-out and 40-yard peak speeds are equal across classes, and 2025 wave clips are shorter (124 vs 161 to 165 frames).", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .93)); fig.savefig(FIG / "fig7_wave_class_shift.png", dpi=200); plt.close()
print("ok")
