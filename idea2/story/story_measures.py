"""Broader Combine view and one added in-game measure (gap control) for the OL story.
Run from repo root after idea2/phase3 scripts a, b (wave and mirror), c:
    PYTHONPATH=. python idea2/story/story_measures.py
Writes figures/story/extra/ (measures and gap control, kept for the log, not in the paper) and docs/story_numbers2.json.
Everything here is exploratory except the wave link already specified in docs/oline-prespec.md. Seed 2027.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import OUT, CLEAN, PQ, TABLES, SEED, IU_RED, INK, MUTED, RULE, fisher_ci, spearman_brown  # noqa
FIG = ROOT / "figures" / "story"
GRAY = "#A9B2BA"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.titlecolor": INK})
N = {}

L = pd.read_parquet(OUT / "link_table.parquet")              # 65 OL with POE
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
M = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
D = L[["poe_shrunk", "pressure_rate", "position", "weight", "team", "draft_year", "snaps", "push_c", "n_sub"]].copy()
D.loc[D.n_sub < 2, "push_c"] = np.nan
D["height"] = cr.combine_height; D["arm"] = cr.arm_length
D["bmi"] = D.weight / D.height ** 2 * 703
D["log_pick"] = np.log(pl.draft_overall_pick.reindex(D.index))
D["push_cc"] = D.push_c - D.groupby("draft_year").push_c.transform("mean")
D["mirror"] = M.push_c.reindex(D.index).where(M.n_sub.reindex(D.index) >= 2)
# 40 sensor peak speed and acceleration
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
f = c[c.drill_name.eq("FORTY_YARD_DASH") & c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.isin(D.index)]
fe = f.groupby(["event_id", "nfl_id"]).agg(v=("s_sg", "max"), a=("a_sg", "max")).reset_index().groupby("nfl_id")[["v", "a"]].mean()
D["forty_speed"] = fe.v.reindex(D.index); D["forty_accel"] = fe.a.reindex(D.index)
for col in ["height", "arm", "bmi", "forty_speed", "forty_accel", "mirror", "log_pick"]:
    D[col + "_c"] = D[col] - D.groupby("position")[col].transform("mean")
D["weight_c"] = D.weight - D.groupby("position").weight.transform("mean")
D["sizecomp"] = (D[["weight_c", "height_c", "arm_c"]] / D[["weight_c", "height_c", "arm_c"]].std()).mean(axis=1, skipna=False)
for col in ["bmi_c", "forty_speed_c", "forty_accel_c", "mirror_c"]: pass

def r_ci(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0, 1]; lo, hi = fisher_ci(r, len(d))
    return dict(n=len(d), r=float(r), lo=float(lo), hi=float(hi))
def partial(df, xc, yc, ctrl):
    d = df[[xc, yc] + ctrl].dropna()
    rx = smf.ols(f"{xc} ~ " + "+".join(ctrl), d).fit().resid; ry = smf.ols(f"{yc} ~ " + "+".join(ctrl), d).fit().resid
    r = float(np.corrcoef(rx, ry)[0, 1]); lo, hi = fisher_ci(r, len(d)); return dict(n=len(d), r=r, lo=float(lo), hi=float(hi))

# (label, column, group, adjust for weight?)  sign convention: larger value = larger or faster
specs = [("Weight", "weight_c", "Size", False), ("Height", "height_c", "Size", False), ("Arm length", "arm_c", "Size", False),
         ("Size composite (weight, height, arm)", "sizecomp", "Size", False),
         ("40-yard peak speed (sensor)", "forty_speed_c", "Speed", True), ("40-yard peak acceleration (sensor)", "forty_accel_c", "Speed", True),
         ("Mirror drill push-off", "mirror_c", "Quickness", True), ("Wave push-off, all 50 (planned test)", "push_c", "Quickness", True),
         ("Wave push-off, within class (post hoc)", "push_cc", "Quickness", True)]
rows = []
for lab, col, grp, adj in specs:
    d = dict(label=lab, group=grp, poe=r_ci(D[col], D.poe_shrunk), rate=r_ci(D[col], D.pressure_rate))
    d["poe_adj"] = partial(D, col, "poe_shrunk", ["weight_c"]) if adj else None
    rows.append(d)
rows.append(dict(label="Draft pick (log, context only)", group="Context", poe=r_ci(D.log_pick_c, D.poe_shrunk), rate=r_ci(D.log_pick_c, D.pressure_rate),
                 poe_adj=partial(D, "log_pick_c", "poe_shrunk", ["weight_c"])))
N["measures"] = rows
N["wave_given_draft_pick"] = partial(D, "push_c", "poe_shrunk", ["log_pick_c", "weight_c"])
N["wave_cc_given_draft_pick"] = partial(D, "push_cc", "poe_shrunk", ["log_pick_c", "weight_c"])
N["n_poe_players"] = len(D)
N["push_vs_weight_r"] = r_ci(D.push_c, D.weight_c); N["forty_speed_vs_weight_r"] = r_ci(D.forty_speed_c, D.weight_c)

# ---- Figure 4 ----
fig, ax = plt.subplots(figsize=(10, 5.8))
ypos = {}; y = 0; gaps = []
labs = []
for i, rw in enumerate(rows):
    if i and rw["group"] != rows[i - 1]["group"]: y += 0.7
    ypos[i] = y; y += 1
top = max(ypos.values())
colmap = {"Size": MUTED, "Speed": INK, "Quickness": IU_RED, "Context": GRAY}
for i, rw in enumerate(rows):
    yy = top - ypos[i]; col = colmap[rw["group"]]; p = rw["poe"]
    ax.plot([p["lo"], p["hi"]], [yy, yy], color=col, lw=2.2); ax.plot(p["r"], yy, "o", color=col, ms=9, zorder=3)
    if rw["poe_adj"]:
        a = rw["poe_adj"]; ax.plot(a["r"], yy - .27, "o", mfc="white", mec=col, mew=1.6, ms=7, zorder=3)
    ax.text(0.78, yy, f"n {p['n']}", va="center", ha="right", color=MUTED, fontsize=8.5)
ax.set_yticks([top - ypos[i] for i in range(len(rows))], [r["label"] for r in rows], fontsize=9.5)
ax.axvline(0, color=INK, lw=1); ax.set_xlim(-0.75, 0.8); ax.set_ylim(-0.8, top + .7)
ax.set_xlabel("Correlation with pressure allowed over expected, same position\n(negative: more of the measure, less pressure allowed)")
for g, xx in [("Size", None)]: pass
ax.plot([], [], "o", color=INK, label="as measured"); ax.plot([], [], "o", mfc="white", mec=INK, mew=1.6, label="after removing weight")
ax.legend(frameon=False, loc="lower left", fontsize=9)
fig.suptitle("Among Combine measures, only wave push-off links to pressure, and size does not explain it", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Dots: correlation with shrunk POE, bars 95% interval, 65 linemen with 100+ snaps (fewer where a measure is missing). Pressure over expected already accounts for Combine weight. Only the wave planned test was specified in advance. Source: BDB 2027.", fontsize=7, color=MUTED, wrap=True)
fig.tight_layout(rect=(0, .04, 1, .94)); fig.savefig(FIG / "extra" / "story_extra_measures.png", dpi=200); plt.close()

# ---- gap control: change in lateral gap between adjacent same-team cohort linemen, snap to 1.0 s ----
w = pd.read_parquet(CLEAN / "ol_passset_window.parquet", columns=["game_id", "play_id", "nfl_id", "x", "y", "t", "glitch_track"]); w = w[~w.glitch_track]
pp = pd.read_parquet(CLEAN / "player_play.parquet"); tc = "team_abbr"
tm = pp[["game_id", "play_id", "nfl_id", tc]].drop_duplicates()
at = lambda t: w[(w.t - t).abs() < 0.06].groupby(["game_id", "play_id", "nfl_id"])[["x", "y"]].mean()
d = at(0.0).join(at(1.0), lsuffix="0", rsuffix="1", how="inner").reset_index().merge(tm, on=["game_id", "play_id", "nfl_id"])
rows_ = []
for (g, p_, t_), s in d.groupby(["game_id", "play_id", tc]):
    if len(s) < 2: continue
    s = s.sort_values("y0").reset_index(drop=True)
    for i in range(len(s) - 1):
        a, b = s.loc[i], s.loc[i + 1]; g0 = b.y0 - a.y0; g1 = b.y1 - a.y1
        if g0 > 3.5 or g0 < 0.3: continue
        rows_ += [(g, p_, a.nfl_id, g1 - g0), (g, p_, b.nfl_id, g1 - g0)]
R = pd.DataFrame(rows_, columns=["game_id", "play_id", "nfl_id", "dgap"])
G = R.groupby("nfl_id").dgap.agg(["mean", "count"]).query("count >= 30")
gm = R.groupby("nfl_id").game_id.apply(lambda s: sorted(s.unique())); h1, h2 = [], []
for n_, gs in gm.items():
    if n_ not in G.index or len(gs) < 4: continue
    ga = set(gs[::2]); x = R[R.nfl_id == n_]; h1.append(x[x.game_id.isin(ga)].dgap.mean()); h2.append(x[~x.game_id.isin(ga)].dgap.mean())
rel = spearman_brown(stats.spearmanr(h1, h2)[0])
J = G.join(D[["poe_shrunk", "push_c", "push_cc", "team", "weight_c", "forty_speed_c", "mirror_c", "sizecomp", "log_pick_c"]], how="inner").dropna(subset=["poe_shrunk"])
J["gap"] = J["mean"]
gn = {"players_30plus": len(G), "reliability_halves": float(rel), "n_split": len(h1), "mean_gap_change_yd": float(G["mean"].mean()), "sd_gap_change_yd": float(G["mean"].std())}
gn["gap_vs_poe"] = r_ci(J.gap, J.poe_shrunk)
jj = J.copy()
for cc_ in ["gap", "poe_shrunk"]: jj[cc_ + "_w"] = jj[cc_] - jj.groupby("team")[cc_].transform("mean")
k = jj.groupby("team").filter(lambda s: len(s) >= 2); gn["gap_vs_poe_within_team"] = r_ci(k.gap_w, k.poe_shrunk_w); gn["gap_vs_poe_within_team"]["teams"] = int(k.team.nunique())
gn["team_share_of_gap_variance"] = float(J.groupby("team").gap.transform("mean").var() / J.gap.var())
gn["gap_vs_poe_given_weight"] = partial(J, "gap", "poe_shrunk", ["weight_c"])
for lab, col in [("wave_push", "push_c"), ("wave_push_within_class", "push_cc"), ("mirror", "mirror_c"), ("forty_speed", "forty_speed_c"), ("size", "sizecomp")]:
    gn["gap_vs_" + lab] = r_ci(J[col], J.gap)
N["gap"] = gn
json.dump(N, open(ROOT / "docs" / "story_numbers2.json", "w"), indent=1, default=float)

# ---- Figure 5 ----
fig, ax = plt.subplots(figsize=(8.4, 5))
ax.scatter(J.gap, J.poe_shrunk * 100, s=34, color=GRAY, zorder=2)
b = np.polyfit(J.gap, J.poe_shrunk * 100, 1); xs = np.linspace(J.gap.min(), J.gap.max(), 50)
ax.plot(xs, np.polyval(b, xs), color=IU_RED, lw=2.4, zorder=3); ax.axhline(0, color=RULE, lw=1)
g1 = gn["gap_vs_poe"]
ax.set_xlabel("Average change in the gap to a neighboring lineman, snap to 1.0 s (yards)\n(positive: the gap opens)")
ax.set_ylabel("Pressure allowed over expected\n(percentage points)")
ax.set_title(f"Linemen whose gaps open allow more pressure (r = {g1['r']:+.2f})", loc="left")
ax.text(0.03, 0.96, f"Wave push-off does not clearly predict this gap measure\n(r = {gn['gap_vs_wave_push']['r']:+.2f}, interval {gn['gap_vs_wave_push']['lo']:+.2f} to {gn['gap_vs_wave_push']['hi']:+.2f}).", transform=ax.transAxes, va="top", color=MUTED, fontsize=9.5)
fig.text(0.01, 0.005, f"{g1['n']} linemen with 30+ gap snaps. 95% interval {g1['lo']:.2f} to {g1['hi']:.2f}. Gap reliability by game halves {rel:.2f}; teams hold {gn['team_share_of_gap_variance']*100:.0f}% of the variance. Measured inside the same window as the outcome. Source: BDB 2027 game tracking.", fontsize=7, color=MUTED, wrap=True)
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(FIG / "extra" / "story_extra_gap.png", dpi=200); plt.close()
print(json.dumps({"gap": gn, "wave_given_draft_pick": N["wave_given_draft_pick"], "wave_cc_given_draft_pick": N["wave_cc_given_draft_pick"]}, indent=1, default=float))
for r_ in rows: print(r_["label"], {k_: (None if v is None else (v["n"], round(v["r"], 2), round(v["lo"], 2), round(v["hi"], 2))) for k_, v in r_.items() if k_ in ("poe", "rate", "poe_adj")})
