"""Is Tempo (turns per second in the wave drill) lateral speed, or a coach-set cadence?
Run: PYTHONPATH=. python idea2/story/story_tempo_check.py   Writes docs/story_numbers9.json"""
import json, runpy, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; g = runpy.run_path(str(ROOT/"idea2"/"story"/"story_dissect.py"))
w, S, Rp, Pl, pl, fisher = g["w"], g["S"], g["Rp"], g["Pl"], g["pl"], g["fisher_ci"]
def rc(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0, 1]; lo, hi = fisher(r, len(d)); return dict(r=round(float(r),3), lo=round(float(lo),3), hi=round(float(hi),3), n=len(d))
R = {}
# rep level: per-rep intervals between turns and mean shuffle speed / leg length
rows = []
for e, r in w.groupby("event_id"):
    t, x, y, s = r.t.to_numpy(), r.x.to_numpy(), r.y.to_numpy(), r.s_sg.to_numpy()
    if np.isnan(s).any(): continue
    ss = S[S.event_id == e].sort_values("t_trough")
    if len(ss) < 2: continue
    te = g["phase_end"](t, s); sh = (t <= te) & (t >= 0.5)
    if sh.sum() < 10: continue
    ax = 0 if np.ptp(x[sh]) >= np.ptp(y[sh]) else 1; pos = (x, y)[ax][sh]; step = np.abs(np.diff(pos)) / 0.1
    iv = np.diff(ss.t_trough.to_numpy())
    rows.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), n_turn=len(ss), dur=te - 0.5, iv_mean=iv.mean(), iv_sd=iv.std(), iv_min=iv.min(), iv_max=iv.max(),
                     lat_speed=step.mean(), lat_peak=np.percentile(step, 95), width=np.ptp(pos), leg=np.ptp(pos) / max(len(ss), 1)))
D = pd.DataFrame(rows).set_index("nfl_id"); D = D[~D.index.duplicated()]
D["pos"] = pl.nfl_position.reindex(D.index); D["cls"] = pl.draft_year.reindex(D.index)
D["tempo"] = D.n_turn / D.dur
R["n_reps"] = len(D); R["interval_s"] = dict(mean=float(D.iv_mean.mean()), sd_between_players=float(D.iv_mean.std()), cv_between=float(D.iv_mean.std()/D.iv_mean.mean()),
    within_rep_cv=float((D.iv_sd/D.iv_mean).mean()))
R["intervals_all_s"] = {str(k): int(v) for k, v in pd.Series(np.concatenate([np.diff(S[S.event_id==e].sort_values("t_trough").t_trough.to_numpy()) for e in D.event_id])).round(1).value_counts().sort_index().items() if v >= 5}
R["turns_per_rep"] = D.n_turn.value_counts().sort_index().to_dict()
R["by_class"] = D.groupby("cls")[["tempo","iv_mean","n_turn","dur","lat_speed","width"]].mean().round(3).to_dict("index")
# position-centered correlations of tempo with lateral speed measures
for c in ["tempo", "n_turn", "iv_mean", "lat_speed", "lat_peak", "width", "leg", "dur"]: D[c+"_c"] = D[c] - D.groupby("pos")[c].transform("mean")
for c in ["lat_speed","lat_peak","width","leg","dur","iv_mean"]: R["tempo_vs_"+c] = rc(D.tempo_c, D[c+"_c"])
R["n_turns_vs_lat_speed"] = rc(D.n_turn_c, D.lat_speed_c); R["n_turns_vs_lat_peak"] = rc(D.n_turn_c, D.lat_peak_c)
R["lat_speed_vs_weight"] = rc(D.lat_speed_c, pd.read_parquet(g["PQ"]/"nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id").combine_weight.reindex(D.index))
R["tempo_vs_weight"] = rc(D.tempo_c, pd.read_parquet(g["PQ"]/"nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id").combine_weight.reindex(D.index))
# does the wave-drill coach's cadence look fixed? share of players whose turn count is 2 or 3, spread of dur
R["dur_s"] = dict(mean=float(D.dur.mean()), sd=float(D.dur.std()))
json.dump(R, open(ROOT/"docs"/"story_numbers9.json","w"), indent=1, default=str)
print(json.dumps(R, indent=0, default=str)[:3500])
