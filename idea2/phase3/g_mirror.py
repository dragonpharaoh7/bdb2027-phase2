"""Secondary (prespec: 'mirror drill'): the same subrep push-off on the mirror drill. Reliability, class shift, link."""
import json, numpy as np, pandas as pd, statsmodels.formula.api as smf, warnings
from scipy import stats
from common import *
warnings.filterwarnings("ignore"); rng = np.random.default_rng(SEED)
S = pd.read_parquet(OUT / "wave_subreps_mirror.parquet"); W = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id"); S = S.join(pl, on="nfl_id")
R = {"class_means": S.groupby("draft_year")[["push", "entry", "brake"]].mean().round(2).to_dict("index")}
S["push_cc"] = S.push - S.groupby(["pos", "draft_year"]).push.transform("mean")
a, b = [], []
for _, g in S.groupby("nfl_id"):
    g = g.sort_values("t_trough")
    if len(g) < 2: continue
    h = len(g) // 2; a.append(g.iloc[:h].push_cc.mean()); b.append(g.iloc[len(g) - h:].push_cc.mean())
r = np.corrcoef(a, b)[0, 1]; R["rel_push_class_centered"] = dict(n=len(a), rel=float(spearman_brown(r)))
P = pd.read_parquet(OUT / "poe_player_final.parquet"); D = P.join(W.drop(columns=["pos"]), how="left"); q = D[D.n_sub >= 2].dropna(subset=["push_c"]).copy()
x, y = q.push_c.to_numpy(), q.poe_shrunk.to_numpy(); rr = np.corrcoef(x, y)[0, 1]
bs = [np.corrcoef(x[i], y[i])[0, 1] for i in (rng.choice(len(q), len(q)) for _ in range(5000))]
pv = (sum(abs(np.corrcoef(x, rng.permutation(y))[0, 1]) >= abs(rr) for _ in range(10000)) + 1) / 10001
R["link_position_centered"] = dict(n=len(q), r=float(rr), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), p_perm=float(pv))
q["push"] = q.push_c; m = smf.ols("poe_shrunk ~ push + C(position) + C(draft_year) + weight", q).fit()
R["link_class_FE"] = dict(coef_pp_per_unit=float(m.params["push"] * 100), p=float(m.pvalues["push"]), n=len(q))
# both drills in one model (same lineman, standardized)
Wv = pd.read_parquet(OUT / "wave_player_scores.parquet")
j = P.join(Wv.push_c.rename("wave"), how="inner").join(W.push_c.rename("mirror"), how="inner").dropna(); R["wave_vs_mirror_player_r"] = dict(n=len(j), r=float(j.wave.corr(j.mirror)))
print(json.dumps(R, indent=1)); json.dump(R, open(TABLES / "G_mirror.json", "w"), indent=1)
