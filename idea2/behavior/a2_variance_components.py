"""Crossed random effects (player, team-season) per feature, one process per feature. Amendment 1."""
import sys, warnings, json
from multiprocessing import Pool
from common_b import *
warnings.filterwarnings("ignore")
def one(c):
    d = pd.read_parquet(BOUT / "snap_features.parquet")
    n = d.groupby("nfl_id").size(); d = d[d.nfl_id.isin(n[n >= MIN_PLAYS].index)].copy()
    d["ts"] = d.team_abbr.astype(str) + d.season.astype(str); d["one"] = 1
    x = d.dropna(subset=[c + "_r"]).copy(); x["y"] = x[c + "_r"] / x[c + "_r"].std()
    m = smf.mixedlm("y ~ 1", x, groups="one", vc_formula={"player": "0+C(nfl_id)", "ts": "0+C(ts)"}).fit(reml=True, method=["lbfgs"])
    vc = dict(zip(m.model.exog_vc.names, np.asarray(m.vcomp)))
    return dict(feature=c, var_player=float(vc["player"]), var_teamseason=float(vc["ts"]), var_resid=float(m.scale),
                player_share_of_between=float(vc["player"] / (vc["player"] + vc["ts"])), converged=bool(m.converged))
if __name__ == "__main__":
    with Pool(min(8, len(SINGLE) + 1)) as p: rows = p.map(one, SINGLE + ["depth_1p5"])
    T = pd.DataFrame(rows); T.to_csv(BTAB / "B1b_variance_components.csv", index=False); print(T.round(3).to_string())
