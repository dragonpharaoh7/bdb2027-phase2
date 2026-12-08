"""Q4b: where does the wave class shift come from? Shuffle-phase geometry by class, and control measures (40, size)."""
import json
from scipy import stats
from mcommon import *

pl = players()
rows = []
for drill, nm in ((WAVE, "wave"), (MIRROR, "mirror")):
    for e, r in tracking(("T", "G", "C"), [drill]).groupby("event_id"):
        t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(); x, y = r.x.to_numpy(), r.y.to_numpy()
        if np.isnan(s).any(): continue
        te = phase_end(t, s); m = t <= te
        pk, _ = find_peaks(-np.where(m, s, 9.0), height=-1.2, distance=8); pk = [i for i in pk if 0.6 <= t[i] <= te - 0.3]
        step = np.hypot(np.diff(x[m]), np.diff(y[m]))
        # lateral turnaround positions: y at troughs
        rows.append(dict(drill=nm, nfl_id=int(r.nfl_id.iloc[0]), shuffle_dur=te, shuffle_path=step.sum(), y_range=np.ptp(y[m]), x_range=np.ptp(x[m]),
                         shuffle_mean_speed=s[m].mean(), shuffle_peak_speed=s[m].max(), shuffle_peak_accel=a[m].max(), n_troughs=len(pk),
                         trough_rate=len(pk) / max(te, 1e-9), clip_len=t[-1], post_len=t[-1] - te, runout_peak=s[~m].max() if (~m).any() else np.nan,
                         trough_speed_mean=np.mean([s[i] for i in pk]) if pk else np.nan))
G = pd.DataFrame(rows).merge(pl[["nfl_id", "draft_year", "nfl_position", "combine_weight", "combine_height", "forty", "ten_yd_split"]], on="nfl_id")
G.to_parquet(OUT / "wave_mirror_geometry.parquet")
cols = ["shuffle_dur", "shuffle_path", "y_range", "x_range", "shuffle_mean_speed", "shuffle_peak_speed", "shuffle_peak_accel", "n_troughs", "trough_rate",
        "clip_len", "post_len", "runout_peak", "trough_speed_mean"]
out = []
for nm, g in G.groupby("drill"):
    for c in cols:
        grs = [g[g.draft_year == y][c].dropna().to_numpy() for y in (2023, 2024, 2025)]
        F, p = stats.f_oneway(*grs)
        out.append(dict(drill=nm, desc=c, m23=grs[0].mean(), m24=grs[1].mean(), m25=grs[2].mean(), sd=g[c].std(), d_25_23=(grs[2].mean() - grs[0].mean()) / g[c].std(), p=p))
W = pd.DataFrame(out); W.to_csv(MT / "M4b_wave_mirror_geometry.csv", index=False)
print(W.round(3).to_string(index=False))
# controls by class (OL, one row per player)
P = pl[pl.nfl_position.isin(["T", "G", "C"])]
ctl = []
for c in ["combine_weight", "combine_height", "forty", "ten_yd_split", "vertical", "broad_jump", "arm_length"]:
    grs = [P[P.draft_year == y][c].dropna().to_numpy() for y in (2023, 2024, 2025)]
    F, p = stats.f_oneway(*grs); ctl.append(dict(measure=c, n=[len(z) for z in grs], m23=grs[0].mean(), m24=grs[1].mean(), m25=grs[2].mean(), sd=P[c].std(), d_25_23=(grs[2].mean() - grs[0].mean()) / P[c].std(), p=p))
f = pd.read_parquet(OUT / "reps_forty.parquet").groupby("nfl_id")[["t10", "t30", "fly_10_30", "peak_speed", "peak_accel"]].mean().join(P.set_index("nfl_id").draft_year, how="inner")
for c in ["t10", "t30", "fly_10_30", "peak_speed", "peak_accel"]:
    grs = [f[f.draft_year == y][c].dropna().to_numpy() for y in (2023, 2024, 2025)]
    F, p = stats.f_oneway(*grs); ctl.append(dict(measure="sensor_40_" + c, n=[len(z) for z in grs], m23=grs[0].mean(), m24=grs[1].mean(), m25=grs[2].mean(), sd=f[c].std(), d_25_23=(grs[2].mean() - grs[0].mean()) / f[c].std(), p=p))
CT = pd.DataFrame(ctl); CT.to_csv(MT / "M4c_controls_by_class.csv", index=False); print(CT.round(3).to_string(index=False))
