"""Exploratory: does the DL acceleration link (F5) survive position and weight control? Run from repo root dir idea2/leads."""
import json
from lcommon import *
import statsmodels.formula.api as smf
D = pd.read_parquet(OUT / "player_table.parquet"); D["pos"] = D.nfl_position.replace({"NT": "DT"})
def pr(d, x, y, c):
    rx = smf.ols(f"{x} ~ {c}", d).fit().resid; ry = smf.ols(f"{y} ~ {c}", d).fit().resid; return float(np.corrcoef(rx, ry)[0, 1])
rows = []
for g in ["DL", "OL"]:
    d = D[D.grp == g].dropna(subset=["x_accel", "ya_p90"]).reset_index(drop=True)
    for lab, c in [("none", "1"), ("position FE", "C(pos)"), ("weight", "combine_weight"), ("position FE + weight", "C(pos) + combine_weight")]:
        rng = np.random.default_rng(SEED); b = []
        for _ in range(600):
            i = rng.integers(0, len(d), len(d)); b.append(pr(d.iloc[i].reset_index(drop=True), "x_accel", "ya_p90", c))
        rows.append(dict(grp=g, control=lab, n=len(d), r=pr(d, "x_accel", "ya_p90", c), lo=np.percentile(b, 2.5), hi=np.percentile(b, 97.5)))
R = pd.DataFrame(rows); R.to_csv(TABLES / "R2_accel_controls.csv", index=False); print(R.round(3))
# in-game speed vs weight raw correlations by group (explains size confounding)
print(D.groupby("grp").apply(lambda d: pd.Series(dict(r_wt_x=d.combine_weight.corr(d.x_speed), r_wt_y=d.combine_weight.corr(d.y_p90)))).round(2))
