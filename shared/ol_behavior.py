"""Own-track behavior features for OL pass sets (docs/oline-behavior-prespec.md).

Input: the 1.5 s pass-set window (ol_passset_window.parquet; t -0.3..1.5 s, 10 Hz).
Only the tracked Combine-cohort players exist in game tracking (no defenders, no ball), so every
feature is own-track or pair geometry between two tracked linemen.
"""
import numpy as np
import pandas as pd

KEYS = ["game_id", "play_id", "nfl_id"]
SINGLE = ["depth_early", "depth_late_rate", "anchor_speed", "decel_ratio",
          "lateral_drift", "path_eff", "getoff_latency"]
PAIR = ["gap_change", "depth_stagger", "pair_sync"]
ADJ_GAP = 2.2      # yd; adjacent pair = lateral gap at snap below this (bimodal gap, hole at 2.0-2.5)


def _wide(w: pd.DataFrame, col: str) -> pd.DataFrame:
    return w.pivot_table(index=KEYS, columns="t", values=col, aggfunc="first")


def single_features(w: pd.DataFrame) -> pd.DataFrame:
    X, Y, S = _wide(w, "x"), _wide(w, "y"), _wide(w, "s_sg")
    pre = [c for c in X.columns if c < 0]
    x0, y0 = X[pre].mean(axis=1), Y[pre].mean(axis=1)
    cols = [c for c in X.columns if c >= 0]
    d = (-X[cols].sub(x0, axis=0))            # depth, positive = backward
    lat = Y[cols].sub(y0, axis=0)
    r = lambda c: round(c, 1)
    out = pd.DataFrame(index=X.index)
    out["x0"], out["y0"] = x0, y0
    out["depth_early"] = d[r(0.7)]
    out["depth_late_rate"] = (d[r(1.5)] - d[r(1.0)]) / 0.5
    late = [c for c in cols if 1.1 - 1e-9 <= c <= 1.5 + 1e-9]
    out["anchor_speed"] = S[late].mean(axis=1)
    peak = S[cols].max(axis=1)
    out["decel_ratio"] = (out["anchor_speed"] / peak).where(peak >= 1.0)
    out["lateral_drift"] = lat[r(1.5)].abs()
    dx, dy = np.diff(X[cols].values, axis=1), np.diff(Y[cols].values, axis=1)
    path = np.hypot(dx, dy).sum(axis=1)
    disp = np.hypot(X[r(1.5)] - X[r(0.0)], Y[r(1.5)] - Y[r(0.0)]).values
    out["path_eff"] = pd.Series(np.where(path > 0.5, disp / np.where(path > 0, path, np.nan), np.nan), index=X.index)
    hit = (d[cols] >= 0.5).values
    first = np.where(hit.any(axis=1), np.array(cols)[hit.argmax(axis=1)], 1.5)
    out["getoff_latency"] = first
    out["depth_1p5"] = d[r(1.5)]
    return out.reset_index()


def pair_features(w: pd.DataFrame, sf: pd.DataFrame) -> pd.DataFrame:
    """One row per (game, play, nfl_id) = mean over that player's adjacent-pair snaps (n_pairs too)."""
    X, Y = _wide(w, "x"), _wide(w, "y")
    X.columns = [round(c, 1) for c in X.columns]
    Y.columns = [round(c, 1) for c in Y.columns]
    base = sf[KEYS + ["x0", "y0"]].set_index(KEYS)
    D = -X.sub(base["x0"], axis=0)
    ts = [round(t, 1) for t in np.arange(0.5, 1.51, 0.1)]
    tab = pd.DataFrame({"y0": base["y0"], "d15": D[1.5], "yg0": Y[0.0], "yg15": Y[1.5]})
    for t in ts:
        tab[f"d{t}"] = D[t]
    tab = tab.reset_index()
    m = tab.merge(tab, on=["game_id", "play_id"], suffixes=("_a", "_b"))
    m = m[(m.nfl_id_a < m.nfl_id_b) & ((m.y0_a - m.y0_b).abs() < ADJ_GAP)]
    f = pd.DataFrame({"game_id": m.game_id, "play_id": m.play_id, "a": m.nfl_id_a, "b": m.nfl_id_b})
    f["gap_change"] = (m.yg15_a - m.yg15_b).abs() - (m.yg0_a - m.yg0_b).abs()
    f["depth_stagger"] = (m.d15_a - m.d15_b).abs()
    f["pair_sync"] = np.mean([(m[f"d{t}_a"] - m[f"d{t}_b"]).abs() for t in ts], axis=0)
    long = pd.concat([f.rename(columns={"a": "nfl_id"}).drop(columns="b"),
                      f.rename(columns={"b": "nfl_id"}).drop(columns="a")], ignore_index=True)
    return long
