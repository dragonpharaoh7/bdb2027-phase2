"""Robustness for the leads study. EXPLORATORY (not in the pre-spec test list, except nfl_position fixed effects named under Controls).
Run from repo root after l2_link.py: python idea2/leads/l3_robust.py"""
import json
from lcommon import *
import statsmodels.formula.api as smf
B = 1000
D = pd.read_parquet(OUT / "player_table.parquet")
D["pos"] = D.nfl_position.replace({"SS": "S", "FS": "S", "DB": "S", "NT": "DT", "MLB": "LB", "ILB": "LB"})
print(D.groupby(["grp", "pos"]).size())

def zs(v): return (v - v.mean()) / v.std(ddof=1)
def partial_r(d, x, y, ctrl):
    rx = smf.ols(f"{x} ~ {ctrl}", d).fit().resid; ry = smf.ols(f"{y} ~ {ctrl}", d).fit().resid
    return float(np.corrcoef(rx, ry)[0, 1])
def boot(d, fn, B=B, seed=SEED):
    rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        i = rng.integers(0, len(d), len(d))
        try: out.append(fn(d.iloc[i].reset_index(drop=True)))
        except Exception: out.append(np.nan)
    return [float(v) for v in np.nanpercentile(out, [2.5, 97.5])]
out = {}
rows = []
for g in ["DL", "OL", "WR", "DB", "TE"]:
    d = D[D.grp == g].copy()
    for lab, ctrl in [("none", "1"), ("position FE", "C(pos)"), ("weight", "combine_weight"), ("position FE + weight", "C(pos) + combine_weight"),
                      ("position FE + weight + log pick", "C(pos) + combine_weight + np.log(pick)")]:
        if d.pos.nunique() < 2 and "position" in lab: continue
        r = partial_r(d, "x_speed", "y_p90", ctrl); rows.append(dict(grp=g, control=lab, n=len(d), r=r, lo=boot(d, lambda z: partial_r(z, "x_speed", "y_p90", ctrl))[0], hi=boot(d, lambda z: partial_r(z, "x_speed", "y_p90", ctrl))[1]))
R = pd.DataFrame(rows); R.to_csv(TABLES / "R1_partial_controls.csv", index=False); print(R.round(3))

# pooled within-position-group, with nfl_position FE
D["zx"] = D.groupby("grp").x_speed.transform(zs); D["zy"] = D.groupby("grp").y_p90.transform(zs)
pooled = {lab: partial_r(D, "zx", "zy", c) for lab, c in [("group only", "1"), ("position FE", "C(pos)"), ("position FE + weight", "C(pos) + combine_weight")]}
print("pooled", pooled); out["pooled_controls"] = pooled
out["pooled_posFE_ci"] = boot(D, lambda z: partial_r(z.assign(zx=z.groupby("grp").x_speed.transform(zs), zy=z.groupby("grp").y_p90.transform(zs)), "zx", "zy", "C(pos)"))

# DL edge vs interior (descriptive subgroup, exploratory)
dl = D[D.grp == "DL"].copy(); dl["sub"] = np.where(dl.pos.isin(["DT"]), "interior", "edge/LB")
for s, d in dl.groupby("sub"):
    out[f"DL_{s}"] = dict(n=len(d), r=float(np.corrcoef(d.x_speed, d.y_p90)[0, 1]), ci=boot(d.reset_index(drop=True), lambda z: np.corrcoef(z.x_speed, z.y_p90)[0, 1]))
ol = D[D.grp == "OL"].copy(); ol["sub"] = np.where(ol.pos == "T", "tackle", "interior")
for s, d in ol.groupby("sub"):
    out[f"OL_{s}"] = dict(n=len(d), r=float(np.corrcoef(d.x_speed, d.y_p90)[0, 1]), ci=boot(d.reset_index(drop=True), lambda z: np.corrcoef(z.x_speed, z.y_p90)[0, 1]))

# stopwatch vs sensor as single predictor, same sample (pooled within group, class FE)
d = D.dropna(subset=["forty", "combine_weight"]).copy()
for c in ["x_speed", "forty", "combine_weight", "y_p90"]: d[c + "_z"] = d.groupby("grp")[c].transform(zs)
cmp = {}
for lab, f in [("weight", "combine_weight_z"), ("weight+forty", "combine_weight_z + forty_z"), ("weight+sensor", "combine_weight_z + x_speed_z"), ("weight+forty+sensor", "combine_weight_z + forty_z + x_speed_z")]:
    m = smf.ols(f"y_p90_z ~ {f} + C(grp) + C(cls)", d).fit(); cmp[lab] = dict(r2=float(m.rsquared), adj_r2=float(m.rsquared_adj))
out["r2_compare"] = cmp; out["r2_n"] = len(d); print(cmp)
d2 = d.copy(); out["corr_sensor_forty"] = float(np.corrcoef(d2.x_speed_z, d2.forty_z)[0, 1])
# negative control exposure: hand size and arm length (no reason to carry in-game speed beyond body size)
for c in ["hand_size", "arm_length"]:
    dd = D.dropna(subset=[c]).copy(); dd["nz"] = dd.groupby("grp")[c].transform(zs)
    out[f"negctl_{c}"] = float(np.corrcoef(dd.nz, dd.groupby("grp").y_p90.transform(zs))[0, 1])
json.dump(out, open(TABLES / "leads_robust.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
