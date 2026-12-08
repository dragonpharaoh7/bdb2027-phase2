"""Stress tests of the primary link with reliability-aware and class/team-aware estimators.
All secondary; run after the primary was frozen and reported."""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy import optimize, stats
from common import *
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
R = {}
f = load_snaps(); f["xp"] = fit_expected(f).predict(f); f["oe"] = f.y - f.xp
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); S = pd.read_parquet(OUT / "wave_subreps.parquet")
P = pd.read_parquet(OUT / "poe_player_final.parquet")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id")
S = S.join(pl, on="nfl_id"); S["push_c"] = S.push - S.groupby("pos").push.transform("mean")
S["push_cc"] = S.push - S.groupby(["pos", "draft_year"]).push.transform("mean")
# --- 1. the one-lineman discrepancy: Simpkins (99 snaps in repo, 100+ in the notebook) ---
SIMP = 58987
D = P.join(W.drop(columns=["pos"]), how="left"); q = D[D.n_sub >= 2].dropna(subset=["push_c"])
R["simpkins_in_repo_sample"] = bool(SIMP in P.index)
k2 = f[f.nfl_id.isin(set(P.index) | {SIMP})]
poe2 = k2.groupby("nfl_id").oe.mean()
meta = S.groupby("nfl_id").agg(n_sub=("push", "size"), pos=("pos", "first"))
w2 = W.loc[[SIMP]] if SIMP in W.index else None
R["simpkins_wave"] = None if w2 is None else dict(n_sub=int(w2.n_sub.iloc[0]), push_c=float(w2.push_c.iloc[0]), poe_raw=float(poe2[SIMP]),
        snaps=int((f.nfl_id == SIMP).sum()), position=w2.pos.iloc[0] if "pos" in w2 else None)
print("simpkins", R["simpkins_wave"])
# --- 2. errors-in-variables (heteroscedastic latent bivariate normal, profile likelihood over rho) ---
def eiv(df, xcol, ycol, sx2, sy2, grid=np.linspace(-0.95, 0.95, 191)):
    x, y = df[xcol].to_numpy(), df[ycol].to_numpy(); a, b = np.asarray(sx2), np.asarray(sy2)
    def nll(par, rho):
        mx, my, lsx, lsy = par; sx, sy = np.exp(lsx), np.exp(lsy)
        v1, v2, c = sx**2 + a, sy**2 + b, rho * sx * sy
        det = v1 * v2 - c**2; dx, dy = x - mx, y - my
        q_ = (v2 * dx**2 - 2 * c * dx * dy + v1 * dy**2) / det
        return 0.5 * np.sum(np.log(det) + q_)
    prof = []
    for rho in grid:
        r_ = optimize.minimize(nll, [x.mean(), y.mean(), np.log(x.std() + 1e-3), np.log(y.std() + 1e-3)], args=(rho,), method="Nelder-Mead", options=dict(maxiter=2000, xatol=1e-5, fatol=1e-7))
        prof.append(r_.fun)
    prof = np.array(prof); i = int(np.argmin(prof)); ll = -(prof - prof.min())
    ok = grid[2 * (prof - prof.min()) <= 3.84]
    post = np.exp(ll); post /= post.sum(); cdf = np.cumsum(post)
    return dict(rho_mle=float(grid[i]), prof_lo=float(ok.min()), prof_hi=float(ok.max()),
                post_median=float(grid[np.searchsorted(cdf, .5)]), post_lo=float(grid[np.searchsorted(cdf, .025)]), post_hi=float(grid[np.searchsorted(cdf, .975)]),
                p_rho_neg=float(post[grid < 0].sum()))
# measurement-error variances
sub_within = (S.push - S.groupby("nfl_id").push.transform("mean")).pow(2).sum() / (len(S) - S.nfl_id.nunique())
q = q.copy(); q["sx2"] = sub_within / q.n_sub
snapvar = f.groupby("nfl_id").oe.var(); q["sy2"] = (snapvar / q.snaps).reindex(q.index)
q["poe_raw"] = q.poe
R["eiv_position_centered"] = eiv(q, "push_c", "poe_raw", q.sx2, q.sy2)
# class-centered both sides, as a labeled post hoc version
qq = q.copy(); qq["push_cc"] = qq.push_c - qq.groupby("draft_year").push_c.transform("mean"); qq["poe_cc"] = qq.poe_raw - qq.groupby("draft_year").poe_raw.transform("mean")
sub_within_cc = (S.push_cc - S.groupby("nfl_id").push_cc.transform("mean")).pow(2).sum() / (len(S) - S.nfl_id.nunique())
qq["sx2"] = sub_within_cc / qq.n_sub
R["eiv_class_centered_posthoc"] = eiv(qq, "push_cc", "poe_cc", qq.sx2, qq.sy2)
R["naive_r"] = float(np.corrcoef(q.push_c, q.poe_raw)[0, 1]); R["n"] = len(q)
print(json.dumps({k: v for k, v in R.items()}, indent=1))
# --- 3. class- and team-aware regressions ---
q["team"] = q.team.str.split(",").str[-1]; q["push"] = q.push_c
out = {}
m1 = smf.ols("poe_shrunk ~ push + C(position) + C(draft_year) + weight", q).fit(cov_type="cluster", cov_kwds={"groups": q.team})
out["ols_class_pos_weight_team_cluster"] = dict(coef_pp_per_unit=float(m1.params["push"] * 100), p=float(m1.pvalues["push"]), ci=[float(v * 100) for v in m1.conf_int().loc["push"]])
m2 = smf.mixedlm("poe_shrunk ~ push + C(position) + C(draft_year)", q, groups=q.team).fit(reml=True)
out["mixed_team_intercept"] = dict(coef_pp_per_unit=float(m2.params["push"] * 100), p=float(m2.pvalues["push"]), team_var_share=float(m2.cov_re.iloc[0, 0] / (m2.cov_re.iloc[0, 0] + m2.scale)))
m0 = smf.ols("poe_shrunk ~ push", q).fit(); out["ols_plain_pp_per_unit"] = float(m0.params["push"] * 100)
# cluster bootstrap by team
teams = q.team.unique(); bs = []
for _ in range(3000):
    tt = rng.choice(teams, len(teams)); d_ = pd.concat([q[q.team == t] for t in tt])
    if d_.push.std() > 0: bs.append(np.corrcoef(d_.push, d_.poe_shrunk)[0, 1])
out["team_cluster_bootstrap_r"] = dict(r=float(np.corrcoef(q.push, q.poe_shrunk)[0, 1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), teams=len(teams))
R["regressions"] = out; print(json.dumps(out, indent=1))
# --- 4. subrep-level push-off shrunk by empirical Bayes (player random intercept), then correlate ---
g = S.groupby("nfl_id").push_c.agg(["mean", "size"]); tau2 = max(g["mean"].var() - sub_within / g["size"].mean(), 1e-6)
wt = tau2 / (tau2 + sub_within / g["size"]); g["push_eb"] = g["mean"].mean() + wt * (g["mean"] - g["mean"].mean())
z = P[["poe_shrunk"]].join(g["push_eb"], how="inner").join(W.n_sub); z = z[z.n_sub >= 2]
R["eb_push_vs_shrunk_poe"] = dict(n=len(z), r=float(np.corrcoef(z.push_eb, z.poe_shrunk)[0, 1]), tau_push=float(np.sqrt(tau2)), mean_weight=float(wt.mean()))
print(R["eb_push_vs_shrunk_poe"])
json.dump(R, open(TABLES / "F_estimators.json", "w"), indent=1, default=float)
