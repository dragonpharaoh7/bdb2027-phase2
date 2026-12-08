"""Sanity tests for shared/ol_behavior.py on synthetic tracks. Run: python idea2/behavior/test_ol_behavior.py"""
import numpy as np, pandas as pd
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from shared.ol_behavior import single_features, pair_features

def track(pid, y0, back_speed, stop_at=None, play=1):
    t = np.round(np.arange(-0.3, 1.51, 0.1), 1)
    depth = np.where(t < 0, 0, back_speed * t)
    if stop_at is not None:
        depth = np.where(t > stop_at, back_speed * stop_at, depth)
    x = 50 - depth; s = np.abs(np.gradient(depth, 0.1))
    return pd.DataFrame(dict(game_id=1, play_id=play, nfl_id=pid, t=t, x=x, y=y0, s_sg=s))

def test_depth_and_anchor():
    w = pd.concat([track(1, 20, 3.0), track(2, 22, 3.0, stop_at=0.8)])
    f = single_features(w).set_index("nfl_id")
    assert abs(f.loc[1, "depth_early"] - 2.1) < 1e-6          # 3 yd/s * 0.7 s
    assert f.loc[2, "anchor_speed"] < 0.1 < f.loc[1, "anchor_speed"]   # anchored lineman stops
    assert f.loc[2, "depth_late_rate"] < f.loc[1, "depth_late_rate"]
    assert f.loc[1, "lateral_drift"] == 0 and abs(f.loc[1, "path_eff"] - 1) < 1e-6
    assert f.loc[1, "getoff_latency"] <= 0.2                   # 0.5 yd reached by t=0.2 at 3 yd/s

def test_pair_adjacency():
    w = pd.concat([track(1, 20, 3.0), track(2, 21.5, 2.0), track(3, 26.0, 3.0)])   # 3 is not adjacent (gap 4.5+)
    f = single_features(w); p = pair_features(w, f)
    assert set(p.nfl_id) == {1, 2}
    assert abs(p.depth_stagger.iloc[0] - 1.5) < 1e-6          # 4.5 vs 3.0 yd depth at 1.5 s
    assert abs(p.gap_change.iloc[0]) < 1e-9

if __name__ == "__main__":
    test_depth_and_anchor(); test_pair_adjacency(); print("ok")
