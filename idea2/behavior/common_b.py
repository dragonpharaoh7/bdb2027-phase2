"""Shared loader for the OL behavior-feature analyses (prespec: docs/oline-behavior-prespec.md)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import *            # noqa: F401,F403  (paths, load_snaps, fit_expected, EXP_FORM, logloss, ...)
from shared.ol_behavior import single_features, pair_features, SINGLE, PAIR, KEYS   # noqa: F401

BOUT = OUT.parent / "behavior"; BOUT.mkdir(parents=True, exist_ok=True)
BTAB = ROOT / "docs" / "behavior_tables"; BTAB.mkdir(parents=True, exist_ok=True)
BFIG = ROOT / "figures" / "behavior"; BFIG.mkdir(parents=True, exist_ok=True)
CTX = "C(nfl_position) + short_dropback.astype(int) + C(season) + play_action"


def build_snap_table() -> pd.DataFrame:
    w = pd.read_parquet(CLEAN / "ol_passset_window.parquet")
    sf = single_features(w)
    pf = pair_features(w, sf)
    pfm = pf.groupby(["game_id", "play_id", "nfl_id"]).mean().reset_index()
    pa = (w[w.event == "play_action"][KEYS].drop_duplicates().assign(play_action=1))
    snaps = load_snaps()
    d = (snaps.merge(sf.drop(columns=["x0", "y0"]), on=KEYS, how="left")
              .merge(pfm, on=KEYS, how="left").merge(pa, on=KEYS, how="left"))
    d["play_action"] = d["play_action"].fillna(0).astype(int)
    for c in SINGLE + PAIR + ["depth_1p5"]:
        m = d[c].notna()
        fit = smf.ols(f"{c} ~ {CTX}", d[m]).fit()
        d.loc[m, c + "_r"] = fit.resid
    d["short_dropback"] = d["short_dropback"].astype(bool)
    return d


def player_means(d, cols, min_snaps=MIN_PLAYS):
    n = d.groupby("nfl_id").size()
    keep = n[n >= min_snaps].index
    return d[d.nfl_id.isin(keep)].groupby("nfl_id")[cols].mean()
