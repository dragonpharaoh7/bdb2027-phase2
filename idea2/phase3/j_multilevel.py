"""Round 3, R3-E: one-stage multilevel logistic. Snap-level outcome, player and team-season random intercepts,
one player-level Combine predictor at a time (wave push-off, mirror push-off, arm length)."""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
from common import *
warnings.filterwarnings("ignore")
f = load_snaps(); f["ts"] = f.team_abbr + "_" + f.season.astype(str)
cnt = f.groupby("nfl_id").size()
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); M = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
pos = f.groupby("nfl_id").nfl_position.first()
arm = cr.arm_length - cr.arm_length.reindex(pos.index).groupby(pos).transform("mean").reindex(cr.index) if False else None
armdf = pd.DataFrame({"arm": cr.arm_length.reindex(pos.index), "pos": pos}); armdf["arm_c"] = armdf.arm - armdf.groupby("pos").arm.transform("mean")
preds = {"wave push-off (2+ reversals)": W[W.n_sub >= 2].push_c, "mirror push-off (2+ reversals)": M[M.n_sub >= 2].push_c, "arm length": armdf.arm_c}
RHS = "bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight + C(draft_year)"
R = {}
for name, s in preds.items():
    z = ((s - s.mean()) / s.std()).rename("zp").dropna()
    d = f[f.nfl_id.isin(z.index) & f.nfl_id.map(cnt).ge(30)].copy(); d["zp"] = d.nfl_id.map(z); d["draft_year"] = d.nfl_id.map(pl.draft_year)
    d["nfl_id"] = d.nfl_id.astype(str)
    out = dict(snaps=len(d), players=int(d.nfl_id.nunique()), team_seasons=int(d.ts.nunique()))
    # two-level VB
    m = BinomialBayesMixedGLM.from_formula(f"y ~ {RHS} + zp", {"player": "0 + C(nfl_id)", "ts": "0 + C(ts)"}, d, vcp_p=1.0, fe_p=5.0)
    r = m.fit_vb(scale_fe=True)   # the default fit_vb stays at its starting values on this data; scale_fe=True converges
    i = list(m.exog_names).index("zp"); b, sd = float(r.fe_mean[i]), float(r.fe_sd[i])
    out["vb"] = dict(coef_logodds_per_sd=b, sd=sd, ci=[b - 1.96 * sd, b + 1.96 * sd], z=b / sd, sd_player=float(np.exp(r.vcp_mean[0])), sd_team_season=float(np.exp(r.vcp_mean[1])))
    # reference: plain logistic, SEs clustered by player (no random effects)
    g = smf.glm(f"y ~ {RHS} + zp", d, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": d.nfl_id})
    out["glm_cluster"] = dict(coef=float(g.params["zp"]), se=float(g.bse["zp"]), p=float(g.pvalues["zp"]), ci=[float(v) for v in g.conf_int().loc["zp"]])
    out["effect_pp_per_sd_at_mean_rate"] = float(out["vb"]["coef_logodds_per_sd"] * 0.087 * (1 - 0.087) * 100)
    R[name] = out; print(name, json.dumps(out, indent=1))
json.dump(R, open(TABLES / "J_multilevel.json", "w"), indent=1)
