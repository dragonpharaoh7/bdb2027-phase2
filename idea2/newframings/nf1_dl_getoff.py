"""NF-1: DL get-off (player_get_off) vs Combine drill features. Pre-spec: docs/oline-new-framings-prespec.md"""
from nf_common import *
import json, statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

pp = pd.read_parquet(CLEAN / "player_play.parquet")
gm = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet")[["game_id", "season", "season_type", "week"]]
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet")
d = pp[pp.lined_up_position.isin(["EDGE", "INTERIOR_LINE"]) & pp.player_get_off.notna()].merge(gm, on="game_id")
d = d[d.season_type == "REG"].copy()
d["pass_play"] = d.pass_result.notna().astype(int)
d["dist_b"] = pd.cut(d.yards_to_go, [-1, 3, 7, 12, 100], labels=False)
d["down_c"] = d.down.clip(upper=4)
d["blitz"] = d.blitzing.astype(float).fillna(0).astype(int)
d["ts"] = d.team_abbr + d.season.astype(str)
form = "player_get_off ~ C(lined_up_position) + blitz + pass_play + C(down_c) + C(dist_b) + C(ts)"
m = smf.ols(form, d).fit()
d["res"] = m.resid
cnt = d.groupby("nfl_id").size()
keep = cnt[cnt >= 100].index
print("get-off snaps", len(d), "players", d.nfl_id.nunique(), "100+:", len(keep))
dd = d[d.nfl_id.isin(keep)]
# reliability by game halves
rng = np.random.default_rng(SEED)
games = dd.game_id.unique(); rs = []
for _ in range(200):
    h = pd.Series(rng.integers(0, 2, len(games)), index=games)
    a = dd[dd.game_id.map(h) == 0].groupby("nfl_id").res.mean(); b = dd[dd.game_id.map(h) == 1].groupby("nfl_id").res.mean()
    j = a.index.intersection(b.index)
    if len(j) > 20: rs.append(np.corrcoef(a[j], b[j])[0, 1])
rel = 2 * np.mean(rs) / (1 + np.mean(rs))
# empirical-Bayes shrinkage
s = dd.groupby("nfl_id").res.agg(["mean", "var", "size"])
within = (dd.groupby("nfl_id").res.var() / s["size"]).mean()
tau2 = max(s["mean"].var() - within, 1e-9)
s["w"] = tau2 / (tau2 + s["var"] / s["size"]); s["eff"] = s["mean"] * s["w"]
print("reliability halves", round(rel, 3), "tau", round(tau2 ** .5, 4), "mean w", round(s.w.mean(), 2))
res = {"n_snaps": int(len(d)), "n_players_100": int(len(keep)), "reliability_halves": float(rel), "rel_range": [float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5))], "tau_sd": float(tau2 ** .5)}

P = s.join(pl.set_index("nfl_id")[["nfl_position", "draft_year", "display_name"]]).join(cr.set_index("nfl_id").drop(columns=["draft_year"]))
P["grp"] = np.where(P.nfl_position.isin(["DE", "OLB"]), "EDGE", "INT")
F = pd.read_parquet(OUT / "combine_feats_long.parquet")
def feat(drill, col):
    return F[F.drill_name == drill].set_index("nfl_id")[col]
P["f40_accel"] = feat("FORTY_YARD_DASH", "peak_accel"); P["f40_speed"] = feat("FORTY_YARD_DASH", "peak_speed")
P["fsw_accel"] = feat("FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION", "peak_accel")
P["pr_speed"] = feat("PASS_RUSH_DRILL", "peak_speed"); P["pr_accel"] = feat("PASS_RUSH_DRILL", "peak_accel")
# 40 retest reliability (primary feature)
R = pd.read_parquet(OUT / "combine_feats_reps.parquet"); R = R[R.drill_name == "FORTY_YARD_DASH"].copy()
R["k"] = R.groupby("nfl_id").cumcount()
w = R.pivot(index="nfl_id", columns="k", values="peak_accel").dropna(subset=[0, 1]); w = w.loc[w.index.intersection(P.index)]
res["f40_accel_retest_r"] = float(np.corrcoef(w[0], w[1])[0, 1]); res["f40_accel_retest_n"] = int(len(w))
print("40 accel retest (DL)", res["f40_accel_retest_r"], len(w))

def center(c): return P[c] - P.groupby("grp")[c].transform("mean")
def link(c, label):
    q = P[["eff", "grp", "draft_year", c]].dropna(); x = q[c] - q.groupby("grp")[c].transform("mean"); y = q.eff - q.groupby("grp").eff.transform("mean")
    r, p = perm_p_corr(x, y, groups=q.grp.astype(str) + q.draft_year.astype(str), n=2000)
    lo, hi = boot_ci_corr(x, y)
    return {"feature": label, "n": int(len(q)), "r": float(r), "boot_lo": float(lo), "boot_hi": float(hi), "p_perm": float(p)}
out = []
if rel >= 0.60:
    out.append(link("f40_accel", "PRIMARY 40 peak accel"))
    sec = [("forty", "official forty"), ("ten_yd_split", "official 10yd"), ("f40_speed", "40 peak speed"), ("fsw_accel", "front start wave peak accel"),
           ("pr_speed", "pass rush drill peak speed"), ("pr_accel", "pass rush drill peak accel"), ("combine_weight", "weight"), ("ngs_athleticism_score", "NGS athleticism")]
    for c, l in sec: out.append(link(c, l))
    ps = [o["p_perm"] for o in out[1:]]; adj = multipletests(ps, method="holm")[1]
    for o, a in zip(out[1:], adj): o["holm_p"] = float(a)
    # class-centered sensitivity for the primary
    q = P[["eff", "grp", "draft_year", "f40_accel"]].dropna(); k = q.grp.astype(str) + q.draft_year.astype(str)
    x = q.f40_accel - q.groupby(k).f40_accel.transform("mean"); y = q.eff - q.groupby(k).eff.transform("mean")
    res["primary_class_centered_r"] = float(np.corrcoef(x, y)[0, 1])
else:
    print("RELIABILITY GATE FAILED")
res["links"] = out
for o in out: print(o)
P[["eff", "grp", "draft_year", "nfl_position", "f40_accel"]].to_csv(OUT / "nf1_player.csv")
json.dump(res, open(TABLES / "NF1_dl_getoff.json", "w"), indent=1)
