"""NF-3: in-game lateral-move plays (non-dropback) vs Combine pull/screen drills. Pre-spec: docs/oline-new-framings-prespec.md"""
from nf_common import *
import json, statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["lined_up_position", "dropback_duration", "team_abbr"])
gm = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet")[["game_id", "season", "season_type"]]
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
ol = pp[pp.lined_up_position.isin(["T", "G", "C"]) & pp.dropback_duration.isna()].merge(gm, on="game_id")
ol = ol[ol.season_type == "REG"]
t = load_tracks(ol, tmin=-0.1, tmax=2.05)
a = t[t.t.abs() <= 0.06].groupby(KEYS).agg(y0=("y", "mean"))
b = t[(t.t - 1.5).abs() <= 0.06].groupby(KEYS).agg(y1=("y", "mean"))
v = t[t.t.between(0, 2.0)].groupby(KEYS).agg(pk=("s_sg", "max"), nfr=("s_sg", "size"), glitch=("glitch_track", "max"))
d = a.join(b, how="inner").join(v).reset_index()
d["lat"] = (d.y1 - d.y0).abs()
d = d[(d.nfr >= 18) & (~d.glitch.fillna(False))]
tot = len(d); d = d[d.lat >= 3.0].merge(ol[KEYS + ["team_abbr", "season", "lined_up_position"]], on=KEYS)
print("run-play OL snaps", tot, "lateral-move plays", len(d), "players", d.nfl_id.nunique())
d["ts"] = d.team_abbr + d.season.astype(str)
m = smf.ols("pk ~ C(ts) + C(lined_up_position)", d).fit(); d["res"] = m.resid
cnt = d.groupby("nfl_id").size(); keep = cnt[cnt >= 10].index; dd = d[d.nfl_id.isin(keep)]
print("players with 10+ lateral plays", len(keep))
rng = np.random.default_rng(SEED); gs = dd.game_id.unique(); rs = []
for _ in range(200):
    h = pd.Series(rng.integers(0, 2, len(gs)), index=gs)
    A = dd[dd.game_id.map(h) == 0].groupby("nfl_id").res.mean(); B = dd[dd.game_id.map(h) == 1].groupby("nfl_id").res.mean(); j = A.index.intersection(B.index)
    if len(j) > 15: rs.append(np.corrcoef(A[j], B[j])[0, 1])
rel = 2 * np.mean(rs) / (1 + np.mean(rs))
s = dd.groupby("nfl_id").res.agg(["mean", "var", "size"]); tau2 = max(s["mean"].var() - (s["var"] / s["size"]).mean(), 1e-9)
s["eff"] = s["mean"] * tau2 / (tau2 + s["var"] / s["size"])
# diagnostic: reliability of the raw (no team-season adjustment) player mean
rr = []
for _ in range(200):
    h = pd.Series(rng.integers(0, 2, len(gs)), index=gs)
    A = dd[dd.game_id.map(h) == 0].groupby("nfl_id").pk.mean(); B = dd[dd.game_id.map(h) == 1].groupby("nfl_id").pk.mean(); j = A.index.intersection(B.index)
    if len(j) > 15: rr.append(np.corrcoef(A[j], B[j])[0, 1])
rel_raw = 2 * np.mean(rr) / (1 + np.mean(rr)); print("raw (unadjusted) reliability", round(rel_raw, 3))
print("reliability", round(rel, 3), "tau", round(tau2 ** .5, 3))
res = {"rel_raw_unadjusted": float(rel_raw), "run_snaps": int(tot), "lateral_plays": int(len(d)), "players_10plus": int(len(keep)), "reliability_halves": float(rel), "tau_sd": float(tau2 ** .5), "links": []}
F = pd.read_parquet(OUT / "combine_feats_long.parquet")
P = s.join(pl[["nfl_position", "draft_year"]]); P = P[P.nfl_position.isin(["T", "G", "C"])]
pulls = ["OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT", "OL_PULL_DRILL_FOLD_BLOCK_RIGHT", "OL_PULL_DRILL_LONG_PULL_RIGHT"]
pv = pd.concat([F[F.drill_name == k].set_index("nfl_id").peak_speed.rename(k) for k in pulls], axis=1)
# drill-level z within position x class before averaging
def zz(x, g): return (x - x.groupby(g).transform("mean")) / x.std()
g = P.nfl_position.astype(str) + P.draft_year.astype(str)
res["pull_drill_inter_corr"] = pv.corr().round(2).values.tolist()
P["pull_mean"] = pv.reindex(P.index).mean(axis=1).where(pv.reindex(P.index).notna().sum(axis=1) >= 2)
for k in pulls: P[k] = pv[k].reindex(P.index)
P["screen"] = F[F.drill_name == "SCREEN_DRILL"].set_index("nfl_id").peak_speed.reindex(P.index)
P["f40"] = F[F.drill_name == "FORTY_YARD_DASH"].set_index("nfl_id").peak_speed.reindex(P.index)
def link(c, label):
    q = P[["eff", "nfl_position", "draft_year", c]].dropna(); gg = q.nfl_position.astype(str) + q.draft_year.astype(str)
    x = q[c] - q.groupby("nfl_position")[c].transform("mean"); y = q.eff - q.groupby("nfl_position").eff.transform("mean")
    r, p = perm_p_corr(x, y, groups=gg, n=2000); lo, hi = boot_ci_corr(x, y)
    return {"feature": label, "n": int(len(q)), "r": float(r), "boot_lo": float(lo), "boot_hi": float(hi), "p_perm": float(p)}
if rel >= 0.60:
    out = [link("pull_mean", "PRIMARY mean pull-drill peak speed")] + [link(k, k) for k in pulls] + [link("screen", "screen drill"), link("f40", "40 peak speed")]
    adj = multipletests([o["p_perm"] for o in out[1:]], method="holm")[1]
    for o, a_ in zip(out[1:], adj): o["holm_p"] = float(a_)
    res["links"] = out
    for o in out: print(o)
else: print("RELIABILITY GATE FAILED")
json.dump(res, open(TABLES / "NF3_lateral_plays.json", "w"), indent=1)
