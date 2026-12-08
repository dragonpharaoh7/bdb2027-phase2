"""Shared helpers for the Phase 3 OL analyses (POE validation, wave subreps, link).

All paths are relative to the repo root. Run scripts from the repo root:
    python idea2/phase3/a_validate_poe.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
CLEAN = ROOT / "data" / "processed" / "clean"
PQ = ROOT / "data" / "processed" / "parquet"
OUT = ROOT / "data" / "processed" / "phase3"
OUT.mkdir(parents=True, exist_ok=True)
TABLES = ROOT / "docs" / "phase3_tables"
TABLES.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "figures" / "phase3"
FIG.mkdir(parents=True, exist_ok=True)

KEYS = ["game_id", "play_id", "nfl_id"]
MIN_PLAYS = 100
SEED = 2027
IU_RED, INK, MUTED, RULE = "#990000", "#0E1825", "#75838F", "#E2E7E9"

# Frozen expected-pressure specification (see docs/oline-prespec.md)
EXP_FORM = "y ~ bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight"


def load_snaps(drop_zero_rush: bool = True) -> pd.DataFrame:
    """Regular-season OL pass-block snaps with no pressure inside the 1.5 s set window."""
    f = pd.read_parquet(CLEAN / "ol_passset_features.parquet")
    pp = pd.read_parquet(
        CLEAN / "player_play.parquet",
        columns=KEYS + ["time_to_pressure_allowed", "peak_pressure_probability_allowed", "team_abbr"],
    )
    f = f.merge(pp, on=KEYS, how="left")
    f = f[~(f["time_to_pressure_allowed"] <= 1.5)].copy()
    f["y"] = f["pressure_allowed"].astype(int)
    f["dbc"] = f["dropback_duration"].clip(upper=6.0)   # dropbacks over 6 s are rare; cap for the spline
    f["rush"] = f["pass_rushers_encountered"].clip(upper=2).astype(int).astype(str)
    if drop_zero_rush:
        f = f[f["rush"] != "0"].copy()
    return f.reset_index(drop=True)


def fit_expected(train: pd.DataFrame, form: str = EXP_FORM):
    return smf.logit(form, train).fit(disp=0)


def logloss(y, p, eps=1e-6):
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def spearman_brown(r, k=2):
    return k * r / (1 + (k - 1) * r)


def fisher_ci(r, n, z=1.96):
    zz, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    return tuple(np.tanh([zz - z * se, zz + z * se]))


def names() -> pd.DataFrame:
    return pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet",
                           columns=["nfl_id", "display_name", "draft_year"])
