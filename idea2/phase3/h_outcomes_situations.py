"""Round 3, R3-A (alternative outcomes) and R3-B (situation splits). Pre-specified in docs/oline-prespec-round3.md."""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
from common import *
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
f = load_snaps()
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["sack_allowed", "quick_pressure"])
f = f.merge(pp, on=KEYS, how="left")
f["sack"] = f.sack_allowed.astype(float)
f["early"] = ((f.y == 1) & (f.time_to_pressure_allowed <= 2.5)).astype(float)   # quick_pressure is not populated for OL
f["ttp"] = f.time_to_pressure_allowed
cnt = f.groupby("nfl_id").size(); k_ids = cnt[cnt >= MIN_PLAYS].index
games = f.game_id.unique()
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); M = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
RHS = "bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight"

def residual(d, col, kind):
    d = d.dropna(subset=[col]).copy()
    if kind == "binary":
        m = smf.glm(f"{col} ~ {RHS}", d, family=sm.families.Binomial()).fit(); d["res"] = d[col] - m.predict(d)
    else:
        m = smf.ols(f"{col} ~ {RHS}", d).fit(); d["res"] = d[col] - m.fittedvalues
    return d

def reliability(d, col="res", min_half=5, n=200):
    d = d[d.nfl_id.isin(k_ids)]; out = []; r2 = np.random.default_rng(SEED)
    for _ in range(n):
        gh = dict(zip(games, r2.random(len(games)) < .5)); h = d.game_id.map(gh).values
        a = d[h].groupby("nfl_id")[col].agg(["mean", "size"]); b = d[~h].groupby("nfl_id")[col].agg(["mean", "size"])
        a, b = a.align(b, join="inner", axis=0); ok = (a["size"] >= min_half) & (b["size"] >= min_half)
        if ok.sum() < 10: continue
        out.append(spearman_brown(np.corrcoef(a["mean"][ok], b["mean"][ok])[0, 1]))
    return dict(mean=float(np.mean(out)), lo=float(np.percentile(out, 2.5)), hi=float(np.percentile(out, 97.5)), n_players_min=int(d.groupby("nfl_id").size().ge(min_half * 2).sum()))

def eb_player(d, col="res", min_n=10):
    g = d[d.nfl_id.isin(k_ids)]; v = g.groupby("nfl_id")[col].agg(["mean", "var", "size"]); v = v[v["size"] >= min_n]
    se2 = v["var"].fillna(g[col].var()) / v["size"]; tau2 = max(v["mean"].var() - se2.mean(), 1e-9); w = tau2 / (tau2 + se2)
    return (v["mean"].mean() + w * (v["mean"] - v["mean"].mean())).rename("shr"), v["size"]

def link_to(player_series, scores, col="push_c", n_min=2):
    z = pd.concat([player_series, scores], axis=1, join="inner").dropna()
    if "n_sub" in z: z = z[z.n_sub >= n_min]
    z = z.dropna(subset=["shr", col])
    if len(z) < 12: return dict(n=len(z))
    r = np.corrcoef(z[col], z.shr)[0, 1]; bs = [np.corrcoef(z[col].values[i], z.shr.values[i])[0, 1] for i in (rng.choice(len(z), len(z)) for _ in range(3000))]
    return dict(n=len(z), r=float(r), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))

R = {"A": {}, "B": {}}
# ---- R3-A ----
for name, col, kind in [("pressure (binary, reference)", "y", "binary"), ("sack allowed", "sack", "binary"), ("peak pressure probability", "peak_pressure_probability_allowed", "linear"),
                        ("early pressure (within 2.5 s of snap)", "early", "binary"), ("time to pressure (among pressured snaps)", "ttp", "linear")]:
    d = residual(f, col, kind); rel = reliability(d, min_half=5 if "among" in name else 20)
    shr, size = eb_player(d, min_n=10 if "among" in name else 50)
    R["A"][name] = dict(snaps=int(len(d)), reliability=rel, mean_player_n=float(size.mean()))
    if rel["mean"] >= 0.60:
        R["A"][name]["link_wave"] = link_to(shr, W[["push_c", "n_sub"]]); R["A"][name]["link_mirror"] = link_to(shr, M[["push_c", "n_sub"]])
    print(name, json.dumps(R["A"][name]))
# ---- R3-B ----
f["xp"] = fit_expected(f).predict(f); f["res"] = f.y - f.xp
splits = {"dropback >= 3.0 s": f.dropback_duration >= 3.0, "dropback < 3.0 s": f.dropback_duration < 3.0, "2+ rushers": f.rush == "2", "1 rusher": f.rush == "1"}
for name, mask in splits.items():
    d = f[mask]; rel = reliability(d, min_half=15); shr, size = eb_player(d, min_n=50)
    R["B"][name] = dict(snaps=int(len(d)), n_players=int(len(shr)), reliability=rel,
                        link_wave=link_to(shr, W[["push_c", "n_sub"]]), link_mirror=link_to(shr, M[["push_c", "n_sub"]]))
    print(name, json.dumps(R["B"][name]))
# difference test: long minus short within player vs push
dl = eb_player(f[splits["dropback >= 3.0 s"]], min_n=50)[0]; ds = eb_player(f[splits["dropback < 3.0 s"]], min_n=50)[0]
diff = (dl - ds).rename("shr"); R["B"]["long minus short"] = link_to(diff, W[["push_c", "n_sub"]])
print("long-short", R["B"]["long minus short"])
json.dump(R, open(TABLES / "H_outcomes_situations.json", "w"), indent=1, default=float)
