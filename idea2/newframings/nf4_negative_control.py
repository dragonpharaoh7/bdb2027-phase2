"""NF-4: negative control. Does the Combine wave push-off predict the pressure residual of a player's TEAMMATES on the same snaps?"""
from nf_common import *
import json
from common import load_snaps, fit_expected
S = load_snaps()
m = fit_expected(S); S["res"] = S.y - m.predict(S)
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["team_abbr"])
S = S.merge(pp, on=KEYS, how="left", suffixes=("", "_pp")); S["unit"] = S.game_id.astype(str) + "_" + S.play_id.astype(str) + "_" + S.team_abbr_pp.astype(str)
g = S.groupby("unit")
S["n_unit"] = g.res.transform("count"); S["sum_unit"] = g.res.transform("sum")
T = S[S.n_unit >= 2].copy(); T["mate_res"] = (T.sum_unit - T.res) / (T.n_unit - 1)
per = T.groupby("nfl_id").agg(own=("res", "mean"), mate=("mate_res", "mean"), shared=("res", "size"))
W = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores.parquet"); W = W[W.n_sub >= 2]
per = per.join(W[["push_c"]], how="inner")
res = {}
for lo in (30, 60):
    q = per[per.shared >= lo]
    r_own, r_mate = np.corrcoef(q.push_c, q.own)[0, 1], np.corrcoef(q.push_c, q.mate)[0, 1]
    rng = np.random.default_rng(SEED); d = []
    for _ in range(3000):
        i = rng.integers(0, len(q), len(q)); qq = q.iloc[i]
        d.append(np.corrcoef(qq.push_c, qq.own)[0, 1] - np.corrcoef(qq.push_c, qq.mate)[0, 1])
    res[f"shared>={lo}"] = {"n": int(len(q)), "r_wave_own_on_shared_snaps": float(r_own), "r_wave_teammate_res": float(r_mate), "diff_own_minus_mate": float(r_own - r_mate),
                           "diff_boot_ci": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], "r_own_mate": float(np.corrcoef(q.own, q.mate)[0, 1])}
    print(lo, res[f"shared>={lo}"])
res["note"] = "expected model fit in sample on all snaps; residual = pressure - predicted; teammate residual averaged over the other cohort OL on the same snap"
json.dump(res, open(TABLES / "NF4_negative_control.json", "w"), indent=1)
