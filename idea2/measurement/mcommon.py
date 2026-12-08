"""Shared helpers for the OL Combine measurement-validity thread.
Pre-spec: docs/oline-measurement-prespec.md. Run scripts from the repo root, e.g.
    python idea2/measurement/m1_retest.py
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase3"))
from common import (ROOT, CLEAN, PQ, SEED, IU_RED, INK, MUTED, RULE,  # noqa: E402
                    spearman_brown, fisher_ci)
warnings.filterwarnings("ignore")
MT = ROOT / "docs" / "measurement_tables"; MT.mkdir(parents=True, exist_ok=True)
MF = ROOT / "figures" / "measurement"; MF.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data" / "processed" / "measurement"; OUT.mkdir(parents=True, exist_ok=True)
WAVE = "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE"
MIRROR = "PASS_PRO_MIRROR_DRILL"
HZ = 10


def players() -> pd.DataFrame:
    p = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet",
                        columns=["nfl_id", "display_name", "nfl_position", "draft_year", "draft_overall_pick"])
    r = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").drop(columns=["draft_year"])
    return p.merge(r, on="nfl_id", how="left")


def tracking(positions=("T", "G", "C"), drills=None) -> pd.DataFrame:
    """Combine tracking for PLAYER entities with time in seconds from the first frame of each event."""
    c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
    c = c[c.entity_type.eq("PLAYER") & ~c.glitch_track]
    if drills is not None:
        c = c[c.drill_name.isin(drills)]
    pl = players()[["nfl_id", "nfl_position", "combine_weight"]]
    c = c.merge(pl, on="nfl_id", how="left")
    if positions is not None:
        c = c[c.nfl_position.isin(positions)]
    c = c.copy()
    c["time"] = pd.to_datetime(c.time)
    c = c.sort_values(["event_id", "time"])
    c["t"] = (c.time - c.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
    return c


def phase_end(t, s):
    """Phase II rule: last frame under 2 yd/s before peak speed ends the shuffle."""
    imax = int(np.argmax(s)); pre = np.flatnonzero(s[:imax] < 2.0)
    return t[pre[-1]] if len(pre) else t[imax]


def subreps(drill: str, positions=("T", "G", "C")) -> pd.DataFrame:
    """Speed-trough subreps, same definition as idea2/phase3/b_wave_subreps.py (Amendment 1)."""
    w = tracking(positions, [drill])
    rows = []
    for e, r in w.groupby("event_id"):
        t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy()
        x, y = r.x.to_numpy(), r.y.to_numpy()
        if np.isnan(s).any():
            continue
        te = phase_end(t, s); nid = int(r.nfl_id.iloc[0]); sh = t <= te
        pk, _ = find_peaks(-np.where(sh, s, 9.0), height=-1.2, distance=8)
        pk = [i for i in pk if 0.6 <= t[i] <= te - 0.3]
        for j, i in enumerate(pk):
            fut = (t > t[i]) & (t <= t[i] + 0.6); past = (t < t[i]) & (t >= t[i] - 0.6)
            pre = (t < t[i]) & (t >= t[i] - 0.8)
            if fut.sum() < 6 or past.sum() < 6:
                continue
            k2 = min(i + 8, len(t) - 1); dx, dy = x[k2] - x[i], y[k2] - y[i]
            ax = "y" if abs(dy) >= abs(dx) else "x"; sg = (dy if ax == "y" else dx) > 0
            rows.append(dict(event_id=e, nfl_id=nid, k=j, t_trough=t[i], push=a[fut].max(), brake=a[past].min(),
                             entry=s[pre].max() if pre.any() else np.nan, type=ax + ("+" if sg else "-")))
    S = pd.DataFrame(rows)
    pl = players()[["nfl_id", "nfl_position", "draft_year", "combine_weight"]]
    return S.merge(pl, on="nfl_id", how="left")


# ---------- agreement statistics ----------
def icc_oneway(df: pd.DataFrame, col: str, grp: str = "nfl_id"):
    """One-way random ICC(1) for unbalanced groups. Returns (icc_single, icc_mean_of_kbar, sigma2_between, sigma2_within, kbar)."""
    g = df.groupby(grp)[col]; n_i = g.size(); k = len(n_i); N = n_i.sum()
    gm = df[col].mean(); ssb = (n_i * (g.mean() - gm) ** 2).sum(); ssw = ((df[col] - g.transform("mean")) ** 2).sum()
    msb, msw = ssb / (k - 1), ssw / (N - k); n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
    s2b = max((msb - msw) / n0, 0.0); icc = s2b / (s2b + msw); kbar = n_i.mean()
    return float(icc), float(kbar * icc / (1 + (kbar - 1) * icc)), float(s2b), float(msw), float(kbar)


def retest_stats(a, b):
    """Two-rep test-retest on paired arrays: ICC(A,1) (two-way, absolute agreement), ICC(C,1), Pearson, SEM, MDC95,
    mean difference (rep 2 minus rep 1), SD of between-player scores."""
    a, b = np.asarray(a, float), np.asarray(b, float); m = ~(np.isnan(a) | np.isnan(b)); a, b = a[m], b[m]; n = len(a)
    x = np.c_[a, b]; gm = x.mean(); rm = x.mean(1); cm = x.mean(0)
    msr = 2 * ((rm - gm) ** 2).sum() / (n - 1); msc = n * ((cm - gm) ** 2).sum()
    mse = ((x - rm[:, None] - cm[None, :] + gm) ** 2).sum() / (n - 1)
    icc_a = (msr - mse) / (msr + mse + 2 * (msc - mse) / n)
    icc_c = (msr - mse) / (msr + mse)
    sem = np.sqrt(mse)               # SD of a single-rep measurement error (consistency)
    sd_between = x.mean(1).std(ddof=1)
    return dict(n=int(n), icc_a=float(icc_a), icc_c=float(icc_c), r=float(np.corrcoef(a, b)[0, 1]),
                sem=float(sem), mdc95=float(1.96 * np.sqrt(2) * sem), mean_diff=float((b - a).mean()),
                sd_single=float(np.r_[a, b].std(ddof=1)), sd_between_means=float(sd_between))


def boot_ci(fn, n, B=2000, seed=SEED):
    rng = np.random.default_rng(seed); v = []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        try:
            v.append(fn(idx))
        except Exception:
            pass
    v = np.array(v, float)
    return tuple(np.nanpercentile(v, [2.5, 97.5]))


def style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
                         "axes.titlecolor": INK})
    return plt
