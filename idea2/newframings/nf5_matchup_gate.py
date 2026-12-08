"""NF-5 gate: count matched OL-DL snaps (cohort players only). Prespec gate: >=1500 matched snaps and >=25 OL with 40+."""
from nf_common import *
import json
from common import load_snaps
S = load_snaps()
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["team_abbr", "lined_up_position"])
dl = pp[pp.lined_up_position.isin(["EDGE", "INTERIOR_LINE"])]
ids = pd.concat([S[KEYS], dl[KEYS]])
plays = S[["game_id", "play_id"]].drop_duplicates()
dl = dl.merge(plays, on=["game_id", "play_id"])
ids = pd.concat([S[KEYS], dl[KEYS]]).drop_duplicates()
t = load_tracks(ids, tmin=-0.06, tmax=0.06)
snap = t.groupby(KEYS).agg(x=("x", "mean"), y=("y", "mean")).reset_index()
O = S[KEYS].merge(snap, on=KEYS).merge(pp[KEYS + ["team_abbr"]], on=KEYS)
D = dl[KEYS + ["team_abbr", "lined_up_position"]].merge(snap, on=KEYS)
M = O.merge(D, on=["game_id", "play_id"], suffixes=("_o", "_d"))
M = M[M.team_abbr_o != M.team_abbr_d]
M["dx"] = (M.x_d - M.x_o).abs(); M["dy"] = (M.y_d - M.y_o).abs(); M["dist"] = np.hypot(M.dx, M.dy)
M = M[(M.dy <= 2.0) & (M.dx <= 3.0)]
M["rk_o"] = M.groupby(["game_id", "play_id", "nfl_id_o"]).dist.rank(method="first"); M["rk_d"] = M.groupby(["game_id", "play_id", "nfl_id_d"]).dist.rank(method="first")
mm = M[(M.rk_o == 1) & (M.rk_d == 1)]
c = mm.groupby("nfl_id_o").size()
res = {"ol_snaps": int(len(S)), "cand_pairs": int(len(M)), "mutual_matched_snaps": int(len(mm)), "ol_with_40plus": int((c >= 40).sum()), "ol_with_any": int(len(c)),
       "distinct_dl": int(mm.nfl_id_d.nunique()), "gate_passed": bool(len(mm) >= 1500 and (c >= 40).sum() >= 25)}
print(res); json.dump(res, open(TABLES / "NF5_gate.json", "w"), indent=1)
mm.to_parquet(OUT / "nf5_matched.parquet")
