"""Block B extra (post hoc, labeled exploratory): wave drill metrics shift by Combine class.
Reliability with and without removing the class offset."""
import json, numpy as np, pandas as pd
from common import *
S = pd.read_parquet(OUT / "wave_subreps.parquet")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "draft_year"]).set_index("nfl_id")
S = S.join(pl, on="nfl_id")
tab = S.groupby("draft_year")[["push", "entry", "brake"]].agg(["mean", "std"]).round(2); tab["subreps"] = S.groupby("draft_year").size()
tab["players"] = S.groupby("draft_year").nfl_id.nunique(); tab.to_csv(TABLES / "B2_class_shift.csv"); print(tab)
# same drill, whole-clip stats: sprint run-out speed by class (is it the drill pace or the athletes?)
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
w = c[c.drill_name.eq("FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE") & c.entity_type.eq("PLAYER") & ~c.glitch_track]
rep = w.groupby(["event_id", "nfl_id", "draft_year"]).agg(peak_speed=("s_sg", "max"), n=("s_sg", "size")).reset_index()
print(rep.groupby("draft_year").agg(peak_speed=("peak_speed", "mean"), frames=("n", "mean"), reps=("n", "size")).round(2))
rep.groupby("draft_year").agg(peak_speed=("peak_speed", "mean"), frames=("n", "mean"), reps=("n", "size")).round(2).to_csv(TABLES / "B2_wave_clip_by_class.csv")
# 40-yard peak speed by class for the same OL (athlete quality check)
f40 = c[c.drill_name.eq("FORTY_YARD_DASH") & c.entity_type.eq("PLAYER") & ~c.glitch_track].merge(
    pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "nfl_position"]), on="nfl_id")
f40 = f40[f40.nfl_position.isin(["T", "G", "C"])].groupby(["event_id", "draft_year"]).s_sg.max().reset_index()
print(f40.groupby("draft_year").s_sg.agg(["mean", "size"]).round(2)); f40.groupby("draft_year").s_sg.agg(["mean", "size"]).round(2).to_csv(TABLES / "B2_forty_by_class.csv")
out = {}
for col in ["push", "brake", "entry"]:
    S[col + "_cc"] = S[col] - S.groupby(["pos", "draft_year"])[col].transform("mean")
    for cc, tag in [(col, "position_only"), (col + "_cc", "position_and_class")]:
        a, b = [], []
        for nid, g in S.groupby("nfl_id"):
            g = g.sort_values("t_trough")
            if len(g) < 2: continue
            h = len(g) // 2; a.append(g.iloc[:h][cc].mean()); b.append(g.iloc[len(g) - h:][cc].mean())
        r = np.corrcoef(a, b)[0, 1]; out[f"{col}|{tag}"] = dict(n=len(a), r=float(r), rel=float(spearman_brown(r)))
print(json.dumps(out, indent=1)); json.dump(out, open(TABLES / "B2_results.json", "w"), indent=1)
