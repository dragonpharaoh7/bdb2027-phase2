"""Block B: split the Combine wave drill into subreps at speed troughs and build a push-off score.
Reliability only; the link to POE is in c_link.py (run after this is frozen)."""
import json, os, warnings
import numpy as np, pandas as pd
from scipy.signal import find_peaks
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import *
from shared.reversals import lateral_kinematics, find_reversals
warnings.filterwarnings("ignore")
HZ = 10
rng = np.random.default_rng(SEED)
PROM = float(os.environ.get("PROM", "0.0"))   # min prominence of a speed trough (yd/s); see Amendment 2
TAG = os.environ.get("TAG", "")

c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
DRILL = os.environ.get("DRILL", "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE")
w = c[c.drill_name.eq(DRILL) & c.entity_type.eq("PLAYER") & ~c.glitch_track].copy()
w["time"] = pd.to_datetime(w.time); w = w.sort_values(["event_id", "time"])
w["t"] = (w.time - w.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
players = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet", columns=["nfl_id", "nfl_position", "display_name"]).set_index("nfl_id")

def phase_end(t, s):
    imax = int(np.argmax(s)); pre = np.flatnonzero(s[:imax] < 2.0)
    return t[pre[-1]] if len(pre) else t[imax]

rows, reps, ex = [], [], {}
for e, r in w.groupby("event_id"):
    t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy()
    x, y = r.x.to_numpy(), r.y.to_numpy()
    if np.isnan(s).any(): continue
    te = phase_end(t, s)
    nid = int(r.nfl_id.iloc[0])
    sh = t <= te
    pk, _ = find_peaks(-np.where(sh, s, 9.0), height=-1.2, distance=8, prominence=PROM)
    pk = [i for i in pk if t[i] >= 0.6 and t[i] <= te - 0.3]   # drop the start from rest and a trough on top of the run-out
    reps.append(dict(event_id=e, nfl_id=nid, te=te, n_troughs=len(pk), peak_in_runout=bool(t[np.argmax(a)] > te)))
    for j, i in enumerate(pk):
        fut = (t > t[i]) & (t <= t[i] + 0.6); past = (t < t[i]) & (t >= t[i] - 0.6)
        pre = (t < t[i]) & (t >= t[i] - 0.8); post = (t > t[i]) & (t <= t[i] + 0.8)
        if fut.sum() < 6 or past.sum() < 6: continue
        k2 = min(i + 8, len(t) - 1); dxy = (x[k2] - x[i], y[k2] - y[i])
        typ = ("y" if abs(dxy[1]) >= abs(dxy[0]) else "x") + ("+" if (dxy[1] if abs(dxy[1]) >= abs(dxy[0]) else dxy[0]) > 0 else "-")
        rows.append(dict(event_id=e, nfl_id=nid, k=j, t_trough=t[i], push=a[fut].max(), t_push=t[fut][np.argmax(a[fut])] - t[i],
                         brake=a[past].min(), entry=s[pre].max() if pre.any() else np.nan, exit=s[post].max(), type=typ))
    ex[e] = (t, s, a, pk, te)
S = pd.DataFrame(rows); RP = pd.DataFrame(reps)
S = S.join(players, on="nfl_id"); S["pos"] = S.nfl_position
print("reps", len(RP), "subreps", len(S), "players", S.nfl_id.nunique())
print(RP.n_troughs.describe().round(2)); print(S.type.value_counts()); print(S[["push", "brake", "entry", "exit", "t_push"]].describe().round(2))
S.to_parquet(OUT / f"wave_subreps{TAG}.parquet")
R = {"prominence": PROM, "reps": len(RP), "subreps": len(S), "players": int(S.nfl_id.nunique()),
     "subreps_per_player_median": float(S.groupby("nfl_id").size().median()),
     "push_t_after_trough_median": float(S.t_push.median()), "share_phase2_peak_in_runout": float(RP.peak_in_runout.mean())}

# ---- reliability ----
def center(df, col):
    return df[col] - df.groupby("pos")[col].transform("mean")
def sb(r): return spearman_brown(r)
def split_rel(df, col, how):
    a, b = [], []
    for nid, g in df.groupby("nfl_id"):
        g = g.sort_values("t_trough")
        if how == "halves":
            if len(g) < 2: continue
            h = len(g) // 2; A, B = g.iloc[:h], g.iloc[len(g) - h:]   # middle subrep dropped when odd
        else:   # alternate subreps of same type
            A_, B_ = [], []
            for ty, gt in g.groupby("type"):
                for m, (_, row) in enumerate(gt.iterrows()):
                    (A_ if m % 2 == 0 else B_).append(row[col])
            if not A_ or not B_: continue
            a.append(np.mean(A_)); b.append(np.mean(B_)); continue
        a.append(A[col].mean()); b.append(B[col].mean())
    # attach positions
    return np.array(a), np.array(b)
rel = {}
for col in ["push", "brake"]:
    S[col + "_c"] = center(S, col)
    for how in ["halves", "same_type_alt"]:
        a, b = [], []; pos_seen = []
        for nid, g in S.groupby("nfl_id"):
            g = g.sort_values("t_trough")
            if how == "halves":
                if len(g) < 2: continue
                h = len(g) // 2; A, B = g.iloc[:h][col + "_c"].mean(), g.iloc[len(g) - h:][col + "_c"].mean()
            else:
                A_, B_ = [], []
                for ty, gt in g.groupby("type"):
                    vals = gt[col + "_c"].tolist()
                    A_ += vals[0::2]; B_ += vals[1::2]
                if not A_ or not B_: continue
                A, B = np.mean(A_), np.mean(B_)
            a.append(A); b.append(B)
        r = np.corrcoef(a, b)[0, 1]
        rel[f"{col}|{how}"] = dict(n=len(a), r=float(r), rel=float(sb(r)))
# ICC(1) of the mean
def icc1(df, col):
    g = df.groupby("nfl_id")[col]; n_i = g.size(); k = len(n_i); N = n_i.sum()
    gm = df[col].mean(); ssb = (n_i * (g.mean() - gm) ** 2).sum(); ssw = ((df[col] - g.transform("mean")) ** 2).sum()
    msb, msw = ssb / (k - 1), ssw / (N - k); n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
    icc = (msb - msw) / (msb + (n0 - 1) * msw); kbar = n_i.mean()
    return float(icc), float(kbar * icc / (1 + (kbar - 1) * icc))
for col in ["push", "brake"]:
    ii, rm = icc1(S.assign(v=S[col + "_c"]), "v"); rel[f"{col}|icc"] = dict(icc_single=ii, rel_mean=rm)
# entry-speed-adjusted push-off (pooled within-position regression at subrep level)
import statsmodels.formula.api as smf
mod = smf.ols("push ~ entry + C(pos)", S.dropna(subset=["entry"])).fit(); S["push_adj"] = np.nan
S.loc[mod.model.data.row_labels, "push_adj"] = mod.resid.values
R["push_entry_slope"] = float(mod.params["entry"]); R["push_entry_r2_partial"] = float(mod.rsquared)
S["push_adj_c"] = center(S, "push_adj")
a, b = [], []
for nid, g in S.dropna(subset=["push_adj"]).groupby("nfl_id"):
    g = g.sort_values("t_trough")
    if len(g) < 2: continue
    h = len(g) // 2; a.append(g.iloc[:h].push_adj_c.mean()); b.append(g.iloc[len(g) - h:].push_adj_c.mean())
rel["push_adj|halves"] = dict(n=len(a), r=float(np.corrcoef(a, b)[0, 1]), rel=float(sb(np.corrcoef(a, b)[0, 1])))
# ---- sensitivity: y-reversal subreps from shared/reversals.py (Phase II tool) ----
yr = []
for e, r in w.groupby("event_id"):
    t = r.t.to_numpy(); sm_ = r.s_sg.to_numpy(); a_ = r.a_sg.to_numpy()
    if np.isnan(sm_).any(): continue
    te = phase_end(t, sm_); vy, ay = lateral_kinematics(r.y.to_numpy()); m = t <= te
    for v in find_reversals(t[m], vy[m], ay[m]):
        win = (t > v["t_cross"] + 0.2) & (t <= v["t_cross"] + 0.5)
        if win.sum() >= 2: yr.append(dict(nfl_id=int(r.nfl_id.iloc[0]), t=v["t_cross"], push=a_[win].max()))
YR = pd.DataFrame(yr).join(players[["nfl_position"]], on="nfl_id").rename(columns={"nfl_position": "pos"})
YR["push_c"] = center(YR, "push"); a, b = [], []
for nid, g in YR.groupby("nfl_id"):
    g = g.sort_values("t")
    if len(g) < 2: continue
    h = len(g) // 2; a.append(g.iloc[:h].push_c.mean()); b.append(g.iloc[len(g) - h:].push_c.mean())
rel["push_yreversal|halves"] = dict(n=len(a), r=float(np.corrcoef(a, b)[0, 1]), rel=float(sb(np.corrcoef(a, b)[0, 1])), reversals=len(YR))
# ---- fallback: Phase II whole-shuffle peak accel (first vs second half of the shuffle) ----
fb = []
for e, r in w.groupby("event_id"):
    t, s_, a_ = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy()
    if np.isnan(s_).any(): continue
    te = phase_end(t, s_); m = t <= te
    fb.append(dict(nfl_id=int(r.nfl_id.iloc[0]), whole=a_[m].max(), h1=a_[t < te / 2].max(), h2=a_[(t >= te / 2) & m].max()))
FB = pd.DataFrame(fb).join(players[["nfl_position"]], on="nfl_id").rename(columns={"nfl_position": "pos"})
for col in ["whole", "h1", "h2"]: FB[col] = FB[col] - FB.groupby("pos")[col].transform("mean")
r = FB.h1.corr(FB.h2); rel["whole_shuffle_peak_accel|halves"] = dict(n=len(FB), r=float(r), rel=float(sb(r)))
print(json.dumps(rel, indent=1))
R["rel"] = rel
# ---- player scores ----
P = S.groupby("nfl_id").agg(n_sub=("push", "size"), push=("push", "mean"), brake=("brake", "mean"), push_adj=("push_adj", "mean"),
                            entry=("entry", "mean"), pos=("pos", "first"))
P["push_c"] = P.push - P.groupby("pos").push.transform("mean"); P["brake_c"] = P.brake - P.groupby("pos").brake.transform("mean")
P["push_adj_c"] = P.push_adj - P.groupby("pos").push_adj.transform("mean")
P = P.join(FB.groupby("nfl_id").whole.mean().rename("whole_shuffle_peak_accel_c"))
P.to_parquet(OUT / f"wave_player_scores{TAG}.parquet")
R["n_players_score"] = len(P); R["n_players_3plus"] = int((P.n_sub >= 3).sum())
json.dump(R, open(TABLES / f"B_results{TAG}.json", "w"), indent=1, default=float)

# ---- figure 4: one rep with subreps marked ----
e = RP.sort_values("n_troughs").iloc[len(RP) // 2 + 20].event_id; t, s, a, pk, te = ex[e]
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "font.size": 11,
                     "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
fig, ax = plt.subplots(2, 1, figsize=(9, 5.8), sharex=True, gridspec_kw={"height_ratios": [1, 1]})
ax[0].plot(t, s, color=MUTED, lw=1.8); ax[0].axvspan(te, t.max(), color=RULE, alpha=.7)
ax[0].plot(t[pk], s[pk], "o", color=INK, ms=6); ax[0].set_ylabel("Speed (yd/s)")
ax[0].text(te + .1, s.max() * .85, "run-out\n(not scored)", color=MUTED, fontsize=9)
ax[0].set_title("Each speed trough is a reversal; the push-off is the burst that follows", loc="left")
ax[1].plot(t, a, color=MUTED, lw=1.8); ax[1].axhline(0, color=MUTED, lw=.8); ax[1].axvspan(te, t.max(), color=RULE, alpha=.7)
for i in pk:
    fut = (t > t[i]) & (t <= t[i] + 0.6); j = np.flatnonzero(fut)[np.argmax(a[fut])]
    ax[1].plot(t[j], a[j], "o", color=IU_RED, ms=8); ax[1].axvline(t[i], color=INK, lw=.7, ls=":")
ax[1].set_ylabel("Acceleration (yd/s$^2$)"); ax[1].set_xlabel("Seconds into the rep")
ax[1].text(0.01, 0.95, "crimson dot: push-off peak after each reversal (dotted line)", transform=ax[1].transAxes, color=IU_RED, fontsize=9, va="top")
fig.text(0.01, 0.005, "Source: NFL Combine tracking, 5-yard wave drill, one OL rep, smoothed with a Savitzky-Golay filter.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(FIG / f"fig4_wave_subreps{TAG}.png", dpi=200)
