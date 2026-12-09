"""Chase the leads from the component map (story_dissect.py): robustness of the top cells.
Run: PYTHONPATH=. python idea2/story/story_threads.py   Writes docs/story_numbers8.json"""
import json, runpy, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
g = runpy.run_path(str(ROOT/"idea2"/"story"/"story_dissect.py"))
Pl, Z, ZA, asp, L, pl, S, Rp = (g[k] for k in ["Pl","Z","ZA","asp","L","pl","S","Rp"])
rng = np.random.default_rng(2027)
fisher = g["fisher_ci"]
def r_(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0,1]; lo, hi = fisher(r, len(d)); return dict(r=float(r), lo=float(lo), hi=float(hi), n=len(d))
def boot(x, y, n=3000):
    d = pd.concat([x, y], axis=1).dropna().values; bs = [np.corrcoef(d[rng.integers(0,len(d),len(d))].T)[0,1] for _ in range(n)]
    return float(np.percentile(bs,2.5)), float(np.percentile(bs,97.5))
def partial(x, y, ctrl):
    d = pd.concat([x.rename("x"), y.rename("y")] + [c.rename(f"c{i}") for i, c in enumerate(ctrl)], axis=1).dropna()
    X = np.c_[np.ones(len(d)), d[[f"c{i}" for i in range(len(ctrl))]].values]
    rx = d.x - X @ np.linalg.lstsq(X, d.x.values, rcond=None)[0]; ry = d.y - X @ np.linalg.lstsq(X, d.y.values, rcond=None)[0]
    r = np.corrcoef(rx, ry)[0,1]; lo, hi = fisher(r, len(d) - len(ctrl)); return dict(r=float(r), lo=float(lo), hi=float(hi), n=len(d))
cls = pl.draft_year; pos = pl.nfl_position; R = {}
POE = ZA["Less pressure over expected"]; RATE = ZA["Lower raw pressure rate"]; SPD = ZA["Peak speed in the set"]; ACC = ZA["First-step acceleration in the set"]
# 1. lead: push vs POE, by class and position, plus weight-adjusted
R["push_poe"] = {"all": r_(Z.push, POE), "boot": boot(Z.push, POE)}
R["push_poe"]["by_class"] = {int(k): r_(Z.push[cls.reindex(Z.index)==k], POE) for k in [2023,2024,2025]}
R["push_poe"]["by_pos"] = {k: r_(Z.push[pos.reindex(Z.index)==k], POE) for k in ["T","G","C"]}
# 2. tempo
tp = Z.tempo
R["tempo"] = {"poe": r_(tp, POE), "rate": r_(tp, RATE), "set_speed": r_(tp, SPD), "set_accel": r_(tp, ACC),
              "poe_boot": boot(tp, POE), "speed_boot": boot(tp, SPD)}
R["tempo"]["poe_by_class"] = {int(k): r_(tp[cls.reindex(tp.index)==k], POE) for k in [2023,2024,2025]}
R["tempo"]["speed_by_class"] = {int(k): r_(tp[cls.reindex(tp.index)==k], SPD) for k in [2023,2024,2025]}
R["tempo"]["poe_given_push"] = partial(tp, POE, [Z.push]); R["tempo"]["speed_given_push"] = partial(tp, SPD, [Z.push])
R["tempo"]["with_shuffle_dur"] = r_(Pl.tempo, Rp.groupby("nfl_id").dur.mean().reindex(Pl.index)); R["tempo"]["with_width"] = r_(Z.tempo, Z.width); R["tempo"]["with_peak_speed"] = r_(Z.tempo, Z.shuffle_peak_speed)
R["tempo"]["rev_per_rep"] = float(Rp.n_rev.mean()); R["tempo"]["raw_poe_pos_cent"] = r_(Pl.tempo, asp["Less pressure over expected"])
# 3. does anything beat or add to push for POE?
for k in ["brake","exit","shuffle_peak_speed","abrupt","tempo","entry"]:
    R[f"{k}_given_push"] = partial(Z[k], POE, [Z.push])
R["peak_speed_and_push_ols"] = {}
d = pd.concat([Z.push, Z.shuffle_peak_speed, Z.tempo, POE.rename("y")], axis=1).dropna()
import statsmodels.api as sm
m = sm.OLS(d.y, sm.add_constant(d[["push","shuffle_peak_speed","tempo"]])).fit(); R["ols_push_peak_tempo"] = dict(n=len(d), r2=float(m.rsquared), coef=m.params.round(4).to_dict(), p=m.pvalues.round(3).to_dict())
m1 = sm.OLS(d.y, sm.add_constant(d[["push"]])).fit(); R["ols_push_only_r2"] = float(m1.rsquared)
# LOCO R2 for push, push+peak+tempo
def loco(cols, y):
    d = pd.concat([Z[cols], y.rename("y"), cls.reindex(Z.index).rename("c")], axis=1).dropna(); pr = pd.Series(np.nan, index=d.index); nm = pr.copy()
    for k in [2023,2024,2025]:
        tr, te = d[d.c!=k], d[d.c==k]; b = np.linalg.lstsq(np.c_[np.ones(len(tr)), tr[cols].values], tr.y.values, rcond=None)[0]
        pr[te.index] = np.c_[np.ones(len(te)), te[cols].values] @ b; nm[te.index] = tr.y.mean()
    return dict(n=len(d), r2=float(1-((d.y-pr)**2).sum()/((d.y-nm)**2).sum()))
R["loco"] = {"push": loco(["push"], POE), "brake": loco(["brake"], POE), "exit": loco(["exit"], POE), "peak": loco(["shuffle_peak_speed"], POE),
             "tempo": loco(["tempo"], POE), "abrupt": loco(["abrupt"], POE), "push+tempo": loco(["push","tempo"], POE), "push+peak+tempo": loco(["push","shuffle_peak_speed","tempo"], POE)}
# 4. set aspects: symmetry, tempo
R["symmetry_set_speed"] = {"all": r_(Z.symmetry, SPD), "by_class": {int(k): r_(Z.symmetry[cls.reindex(Z.index)==k], SPD) for k in [2023,2024,2025]}}
# 5. class-year component means (position-centered raw, units as is)
cm = Pl.groupby("cls")[["push","brake","entry","exit","shuffle_peak_speed","width","tempo","abrupt","quick_peak"]].mean().round(3); R["class_means"] = cm.to_dict()
R["class_n"] = Pl.groupby("cls").size().to_dict()
# 6. team: within-team push vs POE
tm = L.team.reindex(Z.index); dd = pd.concat([Z.push.rename("x"), POE.rename("y"), tm.rename("t")], axis=1).dropna()
dd = dd.groupby("t").filter(lambda s: len(s) >= 2); dd["x"] -= dd.groupby("t").x.transform("mean"); dd["y"] -= dd.groupby("t").y.transform("mean")
R["within_team"] = dict(r=float(dd[["x","y"]].corr().iloc[0,1]), n=len(dd), teams=int(dd.t.nunique()) if "t" in dd else None)
json.dump(R, open(ROOT/"docs"/"story_numbers8.json","w"), indent=1, default=str)
print(json.dumps({k: R[k] for k in R if k not in ("class_means","class_n")}, indent=0, default=str)[:6000])
print(cm); print(R["class_n"])

# ---- figure 7 ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
IU_RED, INK, MUTED, RULE = g["IU_RED"], g["INK"], g["MUTED"], g["RULE"]; GRAY = "#A9B2BA"; cm_ = {2023: GRAY, 2024: INK, 2025: IU_RED}
fig, axs = plt.subplots(1, 3, figsize=(14, 4.7), gridspec_kw={"width_ratios": [1, 1, 1]})
for ax, y, ttl, yl, mult in [(axs[0], POE, "Tempo vs pressure", "Pressure avoided vs expected (pp)", 100), (axs[1], SPD, "Tempo vs set peak speed", "Peak speed in the set (yd/s, class-centered)", 1)]:
    q = pd.concat([Z.tempo.rename("x"), y.rename("y"), cls.reindex(Z.index).rename("c")], axis=1).dropna()
    for k, gg in q.groupby("c"): ax.scatter(gg.x, gg.y*mult, s=26, color=cm_[int(k)], label=f"{int(k)}", zorder=3)
    b = np.polyfit(q.x, q.y*mult, 1); xs = np.linspace(q.x.min(), q.x.max(), 30); ax.plot(xs, np.polyval(b, xs), color=IU_RED, lw=2.2)
    ax.axhline(0, color=RULE, lw=1); ax.axvline(0, color=RULE, lw=1); r0 = np.corrcoef(q.x, q.y)[0,1]
    ax.set_title(f"{ttl}: r {r0:+.2f}", loc="left", fontsize=11.5, fontweight="bold", color=INK); ax.set_xlabel("Tempo: turns per second (SD, within position and class)"); ax.set_ylabel(yl)
axs[0].legend(frameon=False, fontsize=8.5, ncol=3, loc="upper right", columnspacing=.8, handletextpad=.1); axs[0].set_ylim(top=axs[0].get_ylim()[1]*1.15)
ax = axs[2]; items = [("Push vs pressure, all", R["push_poe"]["all"], IU_RED), ("  2023 class", R["push_poe"]["by_class"][2023], INK), ("  2024 class", R["push_poe"]["by_class"][2024], INK), ("  2025 class", R["push_poe"]["by_class"][2025], INK),
         ("  Tackles", R["push_poe"]["by_pos"]["T"], MUTED), ("  Guards", R["push_poe"]["by_pos"]["G"], MUTED),
         ("Tempo vs pressure, all", R["tempo"]["poe"], IU_RED), ("  after removing Push", R["tempo"]["poe_given_push"], INK)]
for i, (lb, d, col) in enumerate(items):
    yy = len(items)-1-i; ax.plot([d["lo"], d["hi"]], [yy, yy], color=col, lw=2.2); ax.plot(d["r"], yy, "o", color=col, ms=8, zorder=3); ax.text(1.0, yy, f"n {d['n']}", ha="right", va="center", color=MUTED, fontsize=8.5)
ax.set_yticks(range(len(items)), [i[0] for i in items][::-1], fontsize=9.5); ax.axvline(0, color=INK, lw=1); ax.set_xlim(-1, 1); ax.set_xlabel("Correlation with pressure avoided"); ax.set_title("Checks on the two threads", loc="left", fontsize=11.5, fontweight="bold", color=INK)
fig.suptitle("Push is the lead; turns per second is a second, separate thread that also holds in every class", x=.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(.01, .005, "Position-centered, then centered within Combine class. Tempo = reversals per second of shuffle. Intervals are 95% (Fisher). Source: BDB 2027.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .93)); fig.savefig(ROOT/"figures"/"story"/"story_fig7_threads.png", dpi=200); plt.close()
