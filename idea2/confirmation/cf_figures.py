"""Figures for the confirmation: (1) out-of-sample verdict by lead and design, (2) family-wise max null with the leads, (3) single-player dependence."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cf_common import *

IU_RED, INK, MUTED, RULE = "#990000", "#0E1825", "#75838F", "#E2E7E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "font.size": 10,
                     "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
pl = json.load(open(TAB / "player_leads.json")); sn = json.load(open(TAB / "snap_leads.json")); fam = json.load(open(TAB / "family.json"))
inf = json.load(open(TAB / "influence.json")); mx = pd.read_csv(TAB / "family_null_max.csv")

# ---- fig C1: one-sided permutation p by lead and design
rows = []
for lead in ["L1", "L2"]:
    for d in ["LOCO", "ROLL", "SEASON", "RAND"]: rows.append((lead, d, pl[lead][d]["p_one_sided"]))
for lead in ["L3", "L4"]:
    for d in ["LOCO", "ROLL", "SEASON", "RAND"]: rows.append((lead, d, sn[lead][d]["p_one_sided"]))
T = pd.DataFrame(rows, columns=["lead", "design", "p"])
labels = {"L1": "L1 wave push-off r\n(unadjusted)", "L2": "L2 wave push-off,\nclass-adjusted slope", "L3": "L3 snap-level wave\n(class-centered)", "L4": "L4 draft capital\n(snap-level)"}
fig, ax = plt.subplots(figsize=(8, 4.4)); designs = ["LOCO", "ROLL", "SEASON", "RAND"]; w = 0.2
for k, d in enumerate(designs):
    v = T[T.design == d].set_index("lead").p.reindex(["L1", "L2", "L3", "L4"])
    ax.bar(np.arange(4) + (k - 1.5) * w, v.to_numpy(), w, color=[IU_RED, INK, MUTED, "#B9C1C7"][k], label={"LOCO": "Leave one class out (primary)", "ROLL": "Rolling origin", "SEASON": "Early seasons to 2025", "RAND": "500 random player splits"}[d])
ax.axhline(0.05, color="#333", lw=1, ls="--"); ax.text(3.45, 0.06, "0.05", fontsize=8, color="#333", ha="right")
ax.set_xticks(range(4)); ax.set_xticklabels([labels[l] for l in ["L1", "L2", "L3", "L4"]], fontsize=8.5); ax.set_ylabel("One-sided permutation p (out of sample)")
ax.set_ylim(0, 1); ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, 1.0), ncol=2)
ax.set_title("Out of sample, only the class-adjusted wave leads beat chance", loc="left")
fig.text(0.01, 0.005, "Bars are one-sided permutation p for the held-out statistic (R^2 for L1, L2; log-loss gain for L3, L4). Lower is better.\nHolm over the four primary (leave-one-class-out) p: only L2 passes.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .06, 1, 1)); fig.savefig(FIG / "cf1_out_of_sample_p.png", dpi=200); plt.close()

# ---- fig C2: family-wise max null
fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.hist(mx.max_abs_r_F, bins=40, color=RULE, edgecolor="white")
for lead, c, y in [("L1", MUTED, .92), ("L2", IU_RED, .78)]:
    r = abs(fam[lead]["r"]); ax.axvline(r, color=c, lw=2); ax.text(r + .004, ax.get_ylim()[1] * y, f"{lead}  |r| {r:.2f}\nfamily-wise p {fam[lead]['p_familywise']:.2f}", color=c, fontsize=8.5, va="top")
ax.axvline(fam["F_null_p95_of_max"], color=INK, lw=1, ls="--"); ax.text(fam["F_null_p95_of_max"] + .004, ax.get_ylim()[1] * .55, "95th percentile\nof the max", fontsize=8, color=INK)
ax.set_xlabel("Largest |r| over the 114-variant family (POE shuffled within position x class)"); ax.set_ylabel("Permutations")
ax.set_title("Searching this family finds r of 0.41 about one time in eight in pure noise", loc="left")
fig.tight_layout(); fig.savefig(FIG / "cf2_family_null.png", dpi=200); plt.close()

# ---- fig C3: single-player dependence (greedy removal)
g1 = pd.DataFrame(inf["L1"]["greedy_toward_null"]); g2 = pd.DataFrame(inf["L2"]["greedy_toward_null"])
fig, ax = plt.subplots(1, 2, figsize=(9, 3.8))
ax[0].plot([0] + g2.k.tolist(), [inf["L2"]["slope_pp_full"]] + g2.slope.tolist(), "o-", color=IU_RED); ax[0].axhline(0, color=MUTED, lw=.8)
ax[0].set_xlabel("Players removed (most influential first)"); ax[0].set_ylabel("L2 slope (pp POE per yd/s$^2$)"); ax[0].set_title("L2 slope as players are removed", loc="left")
for k, p in zip([0] + g2.k.tolist(), [inf["L2"]["p_cluster_full"]] + g2.p.tolist()): ax[0].annotate(f"p {p:.2f}", (k, ([inf['L2']['slope_pp_full']] + g2.slope.tolist())[k]), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7, color=MUTED)
ax[1].plot([0] + g1.k.tolist(), [inf["L1"]["r_full"]] + g1.r.tolist(), "o-", color=INK); ax[1].axhline(0, color=MUTED, lw=.8)
ax[1].set_xlabel("Players removed"); ax[1].set_ylabel("L1 r"); ax[1].set_title("L1 r as players are removed", loc="left")
fig.tight_layout(); fig.savefig(FIG / "cf3_single_player.png", dpi=200); plt.close()
print("figures done")
