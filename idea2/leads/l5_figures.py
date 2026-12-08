"""Figures for the leads study. Run from idea2/leads after l2, l3, l4."""
from lcommon import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "text.color": INK})
D = pd.read_parquet(OUT / "player_table.parquet"); F2 = pd.read_csv(TABLES / "F2_group_correlations.csv").set_index("grp")
R = pd.read_csv(TABLES / "R1_partial_controls.csv"); U = pd.read_csv(TABLES / "U_utilization.csv").set_index("grp")
# Fig 1: scatter by group
fig, ax = plt.subplots(1, 5, figsize=(14, 3.1), sharey=False)
for a, g in zip(ax, ["WR", "TE", "DB", "DL", "OL"]):
    d = D[D.grp == g]; a.scatter(d.x_speed, d.y_p90, s=14, color=IU_RED if g in ("WR", "DL") else MUTED, alpha=.75, lw=0)
    b = np.polyfit(d.x_speed, d.y_p90, 1); xs = np.linspace(d.x_speed.min(), d.x_speed.max(), 20); a.plot(xs, np.polyval(b, xs), color=INK, lw=1)
    f = F2.loc[g]; a.set_title(f"{g}  r = {f.r:.2f} [{f.lo:.2f}, {f.hi:.2f}]  n = {int(f.n)}", fontsize=9, loc="left")
    a.set_xlabel("Combine 40 peak speed (yd/s)")
ax[0].set_ylabel("In-game top speed, p90 (yd/s)")
fig.suptitle("Combine top speed tracks game top speed for WR and DL; for DL it is mostly body size (see Figure 2)", x=0.01, ha="left", fontsize=11, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, .93]); fig.savefig(FIG / "L1_scatter_by_group.png", dpi=200); plt.close(fig)
# Fig 2: r under controls
fig, ax = plt.subplots(figsize=(7.5, 3.8)); labs = ["none", "position FE", "weight", "position FE + weight"]; cols = [MUTED, "#C46C6C", "#7A3A3A", IU_RED]
groups = ["WR", "DL", "OL", "DB"]
for j, lab in enumerate(labs):
    for i, g in enumerate(groups):
        r = R[(R.grp == g) & (R.control == lab)]
        if r.empty: continue
        r = r.iloc[0]; y = i + (j - 1.5) * 0.17; ax.plot([r.lo, r.hi], [y, y], color=cols[j], lw=2); ax.plot(r.r, y, "o", color=cols[j], ms=5, label=lab if i == 0 else None)
ax.axvline(0, color=INK, lw=.8); ax.set_yticks(range(len(groups))); ax.set_yticklabels(groups); ax.invert_yaxis(); ax.set_xlabel("Within-group correlation, Combine 40 peak speed vs game top speed (95% interval)")
ax.legend(frameon=False, fontsize=8, loc="lower right", title="Adjusted for")
ax.set_title("The DL link falls to about zero once weight is held fixed; the WR link barely moves", loc="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "L2_controls.png", dpi=200); plt.close(fig)
# Fig 3: utilization
o = ["WR", "TE", "DB", "DL", "OL"]; fig, ax = plt.subplots(figsize=(6.5, 3.5))
ax.bar(o, [U.loc[g, "median_util"] for g in o], color=[IU_RED if g in ("DL", "OL") else MUTED for g in o], yerr=[[U.loc[g, "median_util"] - U.loc[g, "lo"] for g in o], [U.loc[g, "hi"] - U.loc[g, "median_util"] for g in o]], capsize=3, ecolor=INK)
for i, g in enumerate(o): ax.text(i, 0.03, f"n={int(U.loc[g,'n'])}", ha="center", color="white", fontsize=8)
ax.set_ylabel("Game p90 speed / Combine peak speed"); ax.set_ylim(0, 1)
ax.set_title("Speed utilization: linemen use about half of their Combine top speed, DL more than OL", loc="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "L3_utilization.png", dpi=200); plt.close(fig); print("ok")
