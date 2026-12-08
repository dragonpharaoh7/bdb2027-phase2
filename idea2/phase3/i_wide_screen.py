"""Round 3, R3-D: wide Combine screen against shrunk POE with Holm correction, plus ridge prediction (nested LOO)."""
import json, warnings
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.linear_model import RidgeCV, Ridge
from common import *
warnings.filterwarnings("ignore")
P = pd.read_parquet(OUT / "poe_player_final.parquet")
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
pos = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "nfl_position"]).set_index("nfl_id").nfl_position
stop = ["combine_height", "combine_weight", "hand_size", "arm_length", "wing_span", "ten_yd_split", "forty", "vertical", "broad_jump", "three_cone", "short_shuttle", "bench_reps",
        "ngs_athleticism_score", "ngs_college_production_score", "ngs_final_score"]
X = cr[stop].copy()
# tracking features for every OL drill with 80+ OL
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
c = c[c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.map(pos).isin(["T", "G", "C"])].copy()
c["time"] = pd.to_datetime(c.time); c = c.sort_values(["event_id", "time"]); c["t"] = (c.time - c.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
nd = c.groupby("drill_name").nfl_id.nunique(); drills = nd[nd >= 80].index.tolist(); print("drills", dict(nd[drills]))
for d in drills:
    r = c[c.drill_name.eq(d)].groupby(["event_id", "nfl_id"]).agg(peak_speed=("s_sg", "max"), peak_accel=("a_sg", "max"), peak_decel=("a_sg", "min")).reset_index()
    r["mean_speed_6s"] = r.event_id.map(c[(c.drill_name.eq(d)) & (c.t <= 6)].groupby("event_id").s_sg.mean())
    pl = r.groupby("nfl_id")[["peak_speed", "peak_accel", "peak_decel", "mean_speed_6s"]].mean(); pl.columns = [f"{d.lower()}|{m}" for m in pl.columns]
    X = X.join(pl, how="left")
D = P[["poe_shrunk", "position", "snaps"]].join(X, how="left"); feats = [col for col in X.columns]
for col in feats: D[col] = D[col] - D.groupby("position")[col].transform("mean")
rows = []
for col in feats:
    q = D[[col, "poe_shrunk"]].dropna()
    if len(q) < 25 or q[col].std() == 0: continue
    r, p = stats.pearsonr(q[col], q.poe_shrunk); lo, hi = fisher_ci(r, len(q)); rows.append(dict(feature=col, n=len(q), r=r, lo=lo, hi=hi, p=p))
S = pd.DataFrame(rows); S["p_holm"] = multipletests(S.p, method="holm")[1]; S = S.sort_values("p")
S.round(4).to_csv(TABLES / "I_wide_screen.csv", index=False); print(len(S), "features screened"); print(S.head(10).round(3).to_string())
R = {"n_features": len(S), "n_p_below_0.05_uncorrected": int((S.p < .05).sum()), "expected_by_chance": float(.05 * len(S)), "min_p_holm": float(S.p_holm.min())}
a = S[S.feature == "arm_length"].iloc[0]; R["arm_length_named_hypothesis"] = dict(n=int(a.n), r=float(a.r), lo=float(a.lo), hi=float(a.hi), p=float(a.p))
# ridge prediction: standardise, mean-impute within fold, nested alpha, leave-one-out
Z = D[feats].copy(); Z = Z.loc[:, Z.notna().mean() > .7]; y = D.poe_shrunk.to_numpy(); n = len(D); pred = np.zeros(n)
for i in range(n):
    tr = np.arange(n) != i; mu = Z[tr].mean(); sd = Z[tr].std().replace(0, 1)
    Zi = ((Z - mu) / sd).fillna(0).to_numpy(); m = RidgeCV(alphas=np.logspace(0, 4, 20)).fit(Zi[tr], y[tr]); pred[i] = m.predict(Zi[~tr])[0]
R["ridge_loo"] = dict(n=n, n_features=Z.shape[1], r2=float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), r=float(np.corrcoef(pred, y)[0, 1]))
print(json.dumps(R, indent=1)); json.dump(R, open(TABLES / "I_wide_screen.json", "w"), indent=1)
