"""NF-1b post hoc follow-ups on the DL get-off result (labeled exploratory; specified after seeing NF-1)."""
from nf_common import *
import json, statsmodels.formula.api as smf
P = pd.read_csv(OUT / "nf1_player.csv", index_col=0)
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
F = pd.read_parquet(OUT / "combine_feats_long.parquet")
P = P.join(cr[["forty", "ten_yd_split", "combine_weight", "vertical", "broad_jump", "combine_height"]])
P["f40_speed"] = F[F.drill_name == "FORTY_YARD_DASH"].set_index("nfl_id").peak_speed
P["cls"] = P.draft_year.astype(str); P["g"] = P.grp
res = {}
def z(x): return (x - x.mean()) / x.std(ddof=1)
q = P.dropna(subset=["eff", "forty", "combine_weight"]).copy()
for c in ["eff", "forty", "combine_weight"]:
    q[c + "_z"] = z(q[c])
mods = {
 "forty only": "eff_z ~ forty_z + C(g) + C(cls)",
 "weight only": "eff_z ~ combine_weight_z + C(g) + C(cls)",
 "forty + weight": "eff_z ~ forty_z + combine_weight_z + C(g) + C(cls)",
}
for k, f in mods.items():
    m = smf.ols(f, q).fit(cov_type="HC3")
    res[k] = {kk: {"b": float(m.params[kk]), "lo": float(m.conf_int().loc[kk, 0]), "hi": float(m.conf_int().loc[kk, 1]), "p": float(m.pvalues[kk])}
              for kk in m.params.index if kk.endswith("_z")}
    res[k]["n"] = int(m.nobs); res[k]["r2"] = float(m.rsquared)
# within group
for gname, qq in q.groupby("g"):
    r = np.corrcoef(qq.forty_z, qq.eff_z)[0, 1]; rw = np.corrcoef(qq.combine_weight_z, qq.eff_z)[0, 1]
    res[f"within {gname}"] = {"n": int(len(qq)), "r_forty": float(r), "r_weight": float(rw), "r_forty_weight": float(np.corrcoef(qq.forty_z, qq.combine_weight_z)[0, 1])}
# leave one class out
for c in sorted(q.cls.unique()):
    qq = q[q.cls != c]; m = smf.ols("eff_z ~ forty_z + C(g)", qq).fit(cov_type="HC3")
    res[f"drop class {c}"] = {"n": int(len(qq)), "b_forty": float(m.params["forty_z"]), "p": float(m.pvalues["forty_z"])}
# does the forty relationship hold for pure speed beyond weight? tracked peak speed + weight
q2 = P.dropna(subset=["eff", "f40_speed", "combine_weight"]).copy()
for c in ["eff", "f40_speed", "combine_weight"]: q2[c + "_z"] = z(q2[c])
m = smf.ols("eff_z ~ f40_speed_z + combine_weight_z + C(g) + C(cls)", q2).fit(cov_type="HC3")
res["tracked 40 speed + weight"] = {k: {"b": float(m.params[k]), "p": float(m.pvalues[k])} for k in ["f40_speed_z", "combine_weight_z"]}; res["tracked 40 speed + weight"]["n"] = int(m.nobs)
# quick prediction check: leave-one-out R2, weight-only vs weight+forty
def loo(form, d):
    pr = []
    for i in d.index:
        t = d.drop(i); mm = smf.ols(form, t).fit(); pr.append(float(mm.predict(d.loc[[i]]).iloc[0]))
    pr = np.array(pr); return float(1 - ((d.eff_z - pr) ** 2).sum() / ((d.eff_z - d.eff_z.mean()) ** 2).sum())
res["loo_r2_weight"] = loo("eff_z ~ combine_weight_z + C(g)", q); res["loo_r2_weight_forty"] = loo("eff_z ~ combine_weight_z + forty_z + C(g)", q); res["loo_r2_forty"] = loo("eff_z ~ forty_z + C(g)", q)
json.dump(res, open(TABLES / "NF1b_posthoc.json", "w"), indent=1)
print(json.dumps(res, indent=1))
