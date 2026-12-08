"""NF-6: team-season-stratified Cox model on time to pressure. Pre-spec: docs/oline-new-framings-prespec.md"""
from nf_common import *
import json
from statsmodels.duration.hazard_regression import PHReg
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["team_abbr", "lined_up_position", "dropback_duration", "pass_rushers_encountered", "pressure_allowed", "time_to_pressure_allowed"])
gm = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet")[["game_id", "season", "season_type"]]
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
d = pp[pp.lined_up_position.isin(["T", "G", "C"]) & pp.dropback_duration.notna() & (pp.pass_rushers_encountered >= 1)].merge(gm, on="game_id")
d = d[d.season_type == "REG"].copy()
d["ev"] = d.pressure_allowed.astype(int)
d["time"] = np.where(d.ev == 1, d.time_to_pressure_allowed, d.dropback_duration)
d = d.dropna(subset=["time"]); d = d[d.time > 0]
d["ts"] = d.team_abbr + d.season.astype(str); d["tg"] = d.team_abbr + d.game_id.astype(str)
d["rush2"] = (d.pass_rushers_encountered >= 2).astype(int)
d = d.merge(pl[["nfl_position", "draft_year"]], left_on="nfl_id", right_index=True).merge(pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet")[["nfl_id", "combine_weight"]], on="nfl_id")
W = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores.parquet"); W = W[W.n_sub >= 2]
Mi = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores_mirror.parquet"); Mi = Mi[Mi.n_sub >= 2]
P = pd.DataFrame({"pos": pl.nfl_position, "cls": pl.draft_year, "w": W.push, "m": Mi.push}); P = P[P.pos.isin(["T", "G", "C"])]
for c in ["w", "m"]:
    P[c + "z"] = (P[c] - P.groupby(["pos", "cls"])[c].transform("mean")) / P[c].std()
d = d.merge(P[["wz", "mz"]], left_on="nfl_id", right_index=True)
d["isT"] = (d.nfl_position == "T").astype(float); d["isC"] = (d.nfl_position == "C").astype(float); d["wt"] = (d.combine_weight - d.combine_weight.mean()) / d.combine_weight.std()
print("snaps", len(d), "players", d.nfl_id.nunique(), "events", d.ev.sum(), "team-seasons", d.ts.nunique())
def fit(df, exp, strata="ts"):
    X = df[[exp, "isT", "isC", "wt", "rush2"]].values.astype(float)
    r = PHReg(df.time.values, X, status=df.ev.values, strata=df[strata].values if strata else None, ties="breslow").fit(disp=0)
    return float(r.params[0]), float(r.bse[0])
res = {"snaps": int(len(d)), "players": int(d.nfl_id.nunique()), "events": int(d.ev.sum())}
def run(label, exp, strata, nperm=0, nboot=0):
    b, se = fit(d, exp, strata); out = {"log_hr_per_SD": b, "hr": float(np.exp(b)), "naive_se": se}
    if nperm:
        rng = np.random.default_rng(SEED); cell = P.groupby(["pos", "cls"]).indices; col = P.columns.get_loc(exp); base = P[exp].values; idx = P.index.values
        st = []
        for _ in range(nperm):
            pv = base.copy()
            for k, ix in cell.items():
                v = base[ix]; ok = ~np.isnan(v); vv = v.copy(); vv[ok] = rng.permutation(v[ok]); pv[ix] = vv
            d2 = d.copy(); d2[exp] = d2.nfl_id.map(dict(zip(idx, pv))); d2 = d2.dropna(subset=[exp]); st.append(fit(d2, exp, strata)[0])
        out["p_perm"] = float((np.sum(np.abs(st) >= abs(b)) + 1) / (nperm + 1))
    if nboot:
        rng = np.random.default_rng(SEED); pls = d.nfl_id.unique(); g = {k: v for k, v in d.groupby("nfl_id")}; bs = []
        for _ in range(nboot):
            pick = rng.choice(pls, len(pls)); d2 = pd.concat([g[k] for k in pick]); bs.append(fit(d2, exp, strata)[0])
        out["boot_ci_log_hr"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    res[label] = out; print(label, out)
run("PRIMARY wave, strata team-season", "wz", "ts", nperm=500, nboot=200)
run("wave unstratified", "wz", None)
run("wave strata game x team", "wz", "tg")
run("mirror strata team-season", "mz", "ts")
json.dump(res, open(TABLES / "NF6_survival.json", "w"), indent=1)
