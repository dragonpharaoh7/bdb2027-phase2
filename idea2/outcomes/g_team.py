"""E7: team-season (unit proxy). Offense team-season effect from a model WITHOUT player effects vs snap-weighted athleticism of the linked linemen on the field."""
import json
from scipy import stats
from oc_common import *
f, comp = add_composites(zscore_features(build())); X, names = design(f); R = {}
rng = np.random.default_rng(SEED)
for o in ["Y1_pressure", "Y3_fast"]:
    m = GLMM(X, f[o], f, ["off_ts", "def_ts"], "binary", names).optimize()
    u = m.re("off_ts")
    for c in ["z_ngs_athleticism_score", "z_pc_size", "z_pc_speed", "z_combine_weight"]:
        g = f.dropna(subset=[c]).groupby("off_ts").apply(lambda d: pd.Series({"x": d[c].mean(), "n": len(d)}))
        d = u.join(g, how="inner"); d = d[d.n >= 200]
        r, p = stats.pearsonr(d.x, d.u)
        perm = np.array([np.corrcoef(rng.permutation(d.x.values), d.u.values)[0, 1] for _ in range(5000)])
        R[f"{o}|{c}"] = dict(n_team_seasons=len(d), r=float(r), p_perm=float((np.abs(perm) >= abs(r)).mean()), tau_off_ts=float(m.tau[0]))
        print(o, c, R[f"{o}|{c}"], flush=True)
json.dump(R, open(OT / "G_team.json", "w"), indent=1)
