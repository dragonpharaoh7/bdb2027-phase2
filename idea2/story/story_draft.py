"""Draft to Combine to game route for the OL story.
Run from repo root after idea2/phase3 a, b (wave and mirror), c, and idea2/story/story_measures.py:
    PYTHONPATH=. python idea2/story/story_draft.py
Writes figures/story/story_fig4_route.png and docs/story_numbers3.json. Exploratory. Seed 2027.
Draft capital = minus log of overall pick, so higher means drafted earlier.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import OUT, CLEAN, PQ, IU_RED, INK, MUTED, RULE, SEED, fisher_ci  # noqa
FIG = ROOT / "figures" / "story"; GRAY = "#A9B2BA"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
L = pd.read_parquet(OUT / "link_table.parquet")
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); M = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
ol = pl[pl.nfl_position.isin(["T", "G", "C"])].copy()
ol = ol.join(cr[["combine_height", "combine_weight", "arm_length"]], how="left")
ol["capital"] = -np.log(ol.draft_overall_pick)
ol["push"] = W.push_c.where(W.n_sub >= 2).reindex(ol.index); ol["mirror"] = M.push_c.where(M.n_sub >= 2).reindex(ol.index)
ol["push_cc"] = ol.push - ol.groupby("draft_year").push.transform("mean")
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
f = c[c.drill_name.eq("FORTY_YARD_DASH") & c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.isin(ol.index)]
fe = f.groupby(["event_id", "nfl_id"]).agg(v=("s_sg", "max"), a=("a_sg", "max")).reset_index().groupby("nfl_id")[["v", "a"]].mean()
ol["f_speed"] = fe.v.reindex(ol.index); ol["f_accel"] = fe.a.reindex(ol.index)
for col in ["combine_height", "combine_weight", "arm_length", "f_speed", "f_accel", "mirror"]:
    ol[col + "_c"] = ol[col] - ol.groupby("nfl_position")[col].transform("mean")
ol["weight_c"] = ol.combine_weight_c
ol["size"] = (ol[["combine_weight_c", "combine_height_c", "arm_length_c"]] / ol[["combine_weight_c", "combine_height_c", "arm_length_c"]].std()).mean(axis=1, skipna=False)
ol["push_c"] = ol.push   # already position-centered in wave_player_scores

def rci(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0, 1]; lo, hi = fisher_ci(r, len(d)); return dict(n=len(d), r=float(r), lo=float(lo), hi=float(hi))
def part(df, xc, yc, ctrl):
    d = df[[xc, yc] + ctrl].dropna()
    a = smf.ols(f"{xc} ~ " + "+".join(ctrl), d).fit().resid; b = smf.ols(f"{yc} ~ " + "+".join(ctrl), d).fit().resid
    r = float(np.corrcoef(a, b)[0, 1]); lo, hi = fisher_ci(r, len(d)); return dict(n=len(d), r=r, lo=float(lo), hi=float(hi))
# POE side
G = L[["poe_shrunk", "position", "weight", "draft_year", "n_sub", "push_c", "snaps"]].copy()
G["weight_c"] = G.weight - G.groupby("position").weight.transform("mean")
rows = [("Weight", "combine_weight_c", "Size", False), ("Height", "combine_height_c", "Size", False), ("Arm length", "arm_length_c", "Size", False),
        ("Size composite", "size", "Size", False), ("40-yard peak speed", "f_speed_c", "Speed", True), ("40-yard peak acceleration", "f_accel_c", "Speed", True),
        ("Mirror drill push-off", "mirror_c", "Quickness", True), ("Wave drill push-off", "push_c", "Quickness", True)]
out = []
for lab, col, grp, adj in rows:
    d = dict(label=lab, group=grp, draft=rci(ol[col], ol.capital), draft_adj=part(ol, col, "capital", ["weight_c"]) if adj else None)
    x = ol[col].reindex(G.index); G["_x"] = x
    d["poe"] = rci(G["_x"], -G.poe_shrunk)     # positive = less pressure allowed than expected
    out.append(d)
N = {"n_ol": int(ol.capital.notna().sum()), "measures": out}
# draft capital vs POE (65 who played 100+ snaps), selection caveat
G["capital"] = ol.capital.reindex(G.index)
N["capital_vs_less_pressure"] = rci(G.capital, -G.poe_shrunk)
# joint model of draft capital: class and position fixed effects
d = ol.dropna(subset=["capital", "combine_weight_c", "f_speed_c", "push_c", "mirror_c"]).copy()
for k in ["combine_weight_c", "f_speed_c", "push_c", "mirror_c"]: d[k + "_z"] = d[k] / d[k].std()
d["wz"], d["sz"], d["pz"], d["mz"] = d.combine_weight_c_z, d.f_speed_c_z, d.push_c_z, d.mirror_c_z
base = smf.ols("capital ~ C(nfl_position) + C(draft_year)", d).fit()
m_size = smf.ols("capital ~ wz + C(nfl_position) + C(draft_year)", d).fit()
m_sp = smf.ols("capital ~ wz + sz + C(nfl_position) + C(draft_year)", d).fit()
m_q = smf.ols("capital ~ wz + sz + pz + mz + C(nfl_position) + C(draft_year)", d).fit()
N["joint"] = {"n": int(len(d)), "r2_base": base.rsquared, "r2_size": m_size.rsquared, "r2_size_speed": m_sp.rsquared, "r2_all": m_q.rsquared,
              "adj_r2": [base.rsquared_adj, m_size.rsquared_adj, m_sp.rsquared_adj, m_q.rsquared_adj],
              "coef": {k: [float(m_q.params[k]), float(m_q.conf_int().loc[k, 0]), float(m_q.conf_int().loc[k, 1])] for k in ["wz", "sz", "pz", "mz"]}}
# the wave link to POE given pick (log only)
G["capital_c"] = G.capital
N["wave_poe_given_capital_weight"] = part(G.assign(npoe=-G.poe_shrunk), "push_c", "npoe", ["capital_c", "weight_c"])
json.dump(N, open(ROOT / "docs" / "story_numbers3.json", "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in N.items() if k != "measures"}, indent=1, default=float))
for o in out: print(o["label"], "draft", (o["draft"]["n"], round(o["draft"]["r"], 2), round(o["draft"]["lo"], 2), round(o["draft"]["hi"], 2)),
                     "adj", None if not o["draft_adj"] else round(o["draft_adj"]["r"], 2), "poe", (o["poe"]["n"], round(o["poe"]["r"], 2), round(o["poe"]["lo"], 2), round(o["poe"]["hi"], 2)))
# ---- figure 6 ----
fig, axs = plt.subplots(1, 2, figsize=(10.5, 5.3), sharey=True)
ys = {}; y = 0
for i, o in enumerate(out):
    if i and o["group"] != out[i - 1]["group"]: y += .7
    ys[i] = y; y += 1
top = max(ys.values()); colmap = {"Size": MUTED, "Speed": INK, "Quickness": IU_RED}
for ax, key, ttl in [(axs[0], "draft", "Drafted earlier"), (axs[1], "poe", "Allowed less pressure than expected")]:
    for i, o in enumerate(out):
        yy = top - ys[i]; v = o[key]; col = colmap[o["group"]]
        ax.plot([v["lo"], v["hi"]], [yy, yy], color=col, lw=2.2); ax.plot(v["r"], yy, "o", color=col, ms=9, zorder=3)
        ax.text(0.78, yy, f"n {v['n']}", ha="right", va="center", color=MUTED, fontsize=8.5)
    ax.axvline(0, color=INK, lw=1); ax.set_xlim(-0.5, 0.8); ax.set_title(ttl, loc="left", fontsize=11.5)
    ax.set_xlabel("Correlation, same position")
axs[0].set_yticks([top - ys[i] for i in range(len(out))], [o["label"] for o in out], fontsize=10)
fig.suptitle("The draft leans on weight and 40 speed, not on the wave push-off that links to pressure", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Left: all linemen with Combine data and a draft pick. Right: 65 linemen with 100+ pass snaps; positive means less pressure allowed than expected. Bars are 95% intervals. Source: BDB 2027.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .93)); fig.savefig(FIG / "story_fig4_route.png", dpi=200); plt.close()
