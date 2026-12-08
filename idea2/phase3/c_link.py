"""Block C: the one primary link test (shrunk POE vs wave push-off) plus labeled secondary checks.
Primary frozen in docs/oline-prespec.md (Amendment 2) before this was run."""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from common import *
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
P = pd.read_parquet(OUT / "poe_player_final.parquet")          # 65 OL, shrunk POE
W = pd.read_parquet(OUT / "wave_player_scores.parquet")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id")
old = pd.read_parquet(CLEAN.parent / "idea2" / "poe_combine_link.parquet")
D = P.join(W.drop(columns=["pos"]), how="left")
R = {"n_poe_players": len(P), "n_with_any_wave": int(D.push_c.notna().sum())}

def boot_ci(x, y, n=5000):
    idx = np.arange(len(x)); out = []
    for _ in range(n):
        b = rng.choice(idx, len(idx)); 
        if np.std(x[b]) == 0 or np.std(y[b]) == 0: continue
        out.append(np.corrcoef(x[b], y[b])[0, 1])
    return np.percentile(out, [2.5, 97.5])
def perm_p(x, y, r, n=10000):
    c = sum(abs(np.corrcoef(x, rng.permutation(y))[0, 1]) >= abs(r) for _ in range(n)); return (c + 1) / (n + 1)
def test(df, xcol, ycol="poe_shrunk", full=True):
    d = df[[xcol, ycol]].dropna(); x, y = d[xcol].to_numpy(), d[ycol].to_numpy()
    r = float(np.corrcoef(x, y)[0, 1]); n = len(d); lo, hi = fisher_ci(r, n)
    o = dict(n=n, r=r, fisher_lo=lo, fisher_hi=hi, p_t=float(stats.pearsonr(x, y)[1]), spearman=float(stats.spearmanr(x, y)[0]))
    if full:
        bl, bh = boot_ci(x, y); o.update(boot_lo=float(bl), boot_hi=float(bh), p_perm=perm_p(x, y, r))
    return o

# ---------------- primary ----------------
prim = D[D.n_sub >= 2].copy()
R["primary"] = test(prim, "push_c")
R["primary"]["n_subreps_median"] = float(prim.n_sub.median())
# reliabilities for disattenuation (from Blocks A and B)
Ares = json.load(open(TABLES / "A_results.json")); Bres = json.load(open(TABLES / "B_results.json"))
rw = Bres["rel"]["push|halves"]["rel"]; rp = Ares["rel_split_half_game"]["oe"]["mean"]
R["primary"]["rel_wave"] = rw; R["primary"]["rel_poe"] = rp; R["primary"]["ceiling"] = float(np.sqrt(rw * rp))
R["primary"]["r_disattenuated_upper_reference"] = R["primary"]["r"] / R["primary"]["ceiling"]
# partial r with weight and position
q = prim.dropna(subset=["push_c", "poe_shrunk"]).copy()
rx = smf.ols("push ~ weight + C(position)", q).fit().resid; ry = smf.ols("poe_shrunk ~ weight + C(position)", q).fit().resid
R["primary"]["partial_r_weight_position"] = float(np.corrcoef(rx, ry)[0, 1])
m = smf.ols("I(poe_shrunk*100) ~ push_c", q).fit(); R["primary"]["slope_pct_points_per_yd_s2"] = float(m.params["push_c"]); R["primary"]["sd_push_c"] = float(q.push_c.std())
print("PRIMARY", json.dumps(R["primary"], indent=1))

# ---------------- weak replication by draft class ----------------
cls = {}
for yr, g in prim.groupby("draft_year"):
    if len(g) >= 8: 
        x = test(g, "push_c", full=False); cls[int(yr)] = dict(n=x["n"], r=x["r"], lo=x["fisher_lo"], hi=x["fisher_hi"])
R["by_draft_class"] = cls
# season-specific POE (50+ snaps), raw, same expected model
f = load_snaps(); f["xp"] = fit_expected(f).predict(f); f["oe"] = f.y - f.xp
sea = {}
for s, g in f.groupby("season"):
    n = g.groupby("nfl_id").size(); g = g[g.nfl_id.isin(n[n >= 50].index)]
    Ps = g.groupby("nfl_id").oe.mean().rename("poe_s")
    x = prim[["push_c"]].join(Ps, how="inner"); t = test(x, "push_c", "poe_s", full=False); sea[int(s)] = dict(n=t["n"], r=t["r"], lo=t["fisher_lo"], hi=t["fisher_hi"])
R["by_season_poe"] = sea
# random halves of games: POE from half A, vs wave; POE from half B vs wave
games = f.game_id.unique(); hs = []
kids = set(prim.index)
for _ in range(200):
    gh = dict(zip(games, rng.random(len(games)) < .5)); h = f.game_id.map(gh).values
    pa = f[h & f.nfl_id.isin(kids)].groupby("nfl_id").oe.mean(); pb = f[~h & f.nfl_id.isin(kids)].groupby("nfl_id").oe.mean()
    for pp in (pa, pb):
        x = prim[["push_c"]].join(pp.rename("p"), how="inner").dropna(); hs.append(np.corrcoef(x.push_c, x.p)[0, 1])
R["game_halves_r"] = dict(mean=float(np.mean(hs)), lo=float(np.percentile(hs, 2.5)), hi=float(np.percentile(hs, 97.5)), share_negative=float((np.array(hs) < 0).mean()))

# ---------------- secondary / sensitivity (labeled, uncorrected) ----------------
sec = {}
def add(name, df, xcol, ycol="poe_shrunk"): sec[name] = test(df, xcol, ycol, full=False)
add("raw POE instead of shrunk", prim, "push_c", "poe")
D2 = prim.join(P[["ppoe"]].rename(columns={"ppoe": "ppoe2"}), how="left") if "ppoe" not in prim else prim
add("continuous outcome (pressure prob. over expected)", prim, "push_c", "ppoe")
add("players with 3+ subreps", prim[prim.n_sub >= 3], "push_c")
add("push-off adjusted for entry speed", D[D.n_sub >= 2], "push_adj_c")
add("brake (min accel before reversal)", D[D.n_sub >= 2], "brake_c")
D["entry_c"] = D.entry - D.groupby("pos" if "pos" in D else "position").entry.transform("mean")
add("entry speed alone", D[D.n_sub >= 2], "entry_c")
add("Phase II whole-shuffle peak accel (rel 0.57), all 120 reps", D, "whole_shuffle_peak_accel_c")
o = old[["wave_peak_accel_z", "mirror_peak_accel_z", "mirror_peak_decel_z", "mirror_mean_speed_6s_z"]]
Dj = D.join(o, how="left")
add("Phase II feature: wave peak accel (whole clip), new POE", Dj, "wave_peak_accel_z")
add("mirror peak accel", Dj, "mirror_peak_accel_z"); add("mirror brake", Dj, "mirror_peak_decel_z")

# ---- post hoc (exploratory): remove the Combine-class offset in the wave measure and in POE ----
cc = D.copy()
for col in ["push_c", "poe_shrunk", "whole_shuffle_peak_accel_c"]:
    cc[col + "_cc"] = cc[col] - cc.groupby("draft_year")[col].transform("mean")
ccp = cc[cc.n_sub >= 2]
sec["POST HOC class-centered push-off vs class-centered POE"] = test(ccp, "push_c_cc", "poe_shrunk_cc", full=True)
sec["POST HOC class-centered whole-shuffle peak accel vs class-centered POE"] = test(cc, "whole_shuffle_peak_accel_c_cc", "poe_shrunk_cc", full=True)
R["secondary"] = sec
print(json.dumps({k: (round(v["r"], 3), v["n"], round(v.get("boot_lo", np.nan), 3), round(v.get("boot_hi", np.nan), 3), round(v.get("p_perm", np.nan), 3)) for k, v in sec.items()}, indent=1))
print("by class", cls, "\nby season", sea, "\nhalves", R["game_halves_r"])
json.dump(R, open(TABLES / "C_results.json", "w"), indent=1, default=float)
D.to_parquet(OUT / "link_table.parquet")

# ---------------- figure 5: scatter ----------------
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "font.size": 11,
                     "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
pr = R["primary"]
fig, ax = plt.subplots(figsize=(7.2, 5.2))
cols = {"T": INK, "G": IU_RED, "C": MUTED}
for pos, g in q.groupby("position"):
    ax.scatter(g.push_c, g.poe_shrunk * 100, s=36, color=cols[pos], label=f"{pos} ({len(g)})", zorder=3)
b = np.polyfit(q.push_c, q.poe_shrunk * 100, 1); xs = np.linspace(q.push_c.min(), q.push_c.max(), 50)
ax.plot(xs, np.polyval(b, xs), color="#333", lw=1.4); ax.axhline(0, color=RULE, lw=1); ax.axvline(0, color=RULE, lw=1)
ax.set_xlabel("Wave push-off, mean over reversals (yd/s$^2$ vs position average)"); ax.set_ylabel("Shrunk pressure over expected (pct. points)")
ax.set_title(f"Wave push-off and POE: r = {pr['r']:.2f}, 95% interval {pr['boot_lo']:.2f} to {pr['boot_hi']:.2f}", loc="left")
ax.legend(frameon=False, loc="upper right", fontsize=9)
fig.text(0.01, 0.005, f"n = {pr['n']} OL. Push-off reliability {rw:.2f}, below the 0.60 gate. Bootstrap interval, permutation p = {pr['p_perm']:.3f}. One test of record; see text.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(FIG / "fig5_link_scatter.png", dpi=200); plt.close()
