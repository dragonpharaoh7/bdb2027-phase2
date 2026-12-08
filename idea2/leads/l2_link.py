"""Pre-specified tests (docs/phase3-leads-prespec.md). Run from repo root: python idea2/leads/l2_link.py"""
import json
from lcommon import *
import statsmodels.formula.api as smf
from scipy import stats

B = 2000
rng0 = np.random.default_rng(SEED)
pl = players()
fr = pd.read_parquet(OUT / "forty_reps.parquet")
gp = pd.read_parquet(OUT / "game_play_peaks.parquet")
gp = gp[gp.n_after >= 20].merge(pl[["nfl_id", "grp"]], on="nfl_id")

# ---- player table
X = (fr.sort_values(["nfl_id", "attempt"]).groupby("nfl_id").head(2)
       .groupby("nfl_id").agg(x_speed=("peak_speed", "mean"), x_accel=("peak_accel", "mean"), nreps=("attempt", "size")).reset_index())
def p90(v): return np.percentile(v, 90)
def top5(v): return np.sort(np.asarray(v))[::-1][:5].mean()
Y = gp.groupby("nfl_id").agg(n_plays=("vmax", "size"), y_p90=("vmax", p90), y_top5=("vmax", top5),
                             ya_p90=("amax15", lambda v: np.nanpercentile(v, 90))).reset_index()
tm = pd.read_parquet(CLEAN / "player_play.parquet", columns=["nfl_id", "team_abbr"])
modal = tm.groupby("nfl_id").team_abbr.agg(lambda s: s.mode().iloc[0]).rename("team").reset_index()
D = (pl.merge(X, on="nfl_id").merge(Y, on="nfl_id").merge(modal, on="nfl_id", how="left"))
D = D[D.n_plays >= 60].copy()
D["pick"] = D.draft_overall_pick.fillna(260); D["lpick"] = np.log(D.pick)
D["cls"] = D.draft_year.astype(str)
D.to_parquet(OUT / "player_table.parquet")
print("analysis n by group\n", D.groupby("grp").size().to_dict(), "total", len(D))

def zg(df, col): return df.groupby("grp")[col].transform(lambda v: (v - v.mean()) / v.std(ddof=1))

def pooled_r(df, x="x_speed", y="y_p90", method="pearson"):
    zx, zy = zg(df, x), zg(df, y)
    return stats.spearmanr(zx, zy)[0] if method == "spearman" else np.corrcoef(zx, zy)[0, 1]

def boot_strat(df, fn, B=B, seed=SEED):
    rng = np.random.default_rng(seed); idx_by = [np.where(df.grp.values == g)[0] for g in df.grp.unique()]
    out = []
    for _ in range(B):
        ii = np.concatenate([rng.choice(ix, len(ix)) for ix in idx_by])
        try: out.append(fn(df.iloc[ii].reset_index(drop=True)))
        except Exception: out.append(np.nan)
    return np.array(out, float)

def ci(a): return [float(v) for v in np.nanpercentile(a, [2.5, 97.5])]

def perm_p(df, x="x_speed", y="y_p90", n=4000, seed=SEED):
    rng = np.random.default_rng(seed); r0 = pooled_r(df, x, y)
    zx, zy = zg(df, x).values, zg(df, y).values
    idx_by = [np.where(df.grp.values == g)[0] for g in df.grp.unique()]
    cnt = 0
    for _ in range(n):
        xp = zx.copy()
        for ix in idx_by: xp[ix] = zx[rng.permutation(ix)]
        if abs(np.corrcoef(xp, zy)[0, 1]) >= abs(r0) - 1e-12: cnt += 1
    return (cnt + 1) / (n + 1)

res = {}
# ---- reliabilities
def icc_pair(df_reps, col):
    d = df_reps.sort_values(["nfl_id", "attempt"]).groupby("nfl_id").head(2)
    d = d.groupby("nfl_id").filter(lambda z: len(z) == 2); d = d.assign(k=d.groupby("nfl_id").cumcount()).pivot(index="nfl_id", columns="k", values=col)
    a, b = d[0].values, d[1].values; n = len(a); x = np.c_[a, b]; gm = x.mean(); rm = x.mean(1); cm = x.mean(0)
    msr = 2 * ((rm - gm) ** 2).sum() / (n - 1); msc = n * ((cm - gm) ** 2).sum(); mse = ((x - rm[:, None] - cm[None, :] + gm) ** 2).sum() / (n - 1)
    return float((msr - mse) / (msr + mse + 2 * (msc - mse) / n)), n
frg = fr.merge(pl[["nfl_id", "grp"]], on="nfl_id"); frg = frg[frg.nfl_id.isin(D.nfl_id)]
rel_x = {g: icc_pair(d, "peak_speed") for g, d in frg.groupby("grp")}
rel_xa = {g: icc_pair(d, "peak_accel") for g, d in frg.groupby("grp")}

def split_half(df_plays, col, stat, reps=200, seed=SEED):
    rng = np.random.default_rng(seed); rs = []
    keep = df_plays[df_plays.nfl_id.isin(D.nfl_id)]
    pg = {n: (g.game_id.values, g[col].values) for n, g in keep.groupby("nfl_id")}
    for _ in range(reps):
        a, b = [], []
        for n, (gid, v) in pg.items():
            ug = np.unique(gid); rng.shuffle(ug); h = set(ug[: len(ug) // 2]); m = np.isin(gid, list(h))
            if m.sum() < 20 or (~m).sum() < 20: continue
            a.append(stat(v[m])); b.append(stat(v[~m]))
        rs.append(np.corrcoef(a, b)[0, 1])
    r = float(np.nanmean(rs)); return r, float(spearman_brown(r))
rel_y = {}; rel_ya = {}
for g, d in gp.groupby("grp"):
    rel_y[g] = split_half(d, "vmax", p90)
    if g in ("OL", "DL"): rel_ya[g] = split_half(d.dropna(subset=["amax15"]), "amax15", lambda v: np.nanpercentile(v, 90))
res["reliability"] = dict(x_speed_icc={g: v[0] for g, v in rel_x.items()}, x_accel_icc={g: v[0] for g, v in rel_xa.items()},
                          y_p90_splithalf_SB={g: v[1] for g, v in rel_y.items()}, ya_p90_splithalf_SB={g: v[1] for g, v in rel_ya.items()})
print(json.dumps(res["reliability"], indent=1))

# ---- P1
r1 = pooled_r(D); bs = boot_strat(D, pooled_r); p1 = perm_p(D)
res["P1"] = dict(n=len(D), r=r1, ci=ci(bs), perm_p=p1)
print("P1", res["P1"])

# ---- F2 per group
rows = []
for g, d in D.groupby("grp"):
    r = np.corrcoef(d.x_speed, d.y_p90)[0, 1]
    b = np.array([np.corrcoef(d.x_speed.values[i], d.y_p90.values[i])[0, 1] for i in (np.random.default_rng(SEED).integers(0, len(d), (B, len(d))))])
    rng = np.random.default_rng(SEED); xp = d.x_speed.values; yp = d.y_p90.values
    pp = (1 + sum(abs(np.corrcoef(rng.permutation(xp), yp)[0, 1]) >= abs(r) for _ in range(4000))) / 4001
    rel = np.sqrt(rel_x[g][0] * rel_y[g][1]); rows.append(dict(grp=g, n=len(d), r=r, lo=ci(b)[0], hi=ci(b)[1], perm_p=pp,
                                                        r_disattenuated=min(r / rel, 1.0), slope=np.polyfit(d.x_speed, d.y_p90, 1)[0],
                                                        sd_x=d.x_speed.std(), sd_y=d.y_p90.std()))
F2 = pd.DataFrame(rows)
order = np.argsort(F2.perm_p.values); m = len(F2); holm = np.empty(m); run = 0
for rank, i in enumerate(order):
    run = max(run, (m - rank) * F2.perm_p.values[i]); holm[i] = min(run, 1)
F2["p_holm"] = holm; F2.to_csv(TABLES / "F2_group_correlations.csv", index=False); print(F2.round(3))

# ---- F3 incremental value
def inc(df, pooled=True):
    d = df.dropna(subset=["forty", "combine_weight", "x_speed", "y_p90"]).copy()
    for c in ["x_speed", "y_p90", "forty", "combine_weight"]:
        d[c + "_z"] = zg(d, c) if pooled else (d[c] - d[c].mean()) / d[c].std(ddof=1)
    base = smf.ols("y_p90_z ~ forty_z + combine_weight_z + C(cls)" + (" + C(grp)" if pooled else ""), d).fit()
    full = smf.ols("y_p90_z ~ x_speed_z + forty_z + combine_weight_z + C(cls)" + (" + C(grp)" if pooled else ""), d).fit()
    return dict(n=len(d), r2_base=base.rsquared, r2_full=full.rsquared, d_r2=full.rsquared - base.rsquared,
                b_x=full.params["x_speed_z"], p_x=full.pvalues["x_speed_z"], b_forty=full.params["forty_z"], b_weight=full.params["combine_weight_z"])
f3 = {}
for name, df, pooled in [("pooled", D, True), ("OL", D[D.grp == "OL"], False), ("DL", D[D.grp == "DL"], False)]:
    o = inc(df, pooled); bsx = boot_strat(df.reset_index(drop=True), lambda z: inc(z, pooled)["b_x"]); bsd = boot_strat(df.reset_index(drop=True), lambda z: inc(z, pooled)["d_r2"])
    o["b_x_ci"] = ci(bsx); o["d_r2_ci"] = ci(bsd); f3[name] = o
ps = np.array([f3[k]["p_x"] for k in f3]); order = np.argsort(ps); h = {}; run = 0
for rank, i in enumerate(order): run = max(run, (len(ps) - rank) * ps[i]); h[list(f3)[i]] = min(run, 1)
for k in f3: f3[k]["p_holm"] = h[k]
res["F3"] = f3; print(json.dumps(f3, indent=1))

# ---- F4 trench contrast
def slope_diff(df):
    s = lambda g: np.polyfit(df[df.grp == g].x_speed, df[df.grp == g].y_p90, 1)[0]
    return s("DL") - s("OL")
tr = D[D.grp.isin(["OL", "DL"])].reset_index(drop=True)
res["F4"] = dict(slope_DL=float(np.polyfit(tr[tr.grp == "DL"].x_speed, tr[tr.grp == "DL"].y_p90, 1)[0]),
                 slope_OL=float(np.polyfit(tr[tr.grp == "OL"].x_speed, tr[tr.grp == "OL"].y_p90, 1)[0]),
                 diff=float(slope_diff(tr)), ci=ci(boot_strat(tr, slope_diff)))
print("F4", res["F4"])

# ---- F5 acceleration (gated)
f5 = {}
for g in ("DL", "OL"):
    gate_ok = rel_ya[g][1] >= 0.60 and rel_xa[g][0] >= 0.5
    d = D[D.grp == g].dropna(subset=["x_accel", "ya_p90"])
    if not gate_ok:
        f5[g] = dict(gate="failed", rel_y=rel_ya[g][1], rel_x=rel_xa[g][0]); continue
    r = np.corrcoef(d.x_accel, d.ya_p90)[0, 1]; rng = np.random.default_rng(SEED)
    b = [np.corrcoef(d.x_accel.values[i], d.ya_p90.values[i])[0, 1] for i in rng.integers(0, len(d), (B, len(d)))]
    pp = (1 + sum(abs(np.corrcoef(rng.permutation(d.x_accel.values), d.ya_p90.values)[0, 1]) >= abs(r) for _ in range(4000))) / 4001
    f5[g] = dict(gate="passed", n=len(d), r=float(r), ci=ci(np.array(b)), perm_p=float(pp), rel_y=rel_ya[g][1], rel_x=rel_xa[g][0])
tested = [g for g in f5 if f5[g]["gate"] == "passed"]
for i, g in enumerate(sorted(tested, key=lambda g: f5[g]["perm_p"])):
    f5[g]["p_holm"] = min(1, f5[g]["perm_p"] * (len(tested) - i))
res["F5"] = f5; print("F5", json.dumps(f5, indent=1))

# ---- utilization (descriptive)
D["util"] = D.y_p90 / D.x_speed
u = []
for g, d in D.groupby("grp"):
    b = [np.median(d.util.values[i]) for i in np.random.default_rng(SEED).integers(0, len(d), (B, len(d)))]
    u.append(dict(grp=g, n=len(d), median_util=float(d.util.median()), lo=ci(np.array(b))[0], hi=ci(np.array(b))[1],
                  combine_peak=float(d.x_speed.mean()), game_p90=float(d.y_p90.mean()), game_top5=float(d.y_top5.mean())))
U = pd.DataFrame(u); U.to_csv(TABLES / "U_utilization.csv", index=False); print(U.round(3))
def util_diff(df): return df[df.grp == "DL"].util.median() - df[df.grp == "OL"].util.median()
tr = D[D.grp.isin(["OL", "DL"])].reset_index(drop=True)
res["util_diff_DL_minus_OL"] = dict(diff=float(util_diff(tr)), ci=ci(boot_strat(tr, util_diff)))
print(res["util_diff_DL_minus_OL"])

# ---- sensitivities for P1
sens = {}
sens["top5"] = (pooled_r(D, y="y_top5"), ci(boot_strat(D, lambda z: pooled_r(z, y="y_top5"))))
nt = D[D.grp != "TE"].reset_index(drop=True); sens["excl_TE"] = (pooled_r(nt), ci(boot_strat(nt, pooled_r)))
big = D[D.n_plays >= 150].reset_index(drop=True); sens["plays_150"] = (pooled_r(big), ci(boot_strat(big, pooled_r)), len(big))
sens["spearman"] = (pooled_r(D, method="spearman"), ci(boot_strat(D, lambda z: pooled_r(z, method="spearman"))))
def partial(df, ctrl):
    zx, zy = zg(df, "x_speed"), zg(df, "y_p90"); d = df.assign(zx=zx, zy=zy)
    rx = smf.ols(f"zx ~ {ctrl}", d).fit().resid; ry = smf.ols(f"zy ~ {ctrl}", d).fit().resid
    return np.corrcoef(rx, ry)[0, 1]
sens["control_log_pick"] = (partial(D, "lpick"), ci(boot_strat(D, lambda z: partial(z, "lpick"))))
tt = D.dropna(subset=["team"]).reset_index(drop=True)
sens["control_team"] = (partial(tt, "C(team)"), ci(boot_strat(tt, lambda z: partial(z, "C(team)"))))
res["sensitivity_P1"] = {k: [float(v[0]), v[1]] + ([int(v[2])] if len(v) > 2 else []) for k, v in sens.items()}
print(json.dumps(res["sensitivity_P1"], indent=1))

json.dump(res, open(TABLES / "leads_results.json", "w"), indent=1, default=float)
D[["nfl_id", "display_name", "grp", "nfl_position", "cls", "n_plays", "x_speed", "x_accel", "y_p90", "y_top5", "ya_p90", "combine_weight", "forty", "pick"]].to_csv(OUT / "player_table.csv", index=False)
