"""Build player-level tables. Design-stage only: reliability of each side separately, counts. No Combine-to-game relation."""
from lcommon import *
import json

pl = players()
fr = forty_reps(); fr.to_parquet(OUT / "forty_reps.parquet")
gp = game_play_peaks(); gp.to_parquet(OUT / "game_play_peaks.parquet")
print("40 reps", len(fr), "players", fr.nfl_id.nunique(), "| game player-plays", len(gp), "players", gp.nfl_id.nunique())
print(fr.groupby("attempt").size().head())
print(fr.len_yd.describe())
print(gp.vmax.describe())
