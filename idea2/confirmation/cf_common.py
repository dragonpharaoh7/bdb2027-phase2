"""Shared code for the OL lead confirmation (see docs/oline-confirmation-prespec.md).
Run scripts from repo root with PYTHONPATH=. : python idea2/confirmation/cf_stage1_cache.py
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrix

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import load_snaps, fit_expected, EXP_FORM, OUT, PQ, CLEAN, MIN_PLAYS, logloss  # noqa: E402

warnings.filterwarnings("ignore")
CF = ROOT / "data" / "processed" / "confirmation"; CF.mkdir(parents=True, exist_ok=True)
TAB = ROOT / "docs" / "confirmation_tables"; TAB.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "figures" / "confirmation"; FIG.mkdir(parents=True, exist_ok=True)
SEED = 20261208
CLASSES = [2023, 2024, 2025]

# ------------------------------------------------------------------ data
PL = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet",
                      columns=["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick", "draft_round"]).set_index("nfl_id")


def snaps() -> pd.DataFrame:
    f = load_snaps()
    f["cls"] = f.nfl_id.map(PL.draft_year).astype(int)
    return f


def player_table() -> pd.DataFrame:
    """Full-sample link table (run of record): shrunk POE (65 OL, 100+ snaps) joined to wave scores."""
    P = pd.read_parquet(OUT / "poe_player_final.parquet")
    W = pd.read_parquet(OUT / "wave_player_scores.parquet").drop(columns=["pos"])
    D = P.join(W, how="left")
    D["cls"] = D.draft_year.astype(int)
    return D


# ------------------------------------------------------------------ expected model + EB (fold-safe)
def eb_params(oe: pd.Series, ids: pd.Series):
    v = oe.groupby(ids).agg(["mean", "var", "size"])
    pooled = oe.var()
    se2 = pd.Series(np.where(v["size"] >= 10, v["var"].fillna(pooled), pooled) / v["size"], index=v.index)
    tot = v["mean"].var(); tau2 = max(tot - se2.mean(), 1e-9)
    return dict(mu=v["mean"].mean(), tau2=tau2, pooled=pooled), v, se2


def shrink(v, se2, par):
    w = par["tau2"] / (par["tau2"] + se2)
    return par["mu"] + w * (v["mean"] - par["mu"])


def fold_poe(f, train_ids, test_ids, elig, train_mask=None, test_mask=None):
    """Fit the expected model on training players' snaps only. Return shrunk POE for eligible training players
    (in-sample, own EB) and eligible held-out players (out-of-sample, EB prior from training players).
    elig: set of nfl_ids allowed as outcome players. train_mask/test_mask: optional boolean Series on f (season filters)."""
    tr = f[f.nfl_id.isin(train_ids)] if train_mask is None else f[f.nfl_id.isin(train_ids) & train_mask]
    te = f[f.nfl_id.isin(test_ids)] if test_mask is None else f[f.nfl_id.isin(test_ids) & test_mask]
    m = fit_expected(tr)
    trk = tr[tr.nfl_id.isin(elig)]
    oe_tr = trk.y - m.predict(trk)
    par, v_tr, se2_tr = eb_params(oe_tr, trk.nfl_id)
    out_tr = shrink(v_tr, se2_tr, par)
    tek = te[te.nfl_id.isin(elig)]
    oe_te = tek.y - m.predict(tek)
    v = oe_te.groupby(tek.nfl_id).agg(["mean", "var", "size"])
    se2 = pd.Series(np.where(v["size"] >= 10, v["var"].fillna(par["pooled"]), par["pooled"]) / v["size"], index=v.index)
    out_te = shrink(v, se2, par)
    return out_tr, out_te, par


# ------------------------------------------------------------------ fast logistic (IRLS)
def logit_irls(X, y, offset=None, beta0=None, iters=25, tol=1e-8, ridge=1e-8):
    n, k = X.shape
    b = np.zeros(k) if beta0 is None else beta0.copy()
    off = 0.0 if offset is None else offset
    for _ in range(iters):
        eta = X @ b + off
        p = 1 / (1 + np.exp(-eta)); w = np.clip(p * (1 - p), 1e-9, None)
        g = X.T @ (y - p)
        H = (X * w[:, None]).T @ X + ridge * np.eye(k)
        step = np.linalg.solve(H, g); b = b + step
        if np.max(np.abs(step)) < tol: break
    return b


def intercept_shift(eta, y, iters=30):
    """MLE of a single intercept shift d: logit p = eta + d."""
    d = 0.0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(eta + d)))
        g = (y - p).sum(); h = (p * (1 - p)).sum() + 1e-12
        s = g / h; d += s
        if abs(s) < 1e-9: break
    return d


def ll_vec(y, eta):
    # log loss per snap with stable form
    return np.logaddexp(0, eta) - y * eta


# ------------------------------------------------------------------ splits
def stratified_split(ids, strata, rng):
    """50/50 split of players stratified by strata (class x position)."""
    ids = np.array(ids); tr = []
    for _, g in pd.Series(ids).groupby(np.array(strata)):
        g = g.to_numpy().copy(); rng.shuffle(g); tr += list(g[: (len(g) + rng.integers(0, 2)) // 2])
    tr = set(tr)
    return [i for i in ids if i in tr], [i for i in ids if i not in tr]


def permute_within(x: pd.Series, strata: pd.Series, rng):
    out = x.copy()
    for _, idx in strata.groupby(strata).groups.items():
        out.loc[idx] = rng.permutation(x.loc[idx].to_numpy())
    return out
