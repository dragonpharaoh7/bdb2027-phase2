"""Exploratory (labeled): which summaries of the same traces are reliable? Speed- and distance-based vs acceleration-based.
Reliability designs: 40 and pass-rush drop use two reps (40: rep 1 vs 2; drop: left vs right side); wave and mirror use
first vs second half of the shuffle phase inside the single rep, centered on position and class, Spearman-Brown to the full measure."""
import json
from mcommon import *

pl = players().set_index("nfl_id")
res = []
def add(drill, metric, a, b, design, adj_cls=False, ids=None):
    a, b = np.asarray(a, float), np.asarray(b, float); m = ~(np.isnan(a) | np.isnan(b)); a, b = a[m], b[m]
    r = np.corrcoef(a, b)[0, 1]
    if "ICC" in design:
        rel = retest_stats(a, b)["icc_a"]; lo, hi = boot_ci(lambda i: retest_stats(a[i], b[i])["icc_a"], len(a), B=1000)
    else:
        rel = spearman_brown(r); lo, hi = boot_ci(lambda i: spearman_brown(np.corrcoef(a[i], b[i])[0, 1]), len(a), B=1000)
    res.append(dict(drill=drill, metric=metric, design=design, n=len(a), r_halves=r, reliability=rel, lo=lo, hi=hi,
                    family="acceleration" if "accel" in metric else "speed/distance/time"))

# 40: two reps
c = tracking(("T", "G", "C"), ["FORTY_YARD_DASH"])
rows = []
for e, r in c.groupby("event_id"):
    t, s, a, x = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(), r.x.to_numpy()
    i0 = np.flatnonzero(s >= 0.5); i0 = i0[0] if len(i0) else 0
    def at(sec, v): 
        k = np.flatnonzero(t >= t[i0] + sec); return v[k[0]] if len(k) else np.nan
    rows.append(dict(nfl_id=int(r.nfl_id.iloc[0]), t0=r.time.iloc[0], speed_1s=at(1.0, s), speed_2s=at(2.0, s), dist_2s=abs(at(2.0, x) - x[i0]),
                     dist_3s=abs(at(3.0, x) - x[i0]), peak_speed=s.max(), peak_accel=a.max(), mean_accel_0_2s=np.nanmean(a[(t >= t[i0]) & (t < t[i0] + 2.0)])))
F = pd.DataFrame(rows); F["rep"] = F.sort_values("t0").groupby("nfl_id").cumcount() + 1
for col in ["speed_1s", "speed_2s", "dist_2s", "dist_3s", "peak_speed", "peak_accel", "mean_accel_0_2s"]:
    w = F[F.rep <= 2].pivot(index="nfl_id", columns="rep", values=col).dropna(); add("40-yard dash", col, w[1], w[2], "rep 1 vs rep 2 (ICC)")
# pass-rush drop: left vs right
c = tracking(("T", "G", "C"), ["PASS_RUSH_DROP"]); rows = []
for e, r in c.groupby("event_id"):
    t, s, a, x, y = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(), r.x.to_numpy(), r.y.to_numpy()
    i0 = np.flatnonzero(s >= 0.5); i0 = i0[0] if len(i0) else 0
    def at(sec, v):
        k = np.flatnonzero(t >= t[i0] + sec); return v[k[0]] if len(k) else np.nan
    dep = x[0] - x
    k3 = np.flatnonzero(dep >= 3.0)
    rows.append(dict(nfl_id=int(r.nfl_id.iloc[0]), t0=r.time.iloc[0], side="L" if y[-1] - y[0] < 0 else "R", speed_1s=at(1.0, s), speed_1_5s=at(1.5, s),
                     dist_1_5s=np.hypot(at(1.5, x) - x[i0], at(1.5, y) - y[i0]), time_to_3yd=(t[k3[0]] - t[i0]) if len(k3) else np.nan, peak_speed=s.max(),
                     peak_accel_05=a[(t >= t[i0]) & (t < t[i0] + 0.5)].max(), mean_speed_2s=s[(t >= t[i0]) & (t < t[i0] + 2.0)].mean()))
D = pd.DataFrame(rows).sort_values("t0").drop_duplicates(["nfl_id", "side"])
for col in ["speed_1s", "speed_1_5s", "dist_1_5s", "time_to_3yd", "mean_speed_2s", "peak_speed", "peak_accel_05"]:
    w = D.pivot(index="nfl_id", columns="side", values=col).dropna(); add("pass-rush drop", col, w["L"], w["R"], "left vs right (ICC, cross-side)")
# wave and mirror: halves of the shuffle phase
for drill, nm in ((WAVE, "wave drill"), (MIRROR, "mirror drill")):
    c = tracking(("T", "G", "C"), [drill]); rows = []
    for e, r in c.groupby("event_id"):
        t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(); y = r.y.to_numpy(); x = r.x.to_numpy()
        if np.isnan(s).any(): continue
        te = phase_end(t, s); m = (t >= 0.6) & (t <= te); mid = 0.6 + (te - 0.6) / 2
        h1, h2 = m & (t < mid), m & (t >= mid)
        if h1.sum() < 8 or h2.sum() < 8: continue
        rec = dict(nfl_id=int(r.nfl_id.iloc[0]))
        for k, h in (("1", h1), ("2", h2)):
            rec["mean_speed_" + k] = s[h].mean(); rec["peak_speed_" + k] = s[h].max(); rec["peak_accel_" + k] = a[h].max()
            rec["mean_abs_accel_" + k] = np.abs(a[h]).mean(); rec["path_" + k] = np.hypot(np.diff(x[h]), np.diff(y[h])).sum() / max(h.sum() / HZ, 1e-9)
            rec["top3_accel_" + k] = np.sort(a[h])[-3:].mean()
        rows.append(rec)
    W = pd.DataFrame(rows).join(pl[["nfl_position", "draft_year"]], on="nfl_id"); W["pc"] = W.nfl_position + W.draft_year.astype(str)
    for col in ["mean_speed", "peak_speed", "path", "peak_accel", "top3_accel", "mean_abs_accel"]:
        a_ = W[col + "_1"] - W.groupby("pc")[col + "_1"].transform("mean"); b_ = W[col + "_2"] - W.groupby("pc")[col + "_2"].transform("mean")
        add(nm, col, a_, b_, "first vs second half of shuffle (SB, pos+class centered)")
R = pd.DataFrame(res); R.to_csv(MT / "M6_alternatives.csv", index=False)
print(R.round(3).to_string(index=False))
