"""Shared helpers for the new-framings OL/DL analyses (branch oline-new-framings).
Run scripts from the repo root. Everything here is exploratory unless a prespec says otherwise."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
CLEAN = ROOT / "data" / "processed" / "clean"
PQ = ROOT / "data" / "processed" / "parquet"
OUT = ROOT / "data" / "processed" / "newframings"; OUT.mkdir(parents=True, exist_ok=True)
TABLES = ROOT / "docs" / "newframings_tables"; TABLES.mkdir(parents=True, exist_ok=True)
KEYS = ["game_id", "play_id", "nfl_id"]
SEED = 2027
TRACK_COLS = ["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "s_sg", "a_sg", "o", "dir", "event", "glitch_track"]


def load_tracks(ids: pd.DataFrame, seasons=(2023, 2024, 2025), tmin=-0.5, tmax=3.0) -> pd.DataFrame:
    """Snap-aligned tracking rows (t in seconds from ball_snap) for the player-plays in `ids` (KEYS cols)."""
    out = []
    for s in seasons:
        t = pd.read_parquet(CLEAN / f"game_tracking_{s}.parquet", columns=TRACK_COLS + ["play_direction"])
        t = t.merge(ids[KEYS].drop_duplicates(), on=KEYS)
        t["time"] = pd.to_datetime(t["time"])
        sn = t[t.event == "ball_snap"].groupby(KEYS).time.first().rename("ts").reset_index()
        t = t.merge(sn, on=KEYS)
        t["t"] = (t.time - t.ts).dt.total_seconds()
        t = t[t.t.between(tmin, tmax)].drop(columns=["time", "ts"])
        t["season"] = s
        out.append(t)
    return pd.concat(out, ignore_index=True)


def zc(x):
    x = pd.Series(x, dtype=float)
    return (x - x.mean()) / x.std(ddof=1)


def perm_p_corr(x, y, groups=None, n=2000, seed=SEED):
    """Two-sided permutation p for Pearson r, permuting x within groups (or globally)."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float); y = np.asarray(y, float)
    r0 = np.corrcoef(x, y)[0, 1]
    g = np.zeros(len(x), int) if groups is None else pd.factorize(pd.Series(groups))[0]
    idx = [np.where(g == k)[0] for k in np.unique(g)]
    cnt = 0
    for _ in range(n):
        xp = x.copy()
        for i in idx:
            xp[i] = x[rng.permutation(i)]
        if abs(np.corrcoef(xp, y)[0, 1]) >= abs(r0) - 1e-12:
            cnt += 1
    return r0, (cnt + 1) / (n + 1)


def boot_ci_corr(x, y, n=2000, seed=SEED, strata=None):
    rng = np.random.default_rng(seed); x = np.asarray(x, float); y = np.asarray(y, float)
    rs = []
    for _ in range(n):
        i = rng.integers(0, len(x), len(x)); rs.append(np.corrcoef(x[i], y[i])[0, 1])
    return tuple(np.percentile(rs, [2.5, 97.5]))
