"""Lateral reversals: a change in sign of lateral velocity, with real movement on both sides.

Used for OL in idea 2 (Combine mirror and wave drills vs game pass sets).
Lateral velocity vy and acceleration ay come from Savitzky-Golay derivatives of y.

A reversal is a sign change in vy where the peak |vy| in the segment before AND the
segment after both reach `min_v`. For each one:
  v_in, v_out   peak |vy| before and after (yd/s)
  t_cross       time vy crosses zero
  peak_ay       largest |ay| between the two peaks (yd/s^2): how hard he redirects
  redirect_time time from the entry peak to the exit peak (s)
  redirect_rate (v_in + v_out) / redirect_time (yd/s^2): average redirect over the swing
"""
import numpy as np
from scipy.signal import savgol_filter

HZ = 10


def lateral_kinematics(y: np.ndarray, window: int = 7, order: int = 2):
    if len(y) < window or np.isnan(y).any():
        n = len(y)
        return np.full(n, np.nan), np.full(n, np.nan)
    vy = savgol_filter(y, window, order, deriv=1, delta=1 / HZ, mode="interp")
    ay = savgol_filter(y, window, order, deriv=2, delta=1 / HZ, mode="interp")
    return vy, ay


def find_reversals(t, vy, ay, min_v: float = 0.75) -> list[dict]:
    t, vy, ay = map(np.asarray, (t, vy, ay))
    sign = np.sign(vy)
    # segments of constant sign (zeros join the previous segment)
    for i in range(1, len(sign)):
        if sign[i] == 0:
            sign[i] = sign[i - 1]
    cuts = np.flatnonzero(np.diff(sign) != 0) + 1
    segs = np.split(np.arange(len(vy)), cuts)
    peaks = [s[np.argmax(np.abs(vy[s]))] for s in segs]
    out = []
    for a, b, sb in zip(peaks[:-1], peaks[1:], segs[1:]):
        vin, vout = abs(vy[a]), abs(vy[b])
        if vin < min_v or vout < min_v or sign[a] == 0:
            continue
        span = slice(a, b + 1)
        dt = t[b] - t[a]
        out.append({"t_cross": t[sb[0]], "v_in": vin, "v_out": vout,
                    "peak_ay": float(np.max(np.abs(ay[span]))),
                    "redirect_time": dt, "redirect_rate": (vin + vout) / dt})
    return out
