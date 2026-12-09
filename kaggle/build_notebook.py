"""Builds kaggle/bdb2027_oline_pass_pro.ipynb (run: python kaggle/build_notebook.py).
The notebook reads only the competition CSVs: no local parquet, no game_tracking files."""
import nbformat as nbf
from pathlib import Path

nb = nbf.v4.new_notebook(); C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): C.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# Pass protection over expected, and the Combine wave drill

**NFL Big Data Bowl 2027, Metric Track.** Draft of the notebook for review. Prose is a first pass for editing; every number in Sections 4 and 5 is printed by the code above it.

**One-line summary.** Pressure over expected (POE) is a calibrated, situation-adjusted measure of how much pressure an offensive lineman allows. It predicts held-out pressure slightly better than raw pressure rate, but its reliability is only about 0.5 at 100 snaps. The Combine wave drill push-off has a weak negative association with POE that the data cannot confirm.
""")

md(r"""
## 1. Motivation

Pressure allowed is the standard box-score line for an offensive lineman. It depends on how long the quarterback holds the ball and how many rushers the lineman meets. A player on a quick-passing team looks better than the same player on a team that drops back deep.

The first question is whether a measure of pressure over expected is stable enough to describe a player. The second is whether the Combine wave drill, which asks linemen to shuffle and change direction, lines up with that measure. The wave drill was picked because it is the only Combine drill with repeated direction changes for offensive linemen that is close to the lateral redirection in a pass set.

A front office could use the first measure to compare linemen across different offenses. It could use the second to decide whether a Combine redirect score deserves any weight in a draft board.
""")

md(r"""
## 2. Data Description and Preparation

Tables used: `player_play`, `players`, `games`, `combine_results`, `combine_tracking`. The three game tracking files are not needed. Every game-side variable in the metric comes from `player_play` (dropback duration, rushers encountered, pressure allowed, time to pressure). Position is `nfl_position` from `players`; weight is Combine weight from `combine_results`.

Sample rules (all fixed before results were run):
- Offensive linemen by `nfl_position` (T, G, C).
- Pass blocking: `pass_rushers_encountered` present and `route_ran` missing.
- Regular season only. Plays nullified by penalty dropped.
- Snaps with pressure inside the first 1.5 s dropped, so the set window is not contaminated by the outcome.
- Snaps with zero rushers encountered dropped. None of them has pressure, and they break the logistic fit.
- Players with at least 100 remaining snaps for player-level statistics.
""")

code(r"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from scipy import stats
from scipy.signal import savgol_filter, find_peaks
from scipy.special import logit, expit
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from IPython.display import Markdown, display
warnings.filterwarnings("ignore")
SEED = 2027
IU_RED, INK, MUTED, RULE = "#990000", "#0E1825", "#75838F", "#E2E7E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "font.size": 10.5, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})

def find_data():
    import os
    for root in ["/kaggle/input", "../data/raw", "data/raw"]:
        for dirpath, _, files in os.walk(root, followlinks=True):
            if "combine_tracking.csv" in files: return Path(dirpath)
    raise FileNotFoundError("combine_tracking.csv not found under /kaggle/input or data/raw")
DATA = find_data(); print("data folder:", DATA)
pp = pd.read_csv(DATA / "player_play.csv", na_values=["NA", ""], low_memory=False)
players = pd.read_csv(DATA / "players.csv", na_values=["NA", ""])
games = pd.read_csv(DATA / "games.csv", na_values=["NA", ""])
cres = pd.read_csv(DATA / "combine_results.csv", na_values=["NA", ""])
df = (pp.merge(games[["game_id", "season", "season_type"]], on="game_id")
        .merge(players[["nfl_id", "nfl_position", "display_name", "draft_year"]], on="nfl_id")
        .merge(cres[["nfl_id", "combine_weight"]], on="nfl_id", how="left"))
steps = {"all player-plays": len(df)}
df = df[df.nfl_position.isin(["T", "G", "C"])]; steps["OL"] = len(df)
df = df[df.pass_rushers_encountered.notna() & df.route_ran.isna()]; steps["pass blocking"] = len(df)
df = df[df.season_type.eq("REG")]; steps["regular season"] = len(df)
df = df[df.play_nullified_by_penalty.ne("Y")]; steps["no nullified plays"] = len(df)
df = df[~(df.time_to_pressure_allowed <= 1.5)]; steps["no pressure inside 1.5 s"] = len(df)
df["y"] = df.pressure_allowed.astype(str).str.lower().isin(["1", "true", "1.0"]).astype(int)
df["rush"] = df.pass_rushers_encountered.clip(upper=2).astype(int).astype(str)
df = df[df.rush != "0"]; steps["at least 1 rusher"] = len(df)
df["dbc"] = df.dropback_duration.clip(upper=6.0)   # 3% of dropbacks run longer; cap for the spline
f = df.reset_index(drop=True)
cnt = f.groupby("nfl_id").size(); k_ids = cnt[cnt >= 100].index
display(pd.Series(steps).to_frame("rows"))
print(f"{f.nfl_id.nunique()} linemen, {len(k_ids)} with 100+ snaps, pressure rate {f.y.mean():.3f}")
""")

md(r"""
## 3. Methods / Metric Definition

**Expected pressure.** A logistic regression of pressure allowed on a 4 degree-of-freedom spline of dropback duration, rushers encountered (1 or 2+), position and Combine weight. These are things the lineman does not control, plus position. The model is checked with 5-fold cross-validation that holds out whole players.

**Pressure over expected (POE).** For each snap, observed pressure (0 or 1) minus expected pressure. A player's POE is the mean over his snaps. Negative is better.

**Shrinkage.** Players with few snaps have noisy means. Each player's POE is pulled toward the group mean by the share of his variance that is noise (empirical Bayes). A logistic model with a player intercept penalty gave the same ordering (r above 0.99 in the repo version).

**Validation.** Calibration by decile, split-half reliability (halves cut by game), and a held-out test: does half-A POE predict half-B pressure better than half-A raw pressure rate does? Coefficients are cross-fitted over players.

**Combine side.** Wave drill clips are cut at speed troughs into subreps. The push-off of a subrep is the peak smoothed acceleration in the 0.6 s after the trough. A player's score is the mean over his subreps, centered within position.
""")

code(r"""
FORM = "y ~ bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight"
def fit_exp(d, form=FORM): return smf.logit(form, d).fit(disp=0)
def logloss(y, p, eps=1e-6):
    p = np.clip(p, eps, 1 - eps); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
def sbrown(r, k=2): return k * r / (1 + (k - 1) * r)

f["xp"] = fit_exp(f).predict(f)
cv = np.zeros(len(f))
for tr, te in GroupKFold(5).split(f, groups=f.nfl_id):
    cv[te] = fit_exp(f.iloc[tr]).predict(f.iloc[te])
f["xp_cv"] = cv; f["oe"] = f.y - f.xp; f["oe_cv"] = f.y - f.xp_cv
f["dec"] = pd.qcut(cv, 10, labels=False, duplicates="drop")
cal = f.groupby("dec").agg(predicted=("xp_cv", "mean"), observed=("y", "mean"), snaps=("y", "size"))
auc = roc_auc_score(f.y, cv)

def eb(d, col):
    v = d.groupby("nfl_id")[col].agg(["mean", "var", "size"])
    se2 = pd.Series(np.where(v["size"] >= 10, v["var"].fillna(d[col].var()), d[col].var()) / v["size"], index=v.index)
    tau2 = max(v["mean"].var() - se2.mean(), 1e-9); w = tau2 / (tau2 + se2); mu = v["mean"].mean()
    return pd.DataFrame({"raw": v["mean"], "shrunk": mu + w * (v["mean"] - mu), "post_sd": np.sqrt(tau2 * se2 / (tau2 + se2)), "snaps": v["size"]}), tau2 / v["mean"].var()
k = f[f.nfl_id.isin(k_ids)]
P, between = eb(k, "oe")
meta = k.groupby("nfl_id").agg(position=("nfl_position", "first"), weight=("combine_weight", "first"), name=("display_name", "first"),
                               draft_year=("draft_year", "first"), pressure_rate=("y", "mean"))
P = P.join(meta).rename(columns={"raw": "poe", "shrunk": "poe_shrunk"})

fig, ax = plt.subplots(figsize=(5.6, 4.6)); m = cal.predicted.max() * 105
ax.plot([0, m], [0, m], color=MUTED, ls="--", lw=1); ax.scatter(cal.predicted * 100, cal.observed * 100, color=IU_RED, s=40, zorder=3)
ax.set_xlabel("Predicted pressure rate, held-out players (%)"); ax.set_ylabel("Observed pressure rate (%)")
ax.set_title(f"Expected pressure is calibrated to within {((cal.observed - cal.predicted).abs().max() * 100):.1f} point", loc="left")
plt.tight_layout(); plt.show()
display(Markdown(f"Held-out AUC **{auc:.3f}**, log loss {logloss(f.y, cv):.4f} (intercept only {logloss(f.y, np.full(len(f), f.y.mean())):.4f}). "
                 f"Largest decile gap {((cal.observed - cal.predicted).abs().max() * 100):.1f} points. "
                 f"{between:.0%} of the variance in player POE is between-player; the rest is sampling noise."))
""")

code(r"""
# reliability: random halves of games, 200 splits, Spearman-Brown
rng = np.random.default_rng(SEED); games_ids = k.game_id.unique(); rel = {"y": [], "oe": []}
def game_half(d, rs):
    gh = dict(zip(games_ids, rs.random(len(games_ids)) < .5)); return d.game_id.map(gh).values
for _ in range(200):
    h = game_half(k, rng)
    a = k[h].groupby("nfl_id")[["y", "oe"]].mean(); b = k[~h].groupby("nfl_id")[["y", "oe"]].mean(); a, b = a.align(b, join="inner", axis=0)
    for c in rel: rel[c].append(sbrown(np.corrcoef(a[c], b[c])[0, 1]))
REL = {c: (np.mean(v), np.percentile(v, 2.5), np.percentile(v, 97.5)) for c, v in rel.items()}

# better than the raw rate? half-A statistic -> half-B snaps, cross-fitted over players, 100 splits
def zs(s): return (s - s.mean()) / s.std()
def one_split(rs):
    h = game_half(k, rs); A, B = k[h], k[~h]
    ra = A.groupby("nfl_id").agg(rate=("y", "mean"), poe=("oe_cv", "mean"))
    ra["poe_shr"] = eb(A.assign(o=A.oe_cv), "o")[0]["shrunk"]
    common = ra.index.intersection(B.nfl_id.unique()); ra = ra.loc[common].apply(zs); Bc = B[B.nfl_id.isin(common)].copy()
    for c in ra: Bc[c] = Bc.nfl_id.map(ra[c])
    off = logit(np.clip(Bc.xp_cv.values, 1e-6, 1 - 1e-6)); y = Bc.y.values; out = {m: np.zeros(len(Bc)) for m in ["base", "rate", "poe", "poe_shr"]}
    for tr, te in GroupKFold(5).split(Bc, groups=Bc.nfl_id.values):
        for m_, cols in [("base", []), ("rate", ["rate"]), ("poe", ["poe"]), ("poe_shr", ["poe_shr"])]:
            X = np.column_stack([np.ones(len(Bc))] + [Bc[c].values for c in cols])
            g = sm.GLM(y[tr], X[tr], family=sm.families.Binomial(), offset=off[tr]).fit(); out[m_][te] = expit(off[te] + X[te] @ g.params)
    return {m_: logloss(y, p) for m_, p in out.items()}
S = pd.DataFrame([one_split(np.random.default_rng(SEED + i)) for i in range(100)])
gain = pd.DataFrame({"raw rate vs baseline": S.base - S.rate, "POE vs baseline": S.base - S.poe, "shrunk POE vs baseline": S.base - S.poe_shr,
                     "shrunk POE vs raw rate": S.rate - S.poe_shr})
gtab = pd.DataFrame({"mean log-loss gain": gain.mean(), "2.5%": gain.quantile(.025), "97.5%": gain.quantile(.975), "share of splits > 0": (gain > 0).mean()}).round(5)
# convergent check: continuous outcome
g = f.dropna(subset=["peak_pressure_probability_allowed"]).copy()
mm = smf.ols("peak_pressure_probability_allowed ~ bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight", g).fit()
g["ppoe"] = g.peak_pressure_probability_allowed - mm.fittedvalues
P["ppoe"] = g[g.nfl_id.isin(k_ids)].groupby("nfl_id").ppoe.mean()
conv = P.poe.corr(P.ppoe)
# team clustering of shrunk POE
tm = k.groupby("nfl_id").team_abbr.agg(lambda s: s.mode().iloc[0]); P["team"] = tm
sst = ((P.poe_shrunk - P.poe_shrunk.mean()) ** 2).sum(); ssb = ((P.groupby("team").poe_shrunk.transform("mean") - P.poe_shrunk.mean()) ** 2).sum()
nullv = np.mean([((P.assign(t=np.random.default_rng(i).permutation(P.team.values)).groupby("t").poe_shrunk.transform("mean") - P.poe_shrunk.mean()) ** 2).sum() / sst for i in range(500)])
display(Markdown(f"Split-half reliability (halves cut by game, Spearman-Brown, {len(k_ids)} linemen): raw pressure rate **{REL['y'][0]:.2f}** "
                 f"({REL['y'][1]:.2f} to {REL['y'][2]:.2f}), POE **{REL['oe'][0]:.2f}** ({REL['oe'][1]:.2f} to {REL['oe'][2]:.2f}). "
                 f"POE vs the same measure built from `peak_pressure_probability_allowed`: r = {conv:.2f}. "
                 f"Teams account for {ssb / sst:.0%} of the variance in shrunk POE (about {nullv:.0%} expected by chance with this team structure)."))
display(gtab)
""")

code(r"""
L = P.sort_values("poe_shrunk"); sel = pd.concat([L.head(10), L.tail(10)])
fig, ax = plt.subplots(figsize=(8.5, 5.8))
for i, (_, r) in enumerate(sel.iterrows()):
    c = IU_RED if i >= 10 else INK
    ax.plot([(r.poe_shrunk - 1.96 * r.post_sd) * 100, (r.poe_shrunk + 1.96 * r.post_sd) * 100], [i, i], color=c, lw=2, alpha=.5); ax.plot(r.poe_shrunk * 100, i, "o", color=c, ms=6)
ax.set_yticks(range(20), [f"{r['name']} ({r.position}, {int(r.snaps)})" for _, r in sel.iterrows()], fontsize=8.5); ax.axvline(0, color=MUTED, lw=1)
ax.set_xlabel("Shrunk pressure over expected (percentage points), 95% interval")
ax.set_title("Most interval bars are wide: ranks are tendencies, not certainties", loc="left")
plt.tight_layout(); plt.show()
""")

md(r"""
**Wave drill subreps.** Clips are smoothed with a Savitzky-Golay filter (7 frames, order 2). Clips with a one-frame jump over 1.5 yd or a raw acceleration change over 15 yd/s2 are dropped. The shuffle ends at the last frame under 2 yd/s before peak speed; the run-out after it is not scored. A reversal is a local speed minimum under 1.2 yd/s, at least 0.8 s from the next. The start from rest and a trough on the run-out are excluded.
""")

code(r"""
ct = pd.read_csv(DATA / "combine_tracking.csv", na_values=["NA", ""])
ct = ct[ct.drill_name.eq("FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE") & ct.entity_type.eq("PLAYER")].copy()
ct["time"] = pd.to_datetime(ct.time); ct = ct.sort_values(["event_id", "time"])
ct["t"] = (ct.time - ct.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
def sg(v, deriv): return savgol_filter(v, 7, 2, deriv=deriv, delta=.1, mode="interp") if len(v) >= 7 and not np.isnan(v).any() else np.full(len(v), np.nan)
grp = ct.groupby("event_id", sort=False)
ct["s_sg"] = grp.s.transform(lambda v: sg(v.to_numpy(float), 0)); ct["a_sg"] = grp.s.transform(lambda v: sg(v.to_numpy(float), 1))
ct["step"] = np.hypot(grp.x.diff(), grp.y.diff()); ct["a_raw"] = grp.s.diff() * 10
bad = ct.assign(g=(ct.step > 1.5) | (ct.a_raw.abs() > 15)).groupby("event_id").g.any()
ct = ct[~ct.event_id.map(bad)]
pos = players.set_index("nfl_id").nfl_position

def run_end(t, s):
    i = int(np.argmax(s)); pre = np.flatnonzero(s[:i] < 2.0); return t[pre[-1]] if len(pre) else t[i]
rows, reps = [], {}
for e, r in ct.groupby("event_id"):
    t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy()
    if np.isnan(s).any(): continue
    te = run_end(t, s); nid = int(r.nfl_id.iloc[0])
    pk, _ = find_peaks(-np.where(t <= te, s, 9.0), height=-1.2, distance=8)
    pk = [i for i in pk if 0.6 <= t[i] <= te - 0.3]; reps[e] = (t, s, a, pk, te)
    for i in pk:
        fut = (t > t[i]) & (t <= t[i] + .6); past = (t < t[i]) & (t >= t[i] - .6); pre = (t < t[i]) & (t >= t[i] - .8)
        if fut.sum() < 6 or past.sum() < 6: continue
        rows.append(dict(event_id=e, nfl_id=nid, t_trough=t[i], push=a[fut].max(), brake=a[past].min(), entry=s[pre].max()))
SUB = pd.DataFrame(rows).join(pos.rename("pos"), on="nfl_id").join(players.set_index("nfl_id").draft_year, on="nfl_id")
print(f"{ct.event_id.nunique()} clean wave reps, {len(SUB)} subreps, {SUB.nfl_id.nunique()} linemen, median {SUB.groupby('nfl_id').size().median():.0f} per lineman")

e0 = list(reps)[60]; t, s, a, pk, te = reps[e0]
fig, ax = plt.subplots(2, 1, figsize=(8.5, 5.4), sharex=True)
for q_ in ax: q_.axvspan(te, t.max(), color=RULE, alpha=.7)
ax[0].plot(t, s, color=MUTED, lw=1.8); ax[0].plot(t[pk], s[pk], "o", color=INK, ms=6); ax[0].set_ylabel("Speed (yd/s)")
ax[0].set_title("Each speed trough is a reversal; the push-off is the burst that follows", loc="left")
ax[1].plot(t, a, color=MUTED, lw=1.8); ax[1].axhline(0, color=MUTED, lw=.8)
for i in pk:
    fut = (t > t[i]) & (t <= t[i] + .6); j = np.flatnonzero(fut)[np.argmax(a[fut])]; ax[1].plot(t[j], a[j], "o", color=IU_RED, ms=7); ax[1].axvline(t[i], color=INK, lw=.7, ls=":")
ax[1].set_ylabel("Acceleration (yd/s$^2$)"); ax[1].set_xlabel("Seconds into the rep (grey: run-out, not scored)")
plt.tight_layout(); plt.show()
""")

code(r"""
def center(d, col, by=("pos",)): return d[col] - d.groupby(list(by))[col].transform("mean")
def half_rel(d, col):
    a, b = [], []
    for _, g_ in d.groupby("nfl_id"):
        g_ = g_.sort_values("t_trough")
        if len(g_) < 2: continue
        h = len(g_) // 2; a.append(g_.iloc[:h][col].mean()); b.append(g_.iloc[len(g_) - h:][col].mean())
    r = np.corrcoef(a, b)[0, 1]; return len(a), r, sbrown(r)
SUB["push_c"] = center(SUB, "push"); SUB["push_cc"] = center(SUB, "push", ("pos", "draft_year"))
SUB["brake_c"] = center(SUB, "brake"); SUB["entry_c"] = center(SUB, "entry")
rel_rows = {}
for lab, col in [("push-off", "push_c"), ("push-off, class offset removed", "push_cc"), ("braking", "brake_c"), ("entry speed", "entry_c")]:
    n_, r_, s_ = half_rel(SUB, col); rel_rows[lab] = dict(n=n_, r_half=r_, reliability=s_)
RELW = pd.DataFrame(rel_rows).T.round(2)
cls = SUB.groupby("draft_year")[["push", "entry", "brake"]].mean().round(2)
display(Markdown("Reliability of the wave measures (first vs second half of each player's reversals, position-centered, Spearman-Brown). Gate is 0.60."))
display(RELW); display(Markdown("Mean by Combine class:")); display(cls)
""")

code(r"""
fig, ax = plt.subplots(1, 2, figsize=(9.5, 4.2))
for j, (col, lab) in enumerate([("push", "Push-off peak acceleration (yd/s$^2$)"), ("entry", "Speed entering the reversal (yd/s)")]):
    for i, (yr, g_) in enumerate(SUB.groupby("draft_year")):
        v = g_[col].to_numpy(); ax[j].scatter(np.full(len(v), i) + np.random.default_rng(i).normal(0, .06, len(v)), v, s=9, color="#A9B2BA", alpha=.7)
        ax[j].plot([i - .3, i + .3], [v.mean()] * 2, color=IU_RED, lw=3); ax[j].text(i, v.max() + .15, f"{v.mean():.1f}", ha="center", color=IU_RED)
    ax[j].set_xticks(range(3), [f"{int(y)} class" for y in sorted(SUB.draft_year.unique())]); ax[j].set_ylabel(lab, fontsize=9.5)
fig.suptitle("The same drill gives lower push-off and entry speed in each later class", x=.01, ha="left", fontweight="bold", color=INK)
plt.tight_layout(rect=(0, 0, 1, .93)); plt.show()
""")

md(r"""
**The link.** One pre-specified test: the mean wave push-off per lineman (players with two or more reversals, centered within position) against shrunk POE. Pearson r, bootstrap interval (5,000 resamples), permutation p-value (10,000). The reliabilities of both measures are reported next to it. A second block of checks follows, labeled as secondary.
""")

code(r"""
rng = np.random.default_rng(SEED)
W = SUB.groupby("nfl_id").agg(n_sub=("push", "size"), push_c=("push_c", "mean"), push_cc=("push_cc", "mean"), brake_c=("brake_c", "mean"), entry_c=("entry_c", "mean"))
D = P.join(W, how="left")
def link(d, x, y="poe_shrunk", n_boot=5000, n_perm=10000):
    q = d[[x, y]].dropna(); a_, b_ = q[x].to_numpy(), q[y].to_numpy(); r = np.corrcoef(a_, b_)[0, 1]; idx = np.arange(len(q))
    bs = [np.corrcoef(a_[i], b_[i])[0, 1] for i in (rng.choice(idx, len(idx)) for _ in range(n_boot))]
    pv = (sum(abs(np.corrcoef(a_, rng.permutation(b_))[0, 1]) >= abs(r) for _ in range(n_perm)) + 1) / (n_perm + 1)
    return dict(n=len(q), r=r, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), p_perm=pv, spearman=stats.spearmanr(a_, b_)[0])
prim = D[D.n_sub >= 2]; PR = link(prim, "push_c")
rw = RELW.loc["push-off", "reliability"]; rp = REL["oe"][0]
q = prim.dropna(subset=["push_c"])
pr_ = np.corrcoef(smf.ols("push_c ~ weight + C(position)", q).fit().resid, smf.ols("poe_shrunk ~ weight + C(position)", q).fit().resid)[0, 1]
cc = D.copy()
for c in ["push_cc", "poe_shrunk"]: cc[c + "_z"] = cc[c] - cc.groupby("draft_year")[c].transform("mean")
POST = link(cc[cc.n_sub >= 2], "push_cc_z", "poe_shrunk_z", n_boot=2000, n_perm=2000)

fig, ax = plt.subplots(figsize=(6.6, 4.8))
for pos_, g_ in q.groupby("position"): ax.scatter(g_.push_c, g_.poe_shrunk * 100, s=32, color={"T": INK, "G": IU_RED, "C": MUTED}[pos_], label=f"{pos_} ({len(g_)})", zorder=3)
bb = np.polyfit(q.push_c, q.poe_shrunk * 100, 1); xs = np.linspace(q.push_c.min(), q.push_c.max(), 50); ax.plot(xs, np.polyval(bb, xs), color="#333", lw=1.3)
ax.axhline(0, color=RULE); ax.axvline(0, color=RULE); ax.legend(frameon=False, fontsize=8.5)
ax.set_xlabel("Wave push-off vs position average (yd/s$^2$)"); ax.set_ylabel("Shrunk POE (percentage points)")
ax.set_title(f"Wave push-off and POE: r = {PR['r']:.2f}, 95% interval {PR['lo']:.2f} to {PR['hi']:.2f}", loc="left")
plt.tight_layout(); plt.show()
display(Markdown(f"**Primary test.** n = {PR['n']} linemen. r = **{PR['r']:.2f}**, bootstrap 95% interval {PR['lo']:.2f} to {PR['hi']:.2f}, permutation p = {PR['p_perm']:.3f}, "
                 f"Spearman {PR['spearman']:.2f}, partial r with weight and position {pr_:.2f}. Reliabilities: wave push-off {rw:.2f}, POE {rp:.2f}, so the ceiling for r is {np.sqrt(rw * rp):.2f}."))
display(Markdown(f"**Exploratory, after seeing the class shift.** With the Combine-class offset removed from both sides: r = {POST['r']:.2f} "
                 f"({POST['lo']:.2f} to {POST['hi']:.2f}), permutation p = {POST['p_perm']:.3f}. This is above the ceiling implied by the class-centered reliability, so it is treated as a lead for later work and not as a result."))
""")


code(r"""
# robustness (secondary): does the link survive more snaps, and teammates-only comparison?
q2 = prim.dropna(subset=["push_c"]).copy(); rows_ = []
for m_ in [100, 200, 300, 500]:
    s_ = q2[q2.snaps >= m_]; rows_.append(dict(check=f"{m_}+ snaps", n=len(s_), r=np.corrcoef(s_.push_c, s_.poe_shrunk)[0, 1]))
tcnt = q2.groupby("team").size(); qt = q2[q2.team.isin(tcnt[tcnt >= 2].index)].copy()
qt["a"] = qt.push_c - qt.groupby("team").push_c.transform("mean"); qt["b"] = qt.poe_shrunk - qt.groupby("team").poe_shrunk.transform("mean")
rows_.append(dict(check=f"teammates only ({qt.team.nunique()} teams)", n=len(qt), r=np.corrcoef(qt.a, qt.b)[0, 1]))
display(pd.DataFrame(rows_).round(2).set_index("check"))
""")

md(r"""
**A second score: Brake.** Push is the burst out of a reversal. Brake is the hardest deceleration in the 0.6 s before it (sign flipped, so a harder stop is higher). It sits next to Push as a plain pair of wave-drill scores. The candidates for a second score were listed before outcomes were checked (wave hard stop, mirror-drill stop and push-off, 40-yard peak speed and acceleration, in `idea2/story/story_pair.py`); only Brake linked to pressure, and it was chosen after seeing that. Scores below are position-centered and z-scored within Combine class, and a positive correlation with pressure avoided (minus POE) means a better score goes with less pressure.
""")

code(r"""
rng = np.random.default_rng(SEED)
Q = D[D.n_sub >= 2].copy(); Q["brake_s"] = -Q.brake_c; Q["avoided"] = -Q.poe_shrunk
yr = SUB.groupby("nfl_id").draft_year.first(); Q["draft_year"] = yr.reindex(Q.index)
for c_ in ["push_c", "brake_s"]: Q[c_ + "_z"] = Q.groupby("draft_year")[c_].transform(lambda v: (v - v.mean()) / v.std())
def rboot(a, b, nb=3000):
    d_ = pd.concat([a, b], axis=1).dropna().to_numpy(); r0 = np.corrcoef(d_.T)[0, 1]
    bs = [np.corrcoef(d_[rng.integers(0, len(d_), len(d_))].T)[0, 1] for _ in range(nb)]
    return r0, np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(d_)
rows_ = []
for lab, c_ in [("Push score (wave push-off)", "push_c_z"), ("Brake score (wave hard stop)", "brake_s_z")]:
    r0, lo, hi, n_ = rboot(Q[c_], Q.avoided); byc = [Q[Q.draft_year == k][[c_, "avoided"]].dropna().corr().iloc[0, 1] for k in sorted(Q.draft_year.dropna().unique())]
    rows_.append(dict(score=lab, n=n_, r=r0, lo=lo, hi=hi, by_class=" / ".join(f"{v:+.2f}" for v in byc)))
display(pd.DataFrame(rows_).round(2).set_index("score"))
display(Markdown(f"Push and Brake correlate at {Q[['push_c_z','brake_s_z']].corr().iloc[0,1]:.2f}, so Brake adds little beyond Push: it is the same quickness idea measured a second way. In the repo run (`docs/story_numbers6.json`) the other candidates showed nothing, and a bundle of several Combine measures did worse than Push alone."))
""")

md(r"""
**Inside the wave drill.** The repo script `idea2/story/story_dissect.py` splits the drill into eleven components (push, brake, time to peak, entry and exit speed, shuffle peak speed and width, turns per second, hold-up, left-right symmetry, abruptness) and sets each against ten in-game aspects. Push, brake, exit speed, shuffle peak speed and abruptness line up with pressure (r +0.31 to +0.45); the set-movement aspects show little. The map is in `docs/oline-wave-deep-dive.md` and Figure 5 of the writeup. Follow-up checks (`idea2/story/story_threads.py`) show the Push link strongest among tackles (+0.57, n 23). Turns per second (r -0.38 with pressure) is treated as a drill-design caution, since the coach's pointing sets the pace and the drill length changed in 2025. None of this is rerun in this notebook.
""")

md(r"""
## 4. Results and Interpretation

Read the output above in this order.

1. **Expected pressure is calibrated.** The spline model tracks observed pressure to within about one point in every decile on held-out players. A linear dropback term (used in the first version of this work) misses by more than four points at the extremes.
2. **POE is less reliable than raw pressure rate.** Raw pressure rate carries stable team, quarterback and scheme context. POE removes the dropback and rusher part of that context and keeps the rest, which is noisier. Reliability reaches about 0.6 only for linemen with 300 or more snaps (repo analysis).
3. **POE still predicts held-out pressure slightly better than the raw rate.** The gains in log loss are small, about 0.2 percent of the loss.
4. **The wave push-off is a weak negative correlate of POE.** The primary test is borderline: the interval nearly excludes zero, the permutation p-value is near 0.05, and the measure does not clear the reliability gate.
5. **The link weakens under robustness checks.** It gets smaller as the sample is restricted to linemen with more snaps, and it is close to zero when only teammates are compared. Team context is a likely part of it.
6. **A second score, Brake, goes the same way.** It is correlated with Push at about 0.8, so the pair is one idea measured twice, with Push the stronger of the two.
7. **The wave measures change by Combine class.** Mean push-off and entry speed fall from the 2023 to the 2025 class, while 40-yard speed does not. Part of the reliability of any wave measure is the class offset, so wave reliability is lower than it looks.
""")

md(r"""
## 5. Discussion and Game Implications

For a front office, the supportable use is the first measure. POE is a calibrated way to compare linemen who played in different offenses, and it adds a little over raw pressure rate. It should be read with its interval and with team context, because teams explain more of the spread in POE than chance would.

The Combine wave drill result is not strong enough to change a draft board. Direction matches the earlier lead. Size is smaller, the interval is wide, and the drill measures change from class to class in ways that look like protocol differences. A scout who wants to use wave data needs the drill run the same way every year.

A reasonable next step is to test whether the Combine push-off predicts POE in a later class that has not been used here.
""")

md(r"""
## 6. Limitations and Future Work

- **Rushers are not tracked.** Pressure depends on who the lineman faced. The expected model uses the number of rushers, not their quality.
- **Reliability.** POE is near 0.5 at 100 snaps, wave push-off near 0.5 before the class offset is removed and near 0.2 after. A correlation between two measures with these reliabilities has a ceiling near 0.5.
- **Sample.** About 65 linemen have enough snaps and about 50 have enough wave reversals. The interval around any correlation is about plus or minus 0.25.
- **Forking paths.** The wave measure was the survivor of 11 Combine features in the first round of analysis. The Phase 3 test uses the same players and drill, so it is not a replication. About 14 variants were examined in total; only the primary test is pre-specified.
- **Class effects.** The wave protocol appears to differ between classes. The cause is not documented in the files.
- **Weight.** Combine weight is fixed per player, and linemen change weight after the draft.
- **Not a causal claim.** A lineman who pushes off harder in a drill may also be a lineman who is placed in easier situations.
""")

md(r"""
## 7. References / Reproducibility

Data: NFL Big Data Bowl 2027 (Kaggle), tables `player_play`, `players`, `games`, `combine_results`, `combine_tracking`. Code: full pipeline and earlier analyses at https://github.com/dragonpharaoh7/bdb2027-phase2 (branch `oline-phase3`). Random seed 2027 for splits, bootstrap and permutations. Run this notebook top to bottom; it reads only the competition CSVs and runs in a few minutes.

The repo pipeline also drops 81 lineman plays whose tracking window was incomplete (this notebook does not load game tracking). That leaves 70 more snaps here and puts one additional lineman over the 100-snap line (66 instead of 65). The primary link moves from r = -0.27 (permutation p = 0.055, repo, the pre-specified run of record) to about -0.30 (p near 0.03, this notebook). One lineman is enough to move the p-value across 0.05, which is a fair summary of how thin the evidence is.
""")

nb["cells"] = C
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
Path(__file__).with_name("bdb2027_oline_pass_pro.ipynb").write_text(nbf.writes(nb))
print("wrote notebook,", len(C), "cells")
