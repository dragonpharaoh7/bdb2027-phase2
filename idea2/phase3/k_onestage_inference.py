"""Round 3 follow-up to R3-E: honest inference for the one-stage logistic.
The VB posterior SDs are mean-field and too narrow (they imply the predictor explains most of the between-player variance),
so use a player-level permutation test (shuffle the predictor across players within position x class) and a player-cluster bootstrap."""
import json, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
from joblib import Parallel, delayed
from patsy import dmatrix
from common import *
warnings.filterwarnings("ignore")
f = load_snaps(); cnt = f.groupby("nfl_id").size()
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); M = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
pos = f.groupby("nfl_id").nfl_position.first()
arm = pd.DataFrame({"a": cr.arm_length.reindex(pos.index), "p": pos}); arm["c"] = arm.a - arm.groupby("p").a.transform("mean")
preds = {"wave push-off": W[W.n_sub >= 2].push_c, "mirror push-off": M[M.n_sub >= 2].push_c, "arm length": arm.c}
RHS = "bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight + C(draft_year)"
R = {}
def fit(X, y, zcol):
    m = sm.GLM(y, X, family=sm.families.Binomial()).fit(); return m.params[-1]
for name, s in preds.items():
    z = ((s - s.mean()) / s.std()).dropna()
    d = f[f.nfl_id.isin(z.index) & f.nfl_id.map(cnt).ge(30)].copy(); d["draft_year"] = d.nfl_id.map(pl.draft_year)
    X0 = np.asarray(dmatrix(RHS, d)); y = d.y.to_numpy(); ids = d.nfl_id.to_numpy()
    pid = pd.Series(z).reindex(d.nfl_id.unique()); pi = d.groupby("nfl_id").agg(p=("nfl_position", "first"), c=("draft_year", "first")); pi["z"] = pid
    def with_z(zmap): return np.column_stack([X0, d.nfl_id.map(zmap).to_numpy()])
    obs = fit(with_z(pi.z.to_dict()), y, None)
    def perm(seed):
        r = np.random.default_rng(seed); zz = pi.z.copy()
        for _, g in pi.groupby(["p", "c"]): zz.loc[g.index] = r.permutation(g.z.values)
        return fit(with_z(zz.to_dict()), y, None)
    P_ = np.array(Parallel(n_jobs=4)(delayed(perm)(i) for i in range(400)))
    idx = {k: np.flatnonzero(ids == k) for k in pi.index}
    def boot(seed):
        r = np.random.default_rng(seed); pick = r.choice(pi.index.to_numpy(), len(pi))
        rows = np.concatenate([idx[k] for k in pick]); Xb = with_z(pi.z.to_dict())[rows]
        return fit(Xb, y[rows], None)
    B_ = np.array(Parallel(n_jobs=4)(delayed(boot)(1000 + i) for i in range(300)))
    R[name] = dict(players=len(pi), snaps=len(d), coef_per_sd=float(obs), p_perm=float((np.sum(np.abs(P_) >= abs(obs)) + 1) / (len(P_) + 1)),
                   boot_ci=[float(np.percentile(B_, 2.5)), float(np.percentile(B_, 97.5))], pp_per_sd=float(obs * 0.087 * 0.913 * 100))
    print(name, json.dumps(R[name]))
json.dump(R, open(TABLES / "K_onestage_inference.json", "w"), indent=1)
