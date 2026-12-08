"""Q4: protocol drift by Combine class. Rep-level descriptors for every drill x position group; class contrasts in full, BH-corrected."""
import json
from scipy import stats
from mcommon import *

c = tracking(positions=None)
pl = players()[["nfl_id", "draft_year", "combine_position"]]
rows = []
for e, r in c.groupby("event_id", sort=False):
    t, s, a = r.t.to_numpy(), r.s_sg.to_numpy(), r.a_sg.to_numpy(); x, y = r.x.to_numpy(), r.y.to_numpy()
    if len(t) < 10 or np.isnan(s).any(): continue
    step = np.hypot(np.diff(x), np.diff(y))
    pk, _ = find_peaks(-s, height=-1.2, distance=8)
    pk = [i for i in pk if t[i] >= 0.6 and i < len(t) - 3]
    rows.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), drill=r.drill_name.iloc[0], duration=t[-1], frames=len(t),
                     path_len=step.sum(), start_x=x[0], start_y=y[0], n_troughs=len(pk), peak_speed=s.max(), peak_accel=a.max(),
                     mean_speed=s.mean(), net_disp=np.hypot(x[-1] - x[0], y[-1] - y[0])))
R = pd.DataFrame(rows).merge(pl, on="nfl_id", how="left")
R.to_parquet(OUT / "rep_descriptors_all.parquet")
DESC = ["duration", "path_len", "net_disp", "start_x", "start_y", "n_troughs", "peak_speed", "peak_accel", "mean_speed"]
out = []
for (drill, grp), g in R.groupby(["drill", "combine_position"]):
    n = g.groupby("draft_year").nfl_id.nunique()
    if len(n) < 3 or n.min() < 10: continue
    # one rep per player per drill: first rep in time order is not defined across events; use the mean over a player's reps
    gp = g.groupby(["nfl_id", "draft_year"])[DESC].mean().reset_index()
    for d in DESC:
        grs = [gp[gp.draft_year == y][d].dropna().to_numpy() for y in (2023, 2024, 2025)]
        if min(len(z) for z in grs) < 10: continue
        F, p = stats.f_oneway(*grs)
        # Welch-style: Kruskal as robustness
        H, pk_ = stats.kruskal(*grs)
        a_, b_ = grs[2], grs[0]; sp = np.sqrt(((len(a_) - 1) * a_.var(ddof=1) + (len(b_) - 1) * b_.var(ddof=1)) / (len(a_) + len(b_) - 2))
        gval = (a_.mean() - b_.mean()) / sp * (1 - 3 / (4 * (len(a_) + len(b_)) - 9))
        rng = np.random.default_rng(SEED); bs = []
        for _ in range(1000):
            aa = rng.choice(a_, len(a_)); bb = rng.choice(b_, len(b_))
            s_ = np.sqrt(((len(aa) - 1) * aa.var(ddof=1) + (len(bb) - 1) * bb.var(ddof=1)) / (len(aa) + len(bb) - 2)); bs.append((aa.mean() - bb.mean()) / s_)
        eta = (sum(len(z) * (z.mean() - np.concatenate(grs).mean()) ** 2 for z in grs)) / ((np.concatenate(grs) - np.concatenate(grs).mean()) ** 2).sum()
        out.append(dict(drill=drill, group=grp, desc=d, n23=len(grs[0]), n24=len(grs[1]), n25=len(grs[2]), m23=grs[0].mean(), m24=grs[1].mean(),
                        m25=grs[2].mean(), g_25_vs_23=gval, g_lo=np.percentile(bs, 2.5), g_hi=np.percentile(bs, 97.5), eta2=eta, p_anova=p, p_kruskal=pk_))
D = pd.DataFrame(out)
from statsmodels.stats.multitest import multipletests
D = D.dropna(subset=["p_anova"]).reset_index(drop=True)
D["q_bh"] = multipletests(D.p_anova, method="fdr_bh")[1]
D.to_csv(MT / "M4_drift_all.csv", index=False)
print(len(D), "cells; q<0.05:", int((D.q_bh < 0.05).sum()))
# OL headline view
ol = D[D.group == "OL"]
print(ol.sort_values("p_anova").head(25)[["drill", "desc", "n23", "n24", "n25", "m23", "m24", "m25", "g_25_vs_23", "eta2", "p_anova", "q_bh"]].round(4).to_string(index=False))
print("share of OL cells q<0.05 by drill:\n", ol.groupby("drill").apply(lambda z: f"{(z.q_bh<0.05).sum()}/{len(z)}").to_string())
print("share of non-OL cells q<0.05 by group:\n", D.groupby("group").apply(lambda z: f"{(z.q_bh<0.05).sum()}/{len(z)}").to_string())
# wave across groups
wv = D[D.drill.str.contains("WAVE|SLIDE_AND_SHUFFLE")]
print(wv.sort_values(["drill", "group", "desc"])[["drill", "group", "desc", "n23", "n24", "n25", "m23", "m24", "m25", "g_25_vs_23", "q_bh"]].round(3).to_string(index=False))
