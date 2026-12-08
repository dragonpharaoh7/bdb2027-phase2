"""E4: split-half by game reliability of near-unpenalized player effects, per outcome (200 splits, Spearman-Brown), players 100+ snaps."""
import json
from oc_common import *
from joblib import Parallel, delayed
f = build(); X, names = design(f)
vc = {r["o"]: r["tau"] for r in json.load(open(OT / "A_context.json"))["variance_components"] if len(r["groups"]) == 3}
cnt = f.groupby("nfl_id").size(); keep = set(cnt[cnt >= 100].index)
games = f.game_id.unique()
def one(seed, o):
    rng = np.random.default_rng(seed)
    # random half of games per player
    ug = f[["nfl_id", "game_id"]].drop_duplicates(); ug["h"] = rng.integers(0, 2, len(ug))
    h = f[["nfl_id", "game_id"]].merge(ug, on=["nfl_id", "game_id"], how="left").h.values
    out = []
    for k in (0, 1):
        idx = np.where(h == k)[0]; d = f.iloc[idx].reset_index(drop=True)
        m = GLMM(X[idx], d[o], d, G3, OUTCOMES[o], names)
        tau = np.array([1.0, vc[o][1], vc[o][2]]); m.fit(tau, vc_sigma[o]); out.append(m.re("nfl_id").u)
    a, b = out; ids = [i for i in a.index if i in b.index and i in keep]
    r = np.corrcoef(a[ids], b[ids])[0, 1]; return spearman_brown(r)
vc_sigma = {r["o"]: r["sigma"] for r in json.load(open(OT / "A_context.json"))["variance_components"] if len(r["groups"]) == 3}
res = {}
for o in OUTCOMES:
    v = Parallel(n_jobs=4)(delayed(one)(s, o) for s in range(200))
    res[o] = dict(mean=float(np.mean(v)), lo=float(np.quantile(v, .025)), hi=float(np.quantile(v, .975)))
    print(o, res[o], flush=True)
json.dump(res, open(OT / "E_reliability.json", "w"), indent=1)
