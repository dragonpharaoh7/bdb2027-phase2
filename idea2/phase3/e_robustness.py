"""Robustness of the primary link (labeled secondary; no new primary claim)."""
import json, numpy as np, pandas as pd
from scipy import stats
from common import *
D = pd.read_parquet(OUT / "link_table.parquet"); P = pd.read_parquet(OUT / "poe_player_final.parquet")
q = D[(D.n_sub >= 2)].dropna(subset=["push_c", "poe_shrunk"]).copy(); x, y = q.push_c.to_numpy(), q.poe_shrunk.to_numpy()
R = {"n": len(q), "r": float(np.corrcoef(x, y)[0, 1])}
loo = np.array([np.corrcoef(np.delete(x, i), np.delete(y, i))[0, 1] for i in range(len(q))])
R["loo_min"], R["loo_max"] = float(loo.min()), float(loo.max())
inf = q.assign(loo_r=loo).sort_values("loo_r").tail(3)[["display_name", "push_c", "poe_shrunk", "loo_r"]]
R["most_influential_when_removed"] = inf.round(3).to_dict("records")
zx, zy = (x - x.mean()) / x.std(), (y - y.mean()) / y.std(); keep = (np.abs(zx) < 2.5) & (np.abs(zy) < 2.5)
R["drop_abs_z_over_2.5"] = dict(removed=int((~keep).sum()), r=float(np.corrcoef(x[keep], y[keep])[0, 1]))
# minimum snaps
ms = {}
for m in [100, 200, 300, 500]:
    s = q[q.snaps >= m]; ms[m] = dict(n=len(s), r=float(np.corrcoef(s.push_c, s.poe_shrunk)[0, 1]))
R["min_snaps"] = ms
# minimum reversals
mr = {}
for m in [2, 3, 4]:
    s = q[q.n_sub >= m]; mr[m] = dict(n=len(s), r=float(np.corrcoef(s.push_c, s.poe_shrunk)[0, 1]))
R["min_reversals"] = mr
# team-demeaned POE (within-team deviation, last team listed): removes the team level shared by teammates
q["team"] = q.team.str.split(",").str[-1]
tc = q.groupby("team").size(); qt = q[q.team.isin(tc[tc >= 2].index)].copy()
qt["poe_t"] = qt.poe_shrunk - qt.groupby("team").poe_shrunk.transform("mean"); qt["push_t"] = qt.push_c - qt.groupby("team").push_c.transform("mean")
R["team_demeaned"] = dict(n=len(qt), teams=int(qt.team.nunique()), r=float(np.corrcoef(qt.push_t, qt.poe_t)[0, 1]),
                          r_poe_only_demeaned=float(np.corrcoef(qt.push_c, qt.poe_t)[0, 1]))
# draft-class demeaned (post hoc, same as c_link) and position-specific
R["by_position"] = {p: dict(n=len(g), r=float(np.corrcoef(g.push_c, g.poe_shrunk)[0, 1])) for p, g in q.groupby("position") if len(g) >= 8}
print(json.dumps(R, indent=1)); json.dump(R, open(TABLES / "E_robustness.json", "w"), indent=1)
