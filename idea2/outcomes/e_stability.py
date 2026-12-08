"""E5: stability. Variance shares (player vs player-season), Combine coefficient by season / experience / excluding rookie season. Y1, Y3."""
import json
from oc_common import *
from joblib import Parallel, delayed
f, comp = add_composites(zscore_features(build())); f["ps"] = f.nfl_id.astype(str) + "_" + f.season.astype(str)
R = {}
def vcs(o):
    d = f; X, n = design(d); m = GLMM(X, d[o], d, ["nfl_id", "ps", "off_ts", "def_ts"], "binary", n).optimize()
    return o, dict(zip(["player", "player_season", "off_ts", "def_ts"], map(float, m.tau)))
R["variance_components_player_vs_season"] = dict(Parallel(n_jobs=2)(delayed(vcs)(o) for o in ["Y1_pressure", "Y3_fast"]))
print(R["variance_components_player_vs_season"], flush=True)
subs = {"all": f, **{f"season_{s}": f[f.season == s] for s in (2023, 2024, 2025)},
        **{f"exp_{e}": f[f.exp == e] for e in ("0", "1", "2")}, "drop_exp0": f[f.exp != "0"]}
def run(o, lab, c):
    d = subs[lab]
    ctx = CONTEXT
    for t in ("C(season)", "C(exp)"):
        if d[t[2:-1]].nunique() == 1: ctx = ctx.replace(" + " + t, "")
    try:
        r, _, _ = fit_one(d, o, [c], context=ctx)
        return dict(outcome=o, subset=lab, feature=c, n_players=r["n_players"], n_snaps=r["n_snaps"], **r[c])
    except Exception as e:
        return dict(outcome=o, subset=lab, feature=c, err=str(e))
jobs = [(o, l, c) for o in ["Y1_pressure", "Y3_fast"] for l in subs for c in ["z_ngs_athleticism_score", "z_pc_size", "z_pc_speed"]]
T = pd.DataFrame(Parallel(n_jobs=4)(delayed(run)(*j) for j in jobs))
T.round(4).to_csv(OT / "E_stability.csv", index=False); print(T.round(3).to_string())
json.dump(R, open(OT / "E_stability.json", "w"), indent=1)
