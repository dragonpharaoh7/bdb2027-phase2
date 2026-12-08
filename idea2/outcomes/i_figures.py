import json
from oc_common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
C = pd.read_csv(OT / "C_family.csv"); feats = FEATURES
# fig 1: forest of the 13 features for Y1 and Y3
fig, ax = plt.subplots(1, 2, figsize=(10, 5.2), sharey=True)
for a, o, t in zip(ax, ["Y1_pressure", "Y3_fast"], ["Pressure allowed", "Fast pressure (by 2.5 s)"]):
    d = C[C.outcome == o].set_index("feature").loc[feats]
    y = np.arange(len(feats))[::-1]
    a.errorbar(d.beta, y, xerr=1.96 * d.se, fmt="o", color=IU_RED, ecolor=MUTED, capsize=2, ms=4)
    a.axvline(0, color=INK, lw=0.8); a.set_title(t, loc="left", fontsize=11, color=INK)
    a.set_yticks(y); a.set_yticklabels([f"{k} (n={int(n)})" for k, n in zip(d.index, d.n_players)])
    a.set_xlabel("log-odds per +1 SD of the Combine measure (95% interval)")
fig.suptitle("No Combine measure moves pressure beyond noise (hierarchical model; n = linemen with the measure)", x=0.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(OF / "fig_o1_family_forest.png", dpi=170); plt.close(fig)
# fig 2: variance components by outcome
A = [r for r in json.load(open(OT / "A_context.json"))["variance_components"] if len(r["groups"]) == 3]
lab = {"Y1_pressure": "Pressure", "Y2_peakprob": "Peak prob.\n(logit)", "Y3_fast": "Fast\npressure", "Y4_late": "Late\npressure", "Y5_sack": "Sack", "Y6_hurry": "Hurry\nonly"}
fig, ax = plt.subplots(figsize=(8, 4)); w = 0.26
for j, (k, c, n) in enumerate([(0, IU_RED, "Player"), (1, MUTED, "Offense team-season"), (2, INK, "Defense team-season")]):
    ax.bar(np.arange(len(A)) + (j - 1) * w, [r["tau"][k] for r in A], w, color=c, label=n)
ax.set_xticks(range(len(A))); ax.set_xticklabels([lab[r["o"]] for r in A]); ax.set_ylabel("SD of random effect (model scale)")
ax.legend(frameon=False, fontsize=9); ax.set_title("Players carry real variance for fast pressure and hurries; sacks vary by team and defense, not by player", loc="left", fontsize=10.5)
fig.tight_layout(); fig.savefig(OF / "fig_o2_variance_components.png", dpi=170); plt.close(fig)
# fig 3: stability of the primary and speed composite by season / experience
E = pd.read_csv(OT / "E_stability.csv"); E = E[E.outcome.isin(["Y1_pressure", "Y3_fast"])]
subs = ["season_2023", "season_2024", "season_2025", "exp_0", "exp_1", "exp_2"]
fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for a, c, t in zip(ax, ["z_ngs_athleticism_score", "z_pc_speed"], ["NGS athleticism score", "Speed/power composite"]):
    for o, col, off in [("Y1_pressure", IU_RED, -0.1), ("Y3_fast", INK, 0.1)]:
        d = E[(E.outcome == o) & (E.feature == c)].set_index("subset").reindex(subs)
        a.errorbar(np.arange(len(subs)) + off, d.beta, yerr=1.96 * d.se, fmt="o", color=col, capsize=2, ms=4, label=o.split("_")[1] if False else ("Pressure" if o == "Y1_pressure" else "Fast pressure"))
    a.axhline(0, color=MUTED, lw=0.8); a.set_xticks(range(len(subs))); a.set_xticklabels(["2023", "2024", "2025", "rookie", "year 2", "year 3"], fontsize=9)
    a.set_title(t, loc="left", fontsize=10.5)
ax[0].set_ylabel("log-odds per +1 SD (95% interval)"); ax[0].legend(frameon=False, fontsize=9)
fig.suptitle("Combine coefficients do not hold their sign across seasons or years in the league", x=0.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(OF / "fig_o3_stability.png", dpi=170); plt.close(fig)
# fig 4: position-specific (a priori features)
D = pd.read_csv(OT / "D_position.csv"); D = D[D.outcome == "Y1_pressure"].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(7, 3.8)); y = np.arange(len(D))[::-1]
ax.errorbar(D.beta, y, xerr=1.96 * D.se, fmt="o", color=IU_RED, ecolor=MUTED, capsize=2, ms=4)
ax.set_yticks(y); ax.set_yticklabels([f"{p}: {c} (n={n})" for p, c, n in zip(D.position, D.feature, D.n_players)]); ax.axvline(0, color=INK, lw=0.8)
ax.set_xlabel("log-odds of pressure per +1 SD within position (95% interval)")
ax.set_title("Position-specific features, chosen before the run: small groups, wide intervals", loc="left", fontsize=10.5)
fig.tight_layout(); fig.savefig(OF / "fig_o4_position.png", dpi=170); plt.close(fig)
print("ok")
