"""Per-player Combine tracking features (peak speed/accel/decel per drill, mean over reps)."""
from nf_common import *

ct = pd.read_parquet(CLEAN / "combine_tracking.parquet")
ct = ct[(ct.entity_type == "PLAYER") & (~ct.glitch_track.fillna(False))].copy()
g = ct.groupby(["nfl_id", "drill_name", "event_id"]).agg(
    peak_speed=("s_sg", "max"), peak_accel=("a_sg", "max"), peak_decel=("a_sg", "min"),
    n=("s_sg", "size")).reset_index()
rep = g.groupby(["nfl_id", "drill_name"]).agg(peak_speed=("peak_speed", "mean"), peak_accel=("peak_accel", "mean"),
                                              peak_decel=("peak_decel", "mean"), reps=("event_id", "nunique")).reset_index()
rep.to_parquet(OUT / "combine_feats_long.parquet")
g.to_parquet(OUT / "combine_feats_reps.parquet")
print(rep.groupby("drill_name").size().sort_values(ascending=False).head(15))
print(ct.glitch_track.value_counts(dropna=False))
