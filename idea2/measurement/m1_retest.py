"""Q1 and Q2: rep structure of the OL Combine drills, and test-retest where a player has two reps."""
import json
from mcommon import *
plt = style()

pl = players(); olids = pl[pl.nfl_position.isin(["T", "G", "C"])]
c = tracking(("T", "G", "C"))
# ---------- Q1 coverage ----------
ev = c.groupby(["drill_name", "nfl_id", "event_id"]).size().reset_index().drop(columns=0)
per = ev.groupby(["drill_name", "nfl_id"]).size().rename("reps").reset_index()
cov = per.groupby("drill_name").agg(players=("nfl_id", "nunique"), mean_reps=("reps", "mean"),
                                      two_plus=("reps", lambda x: int((x >= 2).sum()))).reset_index()
cov["share_two_plus"] = (cov.two_plus / cov.players).round(2)
cov = cov.sort_values("players", ascending=False)
cov.to_csv(MT / "M1_coverage.csv", index=False)
print(cov.to_string(index=False))

# ---------- rep-level metrics ----------
def first_cross(t, v, thr, i0=0):
    k = np.flatnonzero(v[i0:] >= thr)
    if not len(k): return np.nan
    k = k[0] + i0
    if k == i0: return t[k]
    return t[k - 1] + (thr - v[k - 1]) / (v[k] - v[k - 1]) * (t[k] - t[k - 1])

rows = []
for e, r in c[c.drill_name.eq("FORTY_YARD_DASH")].groupby("event_id"):
    t, s, a, x = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(), r.x.to_numpy()
    i0 = np.flatnonzero(s >= 0.5); i0 = i0[0] if len(i0) else 0
    d = np.abs(x - x[i0])
    rows.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), t0=r.time.iloc[0],
                     t10=first_cross(t, d, 10, i0) - t[i0], t20=first_cross(t, d, 20, i0) - t[i0], t30=first_cross(t, d, 30, i0) - t[i0],
                     t40=first_cross(t, d, 40, i0) - t[i0], peak_speed=s.max(), peak_accel=a.max(),
                     peak_accel_1s=a[(t >= t[i0]) & (t < t[i0] + 1.0)].max(), n_frames=len(t)))
F = pd.DataFrame(rows); F["fly_10_30"] = F.t30 - F.t10
rows = []
for e, r in c[c.drill_name.eq("PASS_RUSH_DROP")].groupby("event_id"):
    t, s, a, x, y = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(), r.x.to_numpy(), r.y.to_numpy()
    i0 = np.flatnonzero(s >= 0.5); i0 = i0[0] if len(i0) else 0
    rows.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), t0=r.time.iloc[0], peak_speed=s.max(),
                     peak_accel_1s=a[(t >= t[i0]) & (t < t[i0] + 1.0)].max(), peak_accel_05=a[(t >= t[i0]) & (t < t[i0] + 0.5)].max(),
                     duration=t[-1] - t[i0], depth=x[0] - x.min(), y_shift=y[-1] - y[0], attempt=int(r.attempt.iloc[0])))
D = pd.DataFrame(rows)
for name, df in (("forty", F), ("drop", D)):
    df["rep"] = df.sort_values("t0").groupby("nfl_id").cumcount() + 1
    df.to_parquet(OUT / f"reps_{name}.parquet")
print("drop y_shift by rep:\n", D.groupby("rep").y_shift.describe().round(2))
print("drop attempt vs rep:\n", pd.crosstab(D.rep, D.attempt))

# ---------- Q2 test-retest ----------
res = {}
def tr(df, col, label):
    w = df[df.rep <= 2].pivot(index="nfl_id", columns="rep", values=col).dropna()
    a, b = w[1].to_numpy(), w[2].to_numpy()
    st = retest_stats(a, b)
    lo, hi = boot_ci(lambda i: retest_stats(a[i], b[i])["icc_a"], len(a))
    st.update(icc_a_lo=float(lo), icc_a_hi=float(hi), metric=label, mdc95_pct_of_sd=float(st["mdc95"] / st["sd_single"]))
    res[label] = st
    return st
for col in ["t10", "t20", "t30", "fly_10_30", "t40", "peak_speed", "peak_accel_1s", "peak_accel"]:
    tr(F, col, f"forty|{col}")
# The two pass-rush-drop reps go to opposite sides (rep 1 mostly to -y, rep 2 to +y): not replicates.
# Pair each player's -y rep with the +y rep and call it cross-side agreement.
D["side"] = np.where(D.y_shift < 0, "L", "R")
Dp = D.sort_values("t0").drop_duplicates(["nfl_id", "side"]).copy(); Dp["rep"] = Dp.side.map({"L": 1, "R": 2})
print("pass-rush drop: reps per player by side", D.groupby("nfl_id").side.nunique().value_counts().to_dict())
for col in ["peak_speed", "peak_accel_05", "peak_accel_1s", "duration", "depth"]:
    tr(Dp, col, f"drop_cross_side|{col}")
# stopwatch 40 vs sensor 40 (rep mean)
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet")[["nfl_id", "forty", "ten_yd_split"]]
Fm = F.groupby("nfl_id")[["t10", "t40", "peak_speed"]].mean().join(cr.set_index("nfl_id"), how="inner").dropna()
res["stopwatch_vs_sensor_40"] = dict(n=len(Fm), r=float(Fm.t40.corr(Fm.forty)), mean_diff=float((Fm.t40 - Fm.forty).mean()),
                                     sd_diff=float((Fm.t40 - Fm.forty).std()), r10=float(Fm.t10.corr(Fm.ten_yd_split)),
                                     mean_diff10=float((Fm.t10 - Fm.ten_yd_split).mean()))
# systematic rep effects by class
Fc = F.merge(olids[["nfl_id", "draft_year"]], on="nfl_id"); Dc = D.merge(olids[["nfl_id", "draft_year"]], on="nfl_id")
res["rep_effect_forty_t40"] = {str(k): float(v) for k, v in
                               Fc[Fc.rep <= 2].pivot_table(index="nfl_id", columns="rep", values="t40").dropna().diff(axis=1)[2].groupby(
                                   Fc.drop_duplicates("nfl_id").set_index("nfl_id").draft_year).mean().items()}
json.dump(res, open(MT / "M2_retest.json", "w"), indent=1, default=float)
T = pd.DataFrame(res).T if False else pd.DataFrame([v for k, v in res.items() if "metric" in v])
T = T[["metric", "n", "icc_a", "icc_a_lo", "icc_a_hi", "icc_c", "r", "sem", "mdc95", "mean_diff", "sd_single", "mdc95_pct_of_sd"]].round(3)
T.to_csv(MT / "M2_retest.csv", index=False); print(T.to_string(index=False))
print({k: v for k, v in res.items() if "metric" not in v})
