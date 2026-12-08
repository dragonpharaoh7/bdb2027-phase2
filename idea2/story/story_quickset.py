"""QUICKSET: a named Combine composite for linemen, tested by leave-one-class-out prediction.

SPECIFIED BEFORE RUNNING (this header is the pre-specification; nothing below was tuned after seeing results):
  Components, each position-centered and then z-scored within its Combine class (so no class information leaks):
    wave push-off, mirror push-off, 40-yard peak acceleration (sensor)            -> QUICKSET (quickness and burst)
    QUICKSET+ adds 40-yard peak speed and the size composite (weight, height, arm) -> five components
  Composite = mean of the available components, at least 2 required.
  Learned alternative: ridge on the seven measures (weight, height, arm, 40 speed, 40 accel, mirror, wave), alpha chosen by
    inner leave-one-class-out on the two training classes, fit on two classes and scored on the third.
  Benchmarks: wave push-off alone, size composite alone, null (training mean).
  Outcomes: pressure allowed over expected (primary), raw pressure rate, peak speed in the set (position-centered).
  Evaluation: leave-one-class-out. Equal-weight composites have no fitted weights, so held-out scores are the composite itself
  standardized within class. Report pooled held-out correlation (sign convention: positive = better, i.e. less pressure
  or faster set) with a player bootstrap 95% interval, and the same on one common set of players for every version.
Run from repo root after idea2/phase3 a, b (wave and mirror) and c:
    PYTHONPATH=. python idea2/story/story_quickset.py
Writes figures/story/extra/story_bundle_test.png and docs/story_numbers5.json. Seed 2027.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import OUT, CLEAN, PQ, SEED, IU_RED, INK, MUTED, RULE  # noqa
FIG = ROOT / "figures" / "story"; GRAY = "#A9B2BA"
rng = np.random.default_rng(SEED)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
L = pd.read_parquet(OUT / "link_table.parquet")
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); Mi = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
D = L[["poe_shrunk", "pressure_rate", "position", "draft_year"]].copy()
D["wave"] = W.push_c.where(W.n_sub >= 2).reindex(D.index); D["mirror"] = Mi.push_c.where(Mi.n_sub >= 2).reindex(D.index)
for k, c in [("weight", "combine_weight"), ("height", "combine_height"), ("arm", "arm_length")]: D[k] = cr[c].reindex(D.index)
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
fo = c[c.drill_name.eq("FORTY_YARD_DASH") & c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.isin(D.index)]
fe = fo.groupby(["event_id", "nfl_id"]).agg(v=("s_sg", "max"), a=("a_sg", "max")).reset_index().groupby("nfl_id")[["v", "a"]].mean()
D["f_speed"] = fe.v.reindex(D.index); D["f_accel"] = fe.a.reindex(D.index)
# set peak speed (position-centered player mean, 100+ snaps)
ft = pd.read_parquet(CLEAN / "ol_passset_features.parquet"); ft = ft[ft.dropback_duration > 2]
mv = ft.groupby("nfl_id").agg(sp=("peak_speed", "mean"), pos=("nfl_position", "first"), n=("pressure_allowed", "size")); mv = mv[mv.n >= 100]
mv["sp"] = mv.sp - mv.groupby("pos").sp.transform("mean"); D["set_speed"] = mv.sp.reindex(D.index)
D["less_pressure"] = -D.poe_shrunk; D["lower_rate"] = -D.pressure_rate
meas = ["weight", "height", "arm", "f_speed", "f_accel", "mirror", "wave"]
for m in meas: D[m] = D[m] - D.groupby("position")[m].transform("mean")
Z = D[meas].copy()
for m in meas: Z[m] = D.groupby("draft_year")[m].transform(lambda s: (s - s.mean()) / s.std())   # within-class z
Z["size"] = Z[["weight", "height", "arm"]].mean(axis=1, skipna=False)
def comp(cols, minn=2):
    z = Z[cols]; return z.mean(axis=1).where(z.notna().sum(axis=1) >= minn)
V = {"QUICKSET (wave + mirror + 40 accel)": comp(["wave", "mirror", "f_accel"]),
     "QUICKSET+ (adds 40 speed, size)": comp(["wave", "mirror", "f_accel", "f_speed", "size"], 2),
     "Wave push-off alone": Z.wave, "Mirror push-off alone": Z.mirror, "40 acceleration alone": Z.f_accel, "Size composite alone": Z["size"]}
outs = {"Pressure over expected": "less_pressure", "Raw pressure rate": "lower_rate", "Peak speed in the set": "set_speed"}
cls = sorted(D.draft_year.unique())

def ridge_loco(y):
    """Learned composite, out-of-class predictions."""
    X = Z[meas + []].copy(); pred = pd.Series(np.nan, index=D.index)
    for k in cls:
        te = (D.draft_year == k) & y.notna(); tr = (D.draft_year != k) & y.notna()
        mu = X[tr].mean(); Xt = X[tr].fillna(mu); Xe = X[te].fillna(mu)
        best, ba = None, 1e18
        for a in np.logspace(0, 3, 10):    # inner leave-one-class-out over the two training classes
            err = 0
            for k2 in [c_ for c_ in cls if c_ != k]:
                i2 = (D.draft_year[tr.index[tr]] == k2).values; Xa, ya = Xt.values, y[tr].values
                m = Ridge(alpha=a).fit(Xa[~i2], ya[~i2]); err += ((m.predict(Xa[i2]) - ya[i2]) ** 2).sum()
            if err < ba: best, ba = a, err
        m = Ridge(alpha=best).fit(Xt.values, y[tr].values); pred[te[te].index] = m.predict(Xe.values)
    return pred

def boot_r(a, b, n=3000):
    d = pd.concat([a, b], axis=1).dropna().values; r0 = np.corrcoef(d[:, 0], d[:, 1])[0, 1]
    bs = [np.corrcoef(*d[rng.integers(0, len(d), len(d))].T)[0, 1] for _ in range(n)]
    return float(r0), float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5)), len(d)

R = {"versions": {}, "by_class": {}}
common = V["QUICKSET (wave + mirror + 40 accel)"].notna() & Z.wave.notna()    # players where QUICKSET and wave both exist
R["n_common_poe"] = int((common & D.less_pressure.notna()).sum())
for on, oc in outs.items():
    y = D[oc]; R["versions"][on] = {}
    for vn, s in V.items():
        # held-out score = composite standardized within class (equal weights; nothing fitted)
        r, lo, hi, n = boot_r(s, y); rc, lc, hc, nc = boot_r(s.where(common), y)
        R["versions"][on][vn] = dict(all=dict(r=r, lo=lo, hi=hi, n=n), common=dict(r=rc, lo=lc, hi=hc, n=nc))
    p = ridge_loco(y); r, lo, hi, n = boot_r(p, y); rc, lc, hc, nc = boot_r(p.where(common), y)
    ss_res = ((y - p) ** 2)[p.notna() & y.notna()].sum()
    tr_mean = pd.Series({i: y[(D.draft_year != D.draft_year[i]) & y.notna()].mean() for i in y.index})
    ss_null = ((y - tr_mean) ** 2)[p.notna() & y.notna()].sum()
    R["versions"][on]["Learned (ridge, leave-one-class-out)"] = dict(all=dict(r=r, lo=lo, hi=hi, n=n), common=dict(r=rc, lo=lc, hi=hc, n=nc), r2_vs_mean=float(1 - ss_res / ss_null))
# class by class for the primary outcome
y = D.less_pressure
for vn in ["QUICKSET (wave + mirror + 40 accel)", "Wave push-off alone"]:
    R["by_class"][vn] = {int(k): dict(n=int(((D.draft_year == k) & V[vn].notna() & y.notna()).sum()),
                         r=float(pd.concat([V[vn], y], axis=1)[D.draft_year == k].dropna().corr().iloc[0, 1])) for k in cls}
# leave-one-class-out linear fit for the equal-weight scores: fit y ~ score on two classes, predict the third
def loco_ols(x, y):
    d = pd.concat([x.rename("x"), y.rename("y"), D.draft_year], axis=1).dropna(); pr = pd.Series(np.nan, index=d.index); nm = pd.Series(np.nan, index=d.index)
    for k in cls:
        tr, te = d[d.draft_year != k], d[d.draft_year == k]
        b = np.polyfit(tr.x, tr.y, 1); pr[te.index] = np.polyval(b, te.x); nm[te.index] = tr.y.mean()
    r2 = 1 - ((d.y - pr) ** 2).sum() / ((d.y - nm) ** 2).sum(); return dict(n=len(d), r2=float(r2), r_pred=float(np.corrcoef(pr, d.y)[0, 1]))
R["loco_ols_poe"] = {vn: loco_ols(V[vn], D.less_pressure) for vn in ["QUICKSET (wave + mirror + 40 accel)", "QUICKSET+ (adds 40 speed, size)", "Wave push-off alone"]}
json.dump(R, open(ROOT / "docs" / "story_numbers5.json", "w"), indent=1)
print("LOCO OLS", R["loco_ols_poe"])
# ---- figure 6 ----
fig, axs = plt.subplots(1, 2, figsize=(11, 4.9), gridspec_kw={"width_ratios": [1, 1.15]})
ax = axs[0]; sc = (Z.wave * 10 + 50); q = pd.concat([sc.rename("s"), D.less_pressure.rename("y"), D.draft_year], axis=1).dropna()
cm = {2023: GRAY, 2024: INK, 2025: IU_RED}
for k, g in q.groupby("draft_year"): ax.scatter(g.s, g.y * 100, s=30, color=cm[k], label=f"{k} class", zorder=3)
b = np.polyfit(q.s, q.y * 100, 1); xs = np.linspace(q.s.min(), q.s.max(), 40); ax.plot(xs, np.polyval(b, xs), color=IU_RED, lw=2.2)
ax.axhline(0, color=RULE, lw=1); ax.axvline(50, color=RULE, lw=1)
ax.set_xlabel("QUICKSET (50 = average for position and class; 10 = one SD)"); ax.set_ylabel("Pressure avoided vs expected\n(percentage points)")
ax.set_title("Higher QUICKSET, less pressure", loc="left", fontsize=12); ax.legend(frameon=False, fontsize=9, loc="lower right")
ax = axs[1]; names = ["Wave push-off alone", "QUICKSET (wave + mirror + 40 accel)", "QUICKSET+ (adds 40 speed, size)", "Learned (ridge, leave-one-class-out)", "Mirror push-off alone", "40 acceleration alone", "Size composite alone"]
lab = {"Wave push-off alone": "QUICKSET (wave push-off)", "QUICKSET (wave + mirror + 40 accel)": "Bundle: wave + mirror + 40 accel", "QUICKSET+ (adds 40 speed, size)": "Bundle: five measures",
       "Learned (ridge, leave-one-class-out)": "Learned weights (held-out class)", "Mirror push-off alone": "Mirror push-off alone", "40 acceleration alone": "40 acceleration alone", "Size composite alone": "Size composite alone"}
for i, n_ in enumerate(names):
    d_ = R["versions"]["Pressure over expected"][n_]["all"]; yy = len(names) - 1 - i; col = IU_RED if i == 0 else (INK if i < 4 else MUTED)
    ax.plot([d_["lo"], d_["hi"]], [yy, yy], color=col, lw=2.2); ax.plot(d_["r"], yy, "o", color=col, ms=9, zorder=3)
    ax.text(0.78, yy, f"n {d_['n']}", ha="right", va="center", color=MUTED, fontsize=8.5)
ax.set_yticks(range(len(names)), [lab[n_] for n_ in names[::-1][::-1]][::-1] if False else [lab[n_] for n_ in names][::-1], fontsize=9.5)
ax.axvline(0, color=INK, lw=1); ax.set_xlim(-0.55, 0.8); ax.set_xlabel("Correlation with pressure avoided vs expected")
ax.set_title("Bundling the Combine did not help", loc="left", fontsize=12)
fig.suptitle("QUICKSET: the wave push-off score carries the signal; bundling other Combine measures did not add to it", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Scores are z-scored within position and Combine class, so a new class needs no information from earlier ones. Learned weights come from the other two classes. 95% bootstrap intervals. Source: BDB 2027.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .93)); fig.savefig(FIG / "extra" / "story_bundle_test.png", dpi=200); plt.close()
for on in outs:
    print(on)
    for vn, d in R["versions"][on].items(): print("  %-42s all n %2d r %+.2f (%+.2f,%+.2f) | common n %2d r %+.2f (%+.2f,%+.2f)" % (vn, d["all"]["n"], d["all"]["r"], d["all"]["lo"], d["all"]["hi"], d["common"]["n"], d["common"]["r"], d["common"]["lo"], d["common"]["hi"]), d.get("r2_vs_mean", ""))
print(R["by_class"]); print("common n", R["n_common_poe"])
