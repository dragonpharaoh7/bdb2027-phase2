"""Block A: validate pressure over expected (POE). Pre-specified in docs/oline-prespec.md.
Run from repo root: python idea2/phase3/a_validate_poe.py
"""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.model_selection import GroupKFold
from common import *
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
R = {}  # key numbers for the write-up

f = load_snaps()
R["n_snaps"] = len(f); R["n_players_all"] = int(f.nfl_id.nunique()); R["pressure_rate"] = float(f.y.mean())
cnt = f.groupby("nfl_id").size()
k_ids = cnt[cnt >= MIN_PLAYS].index
R["n_players_100"] = len(k_ids)

# ---------- 1. calibration (grouped CV) ----------
m_full = fit_expected(f); f["xp"] = m_full.predict(f)
cv = np.zeros(len(f)); cv_lin = np.zeros(len(f))
lin_form = "y ~ dropback_duration + rush + nfl_position + combine_weight"
for tr, te in GroupKFold(5).split(f, groups=f.nfl_id):
    cv[te] = fit_expected(f.iloc[tr]).predict(f.iloc[te])
    cv_lin[te] = fit_expected(f.iloc[tr], lin_form).predict(f.iloc[te])
f["xp_cv"] = cv
for name, p in [("spline", cv), ("linear", cv_lin)]:
    R[f"cv_{name}"] = dict(auc=roc_auc_score(f.y, p), logloss=logloss(f.y, p), brier=brier_score_loss(f.y, p))
R["null_logloss"] = logloss(f.y, np.full(len(f), f.y.mean()))
f["dec"] = pd.qcut(cv, 10, labels=False, duplicates="drop")
cal = f.groupby("dec").agg(predicted=("xp_cv", "mean"), observed=("y", "mean"), snaps=("y", "size"))
cal["gap_pts"] = (cal.observed - cal.predicted) * 100
cal.round(4).to_csv(TABLES / "A1_calibration.csv")
R["max_abs_calib_gap_pts"] = float(cal.gap_pts.abs().max())
f["dec_lin"] = pd.qcut(cv_lin, 10, labels=False, duplicates="drop")
cl = f.assign(p=cv_lin).groupby("dec_lin").agg(predicted=("p", "mean"), observed=("y", "mean"))
R["max_abs_calib_gap_pts_linear"] = float(((cl.observed - cl.predicted) * 100).abs().max())
print("A1", R["cv_spline"], "max gap", R["max_abs_calib_gap_pts"], "linear", R["cv_linear"], R["max_abs_calib_gap_pts_linear"])

# ---------- 2. POE and shrinkage ----------
f["oe"] = f.y - f.xp
f["oe_cv"] = f.y - f.xp_cv
k = f[f.nfl_id.isin(k_ids)]
def eb(df, col):
    v = df.groupby("nfl_id")[col].agg(["mean", "var", "size"])
    # snap-level variance: player's own when it has 10+ snaps, else the pooled variance
    se2 = np.where(v["size"] >= 10, v["var"].fillna(df[col].var()), df[col].var()) / v["size"]
    se2 = pd.Series(se2, index=v.index)
    tot = v["mean"].var(); tau2 = max(tot - se2.mean(), 1e-9)
    w = tau2 / (tau2 + se2); mu = v["mean"].mean()
    out = pd.DataFrame({"raw": v["mean"], "shrunk": mu + w * (v["mean"] - mu),
                        "post_sd": np.sqrt(tau2 * se2 / (tau2 + se2)), "snaps": v["size"], "w": w})
    return out, tau2 / tot
P, between_share = eb(k, "oe")
R["poe_between_share"] = float(between_share); R["poe_mean_shrink_w"] = float(P.w.mean())
R["poe_sd_raw"] = float(P.raw.std()); R["poe_sd_shrunk"] = float(P.shrunk.std())
R["poe_min_w"] = float(P.w.min())
# alternative shrinkage: logit with player random intercept, penalised ridge on offset(logit xp)
from scipy.special import logit, expit
from scipy.optimize import minimize_scalar
def ridge_offset(df, lam):
    """Player intercepts with ridge penalty lam on logit(xp) offset; returns player effects (log-odds)."""
    eff = {}
    off = logit(np.clip(df.xp.values, 1e-6, 1-1e-6))
    for pid, idx in df.groupby("nfl_id").indices.items():
        y_, o_ = df.y.values[idx], off[idx]
        r = sm.GLM(y_, np.ones((len(y_), 1)), family=sm.families.Binomial(), offset=o_)
        # penalised 1-parameter fit by Newton
        b = 0.0
        for _ in range(30):
            p_ = expit(o_ + b); g = (y_ - p_).sum() - lam * b; h = (p_ * (1 - p_)).sum() + lam
            b += g / h
        eff[pid] = b
    return pd.Series(eff)
# pick lam by matching the EB shrink: lam = 1/tau2_logit; estimate tau2_logit from unpenalised effects
raw_eff = ridge_offset(k, 0.0)
tau2_l = max(raw_eff.var() - (1 / (k.groupby("nfl_id").apply(lambda d: (d.xp * (1 - d.xp)).sum()))).mean(), 1e-6)
glm_eff = ridge_offset(k, 1 / tau2_l)
P["glm_effect"] = glm_eff
R["glmm_tau_logit"] = float(np.sqrt(tau2_l))
R["corr_eb_vs_glmm"] = float(P.shrunk.corr(P.glm_effect))
low = P[P.snaps < P.snaps.quantile(.25)]
R["low_play_raw_sd"] = float(low.raw.std()); R["low_play_shrunk_sd"] = float(low.shrunk.std())
print("A2 between share", between_share, "mean w", P.w.mean(), "EB vs GLMM r", R["corr_eb_vs_glmm"])

# ---------- 3. reliability ----------
games = f.game_id.unique()
def half_split(df, rs):
    gh = dict(zip(games, rs.random(len(games)) < .5))
    return df.game_id.map(gh).values
rel = {"y": [], "oe": []}
for _ in range(200):
    h = half_split(k, rng)
    a = k[h].groupby("nfl_id")[["y", "oe"]].mean(); b = k[~h].groupby("nfl_id")[["y", "oe"]].mean()
    a, b = a.align(b, join="inner", axis=0)
    for c in rel: rel[c].append(spearman_brown(np.corrcoef(a[c], b[c])[0, 1]))
R["rel_split_half_game"] = {c: dict(mean=float(np.mean(v)), lo=float(np.percentile(v, 2.5)), hi=float(np.percentile(v, 97.5))) for c, v in rel.items()}
# situation-adjusted raw rate vs POE across seasons
ps = k.groupby(["nfl_id", "season"]).filter(lambda g: len(g) >= 50).groupby(["nfl_id", "season"])[["y", "oe"]].mean().unstack()
R["rel_season"] = {}
for a, b in [(2023, 2024), (2024, 2025)]:
    for c in ["y", "oe"]:
        q = ps[c][[a, b]].dropna()
        R["rel_season"][f"{c}_{a}_{b}"] = dict(n=len(q), r=float(q.corr().iloc[0, 1]))
print("A3", R["rel_split_half_game"], R["rel_season"])

# ---------- 4. better than baseline ----------
def zs(s): return (s - s.mean()) / s.std()
def run_split(rs):
    h = half_split(k, rs)
    A, B = k[h], k[~h]
    sa = {}
    ra = A.groupby("nfl_id").agg(rate=("y", "mean"), poe=("oe_cv", "mean"))
    eba, _ = eb(A.assign(oe_cv2=A.oe_cv), "oe_cv2")
    ra["poe_shr"] = eba["shrunk"]
    common = ra.index.intersection(B.nfl_id.unique())
    ra = ra.loc[common].apply(zs); Bc = B[B.nfl_id.isin(common)].copy()
    for c in ra: Bc[c] = Bc.nfl_id.map(ra[c])
    off = logit(np.clip(Bc.xp_cv.values, 1e-6, 1-1e-6)); y = Bc.y.values
    out = {m: np.zeros(len(Bc)) for m in ["base", "rate", "poe", "poe_shr"]}
    pid = Bc.nfl_id.values
    for tr, te in GroupKFold(5).split(Bc, groups=pid):
        for m, cols in [("base", []), ("rate", ["rate"]), ("poe", ["poe"]), ("poe_shr", ["poe_shr"])]:
            X = np.column_stack([np.ones(len(Bc))] + [Bc[c].values for c in cols])
            g = sm.GLM(y[tr], X[tr], family=sm.families.Binomial(), offset=off[tr]).fit()
            out[m][te] = expit(off[te] + X[te] @ g.params)
    return {m: logloss(y, p) for m, p in out.items()}
rows = [run_split(np.random.default_rng(SEED + i)) for i in range(200)]
S = pd.DataFrame(rows); S.to_csv(TABLES / "A4_heldout_logloss_by_split.csv", index=False)
d = pd.DataFrame({"rate_vs_base": S.base - S.rate, "poe_vs_base": S.base - S.poe, "poe_shr_vs_base": S.base - S.poe_shr,
                  "poe_vs_rate": S.rate - S.poe, "poe_shr_vs_rate": S.rate - S.poe_shr})
R["A4"] = {c: dict(mean=float(d[c].mean()), lo=float(np.percentile(d[c], 2.5)), hi=float(np.percentile(d[c], 97.5)),
                   share_positive=float((d[c] > 0).mean())) for c in d}
R["A4"]["mean_logloss"] = S.mean().to_dict()
print("A4", json.dumps(R["A4"], indent=1))

# ---------- 5. convergent ----------
g = f.dropna(subset=["peak_pressure_probability_allowed"]).copy()
mm = sm.OLS.from_formula("peak_pressure_probability_allowed ~ bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight", g).fit()
g["ppoe"] = g.peak_pressure_probability_allowed - mm.fittedvalues
gk = g[g.nfl_id.isin(k_ids)]
pp_ = gk.groupby("nfl_id").ppoe.mean()
P["ppoe"] = pp_
R["convergent_r"] = float(P.raw.corr(P.ppoe)); R["convergent_spearman"] = float(P.raw.corr(P.ppoe, method="spearman"))
rr = []
for _ in range(200):
    h = half_split(gk, rng)
    a = gk[h].groupby("nfl_id").ppoe.mean(); b = gk[~h].groupby("nfl_id").ppoe.mean(); a, b = a.align(b, join="inner")
    rr.append(spearman_brown(np.corrcoef(a, b)[0, 1]))
R["ppoe_reliability"] = float(np.mean(rr))
print("A5", R["convergent_r"], R["ppoe_reliability"])

# ---------- 6. face validity ----------
nm = names().set_index("nfl_id")
meta = k.groupby("nfl_id").agg(position=("nfl_position", "first"), weight=("combine_weight", "first"),
                               pressure_rate=("y", "mean"), team=("team_abbr", lambda s: ",".join(sorted(set(s)))))
P = P.join(meta).join(nm)
P = P.rename(columns={"raw": "poe", "shrunk": "poe_shrunk"})
P.to_parquet(OUT / "poe_player_final.parquet")
cols = ["display_name", "position", "snaps", "pressure_rate", "poe", "poe_shrunk", "post_sd"]
top = P.sort_values("poe_shrunk").head(10)[cols]; bot = P.sort_values("poe_shrunk").tail(10)[cols]
top.round(4).to_csv(TABLES / "A6_best10.csv"); bot.round(4).to_csv(TABLES / "A6_worst10.csv")
print(top.round(3)); print(bot.round(3))
# team share of variance in shrunk POE
tm = P.assign(t=P.team.str.split(",").str[-1])
grp = tm.groupby("t").poe_shrunk
ssb = (grp.transform("mean") - tm.poe_shrunk.mean()).pow(2).sum(); sst = (tm.poe_shrunk - tm.poe_shrunk.mean()).pow(2).sum()
R["team_share_var"] = float(ssb / sst); R["n_teams"] = int(tm.t.nunique())
nperm = [ (lambda s: (tm.assign(t=s).groupby("t").poe_shrunk.transform("mean") - tm.poe_shrunk.mean()).pow(2).sum()/sst)(rng.permutation(tm.t.values)) for _ in range(2000)]
R["team_share_var_null_mean"] = float(np.mean(nperm)); R["team_share_p"] = float((np.array(nperm) >= ssb/sst).mean())
print("team", R["team_share_var"], R["team_share_var_null_mean"], R["team_share_p"])

json.dump(R, open(TABLES / "A_results.json", "w"), indent=1, default=float)

# ---------- figures ----------
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "font.size": 11, "axes.titlesize": 12.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.titlecolor": INK})
SRC = "Source: NFL Big Data Bowl 2027, regular-season OL pass-block snaps, 2023 to 2025."
# Fig 1 calibration
fig, ax = plt.subplots(figsize=(6.4, 5))
ax.plot([0, cal.predicted.max()*100*1.05], [0, cal.predicted.max()*100*1.05], color=MUTED, lw=1, ls="--")
ax.scatter(cal.predicted*100, cal.observed*100, color=IU_RED, s=45, zorder=3)
ax.text(cal.predicted.max()*100*0.55, cal.predicted.max()*100*0.5, "perfect calibration", color=MUTED, rotation=33, fontsize=9)
ax.set_xlabel("Predicted pressure rate, held-out players (%)"); ax.set_ylabel("Observed pressure rate (%)")
ax.set_title(f"Expected pressure is calibrated to within {R['max_abs_calib_gap_pts']:.1f} point", loc="left")
fig.text(0.01, 0.01, f"AUC {R['cv_spline']['auc']:.3f} on held-out players. " + SRC, fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(FIG / "fig1_calibration.png", dpi=200); plt.close()
# Fig 2 raw vs shrunk
fig, ax = plt.subplots(figsize=(6.4, 5))
ax.plot([-.06, .08], [-.06, .08], color=MUTED, lw=1, ls="--")
sc = ax.scatter(P.poe*100, P.poe_shrunk*100, c=np.where(P.snaps < P.snaps.quantile(.25), IU_RED, "#A9B2BA"), s=40, zorder=3)
ax.set_xlabel("Raw POE (percentage points)"); ax.set_ylabel("Shrunk POE (percentage points)")
ax.text(P.poe.max()*100*0.55, -3.7 if False else P.poe_shrunk.min()*100, "", fontsize=8)
ax.set_title("Shrinkage pulls low-snap linemen toward average", loc="left")
ax.text(.02, .96, "crimson: lowest quarter of snap counts", transform=ax.transAxes, color=IU_RED, fontsize=9, va="top")
fig.text(0.01, 0.01, SRC, fontsize=7, color=MUTED); fig.tight_layout(rect=(0, .03, 1, 1))
fig.savefig(FIG / "fig2_shrinkage.png", dpi=200); plt.close()
# Fig 3 leaderboard
L = P.sort_values("poe_shrunk"); sel = pd.concat([L.head(10), L.tail(10)])
fig, ax = plt.subplots(figsize=(9, 6.2))
for i, (nfl_id, r) in enumerate(sel.iterrows()):
    c = IU_RED if i >= 10 else INK
    ax.plot([(r.poe_shrunk-1.96*r.post_sd)*100, (r.poe_shrunk+1.96*r.post_sd)*100], [i, i], color=c, lw=2, alpha=.5)
    ax.plot(r.poe_shrunk*100, i, "o", color=c, ms=7)
ax.set_yticks(range(20), [f"{r.display_name} ({r.position}, {int(r.snaps)})" for _, r in sel.iterrows()], fontsize=8.5)
ax.axvline(0, color=MUTED, lw=1); ax.text(0.05, 19.7, "league average", color=MUTED, fontsize=8)
ax.set_xlabel("Shrunk pressure over expected (percentage points), 95% interval")
ax.set_title("Most interval bars are wide: ranks are tendencies, not certainties", loc="left")
fig.text(0.01, 0.01, "Crimson: most pressure above expected. Dark: least. Position and snaps in parentheses.\n" + SRC, fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(FIG / "fig3_leaderboard.png", dpi=200); plt.close()
print("done")
