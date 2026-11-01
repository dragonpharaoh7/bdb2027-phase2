"""Turning physics from x, y tracking.

Velocity and acceleration come from derivatives of position (Savitzky-Golay, or plain
finite differences for the raw version). Acceleration is split into
  a_t = dv/dt            tangential: speeding up (+) or braking (-)
  a_n = v * omega        normal (centripetal): turning force per unit mass, signed (+ = left)
and curvature kappa = a_n / v^2 (1/yards), turn rate omega = a_n / v (rad/s).
"""
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

HZ = 10
MIN_SPEED = 1.0  # yd/s; below this, curvature and turn rate are undefined (set NaN)


def _deriv(v: np.ndarray, window: int | None, order: int, deriv: int) -> np.ndarray:
    if window is None:  # raw: central finite differences
        out = v
        for _ in range(deriv):
            out = np.gradient(out, 1 / HZ)
        return out
    if len(v) < window or np.isnan(v).any():
        return np.full(len(v), np.nan)
    return savgol_filter(v, window, order, deriv=deriv, delta=1 / HZ, mode="interp")


def decompose(df: pd.DataFrame, group_cols: list[str], window: int | None = 5,
              order: int = 2, suffix: str = "") -> pd.DataFrame:
    """Add v, a_t, a_n, kappa, omega (and smoothed x, y) per play. window=None is raw."""
    out = df.sort_values(group_cols + ["time"]).copy()
    cols = {k: [] for k in ("x", "y", "v", "a_t", "a_n", "kappa", "omega")}
    idx = []
    for _, r in out.groupby(group_cols, sort=False):
        x, y = r["x"].to_numpy(float), r["y"].to_numpy(float)
        xs, ys = _deriv(x, window, order, 0), _deriv(y, window, order, 0)
        vx, vy = _deriv(x, window, order, 1), _deriv(y, window, order, 1)
        ax, ay = _deriv(x, window, order, 2), _deriv(y, window, order, 2)
        v = np.hypot(vx, vy)
        with np.errstate(divide="ignore", invalid="ignore"):
            a_t = (vx * ax + vy * ay) / v
            a_n = (vx * ay - vy * ax) / v
            slow = v < MIN_SPEED
            kappa = np.where(slow, np.nan, a_n / v ** 2)
            omega = np.where(slow, np.nan, a_n / v)
            a_n = np.where(slow, np.nan, a_n)
        for k, val in zip(cols, (xs, ys, v, a_t, a_n, kappa, omega)):
            cols[k].append(val)
        idx.append(r.index)
    idx = np.concatenate(idx)
    for k, parts in cols.items():
        out.loc[idx, f"{k}{suffix}"] = np.concatenate(parts)
    return out


def find_break(r: pd.DataFrame, min_peak: float = 3.0, end_frac: float = 0.30,
               t_from: float = 0.5) -> dict:
    """Break on one route (rows in time order with t, v, a_n, omega from `decompose`).

    Peak = largest |a_n| from t_from on; no break if under min_peak (yd/s^2).
    Start / end = last frame before / first frame after the peak with |a_n| under
    end_frac * peak. turn_deg = turn rate summed over the break. v_entry = mean speed
    over the 0.3 s up to break start. Same rule as idea1/02_timing_window.
    """
    t, an, om = r["t"].to_numpy(), r["a_n"].abs().to_numpy(), r["omega"].to_numpy()
    look = (t >= t_from) & ~np.isnan(an)
    if not look.any():
        return {}
    i = np.flatnonzero(look)[np.nanargmax(an[look])]
    pk = an[i]
    if pk < min_peak:
        return {"peak_an": pk}
    lo = an < end_frac * pk
    before, after = np.flatnonzero(lo[:i]), np.flatnonzero(lo[i:]) + i
    if not len(after):
        return {"peak_an": pk}
    s = before[-1] if len(before) else 0
    e = after[0]
    seg = r.iloc[s:e + 1]
    return {"peak_an": pk, "t_peak": t[i], "t_start": t[s], "t_end": t[e],
            "turn_deg": float(np.degrees(np.nansum(om[s:e + 1]) / HZ)),
            "v_entry": r["v"].iloc[max(s - 3, 0):s + 1].mean(),
            "brake": -seg["a_t"].min()}
