"""NF-5: matchup interaction on matched OL-DL snaps. Pre-spec in docs/oline-new-framings-prespec.md (gate passed)."""
from nf_common import *
import json, statsmodels.api as sm
from common import load_snaps, fit_expected
S = load_snaps(); m0 = fit_expected(S); S["xp"] = m0.predict(S); S["off"] = np.log(S.xp / (1 - S.xp))
mm = pd.read_parquet(OUT / "nf5_matched.parquet")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
W = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores.parquet"); W = W[W.n_sub >= 2]
F = pd.read_parquet(OUT / "combine_feats_long.parquet"); f40 = F[F.drill_name == "FORTY_YARD_DASH"].set_index("nfl_id").peak_speed
# OL exposure: wave push, position x class centered, scaled by overall SD
O = pd.DataFrame({"pos": pl.nfl_position, "cls": pl.draft_year, "w": W.push}).dropna(); O = O[O.pos.isin(["T", "G", "C"])]
O["wz"] = (O.w - O.groupby(["pos", "cls"]).w.transform("mean")) / O.w.std()
Dd = pd.DataFrame({"pos": pl.nfl_position, "cls": pl.draft_year, "s": f40}).dropna(); Dd = Dd[Dd.pos.isin(["DE", "DT", "NT", "OLB"])]
Dd["grp"] = np.where(Dd.pos.isin(["DE", "OLB"]), "EDGE", "INT")
Dd["sz"] = (Dd.s - Dd.groupby(["grp", "cls"]).s.transform("mean")) / Dd.s.std()
X = mm[["game_id", "play_id", "nfl_id_o", "nfl_id_d"]].rename(columns={"nfl_id_o": "nfl_id"}).merge(S[KEYS + ["y", "off", "pos" if "pos" in S else "nfl_position"]], on=["game_id", "play_id", "nfl_id"])
X = X.merge(O[["wz"]], left_on="nfl_id", right_index=True).merge(Dd[["sz", "grp", "cls"]], left_on="nfl_id_d", right_index=True)
X["inter"] = X.wz * X.sz
print("matched snaps with both features", len(X), "OL", X.nfl_id.nunique(), "DL", X.nfl_id_d.nunique())
def fit(d):
    A = sm.add_constant(np.c_[d.wz, d.sz, d.wz * d.sz], prepend=False)
    r = sm.GLM(d.y.values, A, family=sm.families.Binomial(), offset=d.off.values).fit()
    return r.params[:3]
base = fit(X)
rng = np.random.default_rng(SEED)
Dg = Dd.reset_index().rename(columns={"nfl_id": "nfl_id_d"}); Dg = Dg[Dg.nfl_id_d.isin(X.nfl_id_d.unique())]
sz = Dg.set_index("nfl_id_d").sz; idx = Dg.groupby(["grp", "cls"]).indices
stats = []
for _ in range(1000):
    pm = sz.values.copy()
    for k, ix in idx.items(): pm[ix] = rng.permutation(sz.values[ix])
    mp = dict(zip(sz.index, pm)); d2 = X.copy(); d2["sz"] = d2.nfl_id_d.map(mp); d2["inter"] = d2.wz * d2.sz
    stats.append(fit(d2)[2])
p = (np.sum(np.abs(stats) >= abs(base[2])) + 1) / 1001
# cluster bootstrap over OL players (resample players) for the interaction
pls = X.nfl_id.unique(); g = {k: v for k, v in X.groupby("nfl_id")}; bs = []
for _ in range(300):
    pick = rng.choice(pls, len(pls)); d2 = pd.concat([g[k] for k in pick]); bs.append(fit(d2)[2])
res = {"n_snaps": int(len(X)), "n_ol": int(X.nfl_id.nunique()), "n_dl": int(X.nfl_id_d.nunique()), "wave_main": float(base[0]), "dl40speed_main": float(base[1]), "interaction": float(base[2]),
       "interaction_p_perm": float(p), "interaction_boot_ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
print(res); json.dump(res, open(TABLES / "NF5_matchup.json", "w"), indent=1)
