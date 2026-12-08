"""Shared helpers for the Phase 3 leads study (Combine 40 translation, five position groups).
Run scripts from the repo root:  python idea2/leads/l1_build.py
Pre-spec: docs/phase3-leads-prespec.md (written before any Combine-to-game relation was computed)."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
CLEAN = ROOT / "data" / "processed" / "clean"
PQ = ROOT / "data" / "processed" / "parquet"
OUT = ROOT / "data" / "processed" / "leads"; OUT.mkdir(parents=True, exist_ok=True)
TABLES = ROOT / "docs" / "leads_tables"; TABLES.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "figures" / "leads"; FIG.mkdir(parents=True, exist_ok=True)
SEED = 2027
KEYS = ["game_id", "play_id", "nfl_id"]
IU_RED, INK, MUTED, RULE = "#990000", "#0E1825", "#75838F", "#E2E7E9"
GROUPS = ["WR", "TE", "DB", "OL", "DL"]
FORTY = "FORTY_YARD_DASH"
warnings.filterwarnings("ignore")


def spearman_brown(r, k=2):
    return k * r / (1 + (k - 1) * r)


def fisher_ci(r, n, z=1.96):
    zz, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    return tuple(np.tanh([zz - z * se, zz + z * se]))


def zc(x):
    x = pd.Series(x, dtype=float)
    return (x - x.mean()) / x.std(ddof=1)


def players() -> pd.DataFrame:
    p = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet",
                        columns=["nfl_id", "display_name", "nfl_position", "draft_overall_pick"])
    r = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet")
    return r.merge(p, on="nfl_id", how="left").rename(columns={"combine_position": "grp"})


def reg_game_ids() -> set:
    g = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet", columns=["game_id", "season_type"])
    return set(g.loc[g.season_type == "REG", "game_id"])


def forty_reps() -> pd.DataFrame:
    """One row per 40-yard-dash rep: peak speed, peak acceleration, time to 10 yd and to 40 yd (tracking), all from SG-smoothed s."""
    c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
    c = c[c.entity_type.eq("PLAYER") & c.drill_name.eq(FORTY) & ~c.glitch_track].copy()
    c["time"] = pd.to_datetime(c.time)
    c = c.sort_values(["event_id", "time"])
    c["t"] = (c.time - c.groupby("event_id").time.transform("first")).dt.total_seconds()
    rows = []
    for e, r in c.groupby("event_id"):
        if len(r) < 40 or r.s_sg.isna().any():
            continue
        x0 = r.x.iloc[0]
        dist = (r.x - x0).abs().to_numpy()
        t = r.t.to_numpy()
        rows.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), attempt=int(r.attempt.iloc[0]),
                         peak_speed=r.s_sg.max(), peak_accel=r.a_sg.max(),
                         len_yd=dist.max()))
    return pd.DataFrame(rows)


def game_play_peaks(seasons=(2023, 2024, 2025)) -> pd.DataFrame:
    """One row per regular-season player-play: peak SG speed over the whole tracked play, peak accel in first 1.5 s after snap."""
    reg = reg_game_ids(); out = []
    for s in seasons:
        t = pd.read_parquet(CLEAN / f"game_tracking_{s}.parquet",
                            columns=KEYS + ["time", "s_sg", "a_sg", "event", "glitch_track"])
        t = t[t.game_id.isin(reg)]
        t = t[~t.glitch_track]
        t["time"] = pd.to_datetime(t.time)
        sn = t[t.event == "ball_snap"].groupby(KEYS).time.first().rename("ts").reset_index()
        t = t.merge(sn, on=KEYS)
        t["t"] = (t.time - t.ts).dt.total_seconds()
        a = t[t.t >= 0]
        agg = a.groupby(KEYS).agg(vmax=("s_sg", "max"), n_after=("s_sg", "size")).reset_index()
        b = a[a.t <= 1.5].groupby(KEYS).agg(amax15=("a_sg", "max"), v15=("s_sg", "max")).reset_index()
        agg = agg.merge(b, on=KEYS, how="left"); agg["season"] = s
        out.append(agg)
    return pd.concat(out, ignore_index=True)
