"""Story figures and numbers for the simplified OL write-up.
Run from repo root after idea2/phase3/a_validate_poe.py, b_wave_subreps.py, c_link.py:
    PYTHONPATH=. python idea2/story/story_figures.py
Writes figures/story/*.png and docs/story_numbers.json. Seed 2027.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import OUT, FIG as _F, CLEAN, SEED, IU_RED, INK, MUTED, RULE, fisher_ci  # noqa
FIG = ROOT / "figures" / "story"; FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(SEED)
GRAY = "#A9B2BA"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.titlecolor": INK})
SRC = "Source: NFL Big Data Bowl 2027 Combine and game tracking, 2023 to 2025 classes."

D = pd.read_parquet(OUT / "link_table.parquet")
q = D[D.n_sub >= 2].dropna(subset=["push_c", "poe_shrunk"]).copy()
q["push_cc"] = q.push_c - q.groupby("draft_year").push_c.transform("mean")
q["poe_pp"] = q.poe_shrunk * 100
N = {"n": len(q)}

def boot_r(x, y, n=5000):
    i = np.arange(len(x)); o = []
    for _ in range(n):
        b = rng.choice(i, len(i)); o.append(np.corrcoef(x[b], y[b])[0, 1])
    return np.percentile(o, [2.5, 97.5])

# ---- numbers ----
x, y = q.push_c.to_numpy(), q.poe_pp.to_numpy()
r = np.corrcoef(x, y)[0, 1]; lo, hi = boot_r(x, y)
N["pooled"] = dict(r=r, lo=lo, hi=hi)
xc = q.push_cc.to_numpy(); yc = (q.poe_shrunk - q.groupby("draft_year").poe_shrunk.transform("mean")).to_numpy() * 100
rc = np.corrcoef(xc, yc)[0, 1]; lc, hc = boot_r(xc, yc)
N["within_class"] = dict(r=rc, lo=lc, hi=hc)
N["by_class"] = {}
for yr, g in q.groupby("draft_year"):
    rr = np.corrcoef(g.push_c, g.poe_pp)[0, 1]; l, h = fisher_ci(rr, len(g))
    N["by_class"][int(yr)] = dict(n=len(g), r=rr, lo=l, hi=h)

# terciles of push-off within class and position-centered score
q["tier"] = pd.qcut(q.push_cc.rank(method="first"), 3, labels=["Slowest third", "Middle third", "Quickest third"])
T = q.groupby("tier", observed=True).agg(n=("poe_pp", "size"), poe=("poe_pp", "mean"), rate=("pressure_rate", "mean"))
bt = {}
for t, g in q.groupby("tier", observed=True):
    v = g.poe_pp.to_numpy(); m = [rng.choice(v, len(v)).mean() for _ in range(5000)]
    bt[t] = np.percentile(m, [2.5, 97.5])
top, bot = q[q.tier == "Quickest third"].poe_pp.to_numpy(), q[q.tier == "Slowest third"].poe_pp.to_numpy()
d = [rng.choice(top, len(top)).mean() - rng.choice(bot, len(bot)).mean() for _ in range(5000)]
N["terciles"] = {t: dict(n=int(T.loc[t, "n"]), poe_pp=float(T.loc[t, "poe"]), lo=float(bt[t][0]), hi=float(bt[t][1]),
                         raw_rate_pct=float(T.loc[t, "rate"] * 100)) for t in T.index}
N["tercile_gap_pp"] = dict(diff=float(top.mean() - bot.mean()), lo=float(np.percentile(d, 2.5)), hi=float(np.percentile(d, 97.5)))
N["sd_push_yd_s2"] = float(q.push_c.std())
N["pressure_rate_all_pct"] = float(q.pressure_rate.mean() * 100)

# teammates only (same team, within-team centering) and mirror drill, for the "where it stops" panel
tm = q.copy(); tm["tc"] = tm.groupby("team").team.transform("size")
tm = tm[tm.tc >= 2]
tm["pc"] = tm.push_c - tm.groupby("team").push_c.transform("mean"); tm["oc"] = tm.poe_pp - tm.groupby("team").poe_pp.transform("mean")
rt = np.corrcoef(tm.pc, tm.oc)[0, 1]; lt, ht = fisher_ci(rt, len(tm))
N["teammates"] = dict(n=len(tm), teams=int(tm.team.nunique()), r=rt, lo=lt, hi=ht)
tb = json.load(open(ROOT / "docs/phase3_tables/G_mirror.json"))["link_position_centered"]
N["mirror"] = dict(n=tb["n"], r=tb["r"], lo=tb["lo"], hi=tb["hi"])
R = json.load(open(ROOT / "docs/phase3_tables/C_results.json"))["primary"]
N["reliability"] = dict(wave=R["rel_wave"], poe=R["rel_poe"])
json.dump(N, open(ROOT / "docs" / "story_numbers.json", "w"), indent=1, default=float)
print(json.dumps(N, indent=1, default=float))

# ---- Figure 1: what the drill measures ----
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
w = c[c.drill_name.eq("FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE") & c.entity_type.eq("PLAYER") & ~c.glitch_track].copy()
w["time"] = pd.to_datetime(w.time); w = w.sort_values(["event_id", "time"])
w["t"] = (w.time - w.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
S = pd.read_parquet(OUT / "wave_subreps.parquet")
cnt = S.groupby("event_id").size(); ev = cnt[cnt == 4].index
pick = S[S.event_id.isin(ev)].groupby("event_id").push.mean().sort_values().index
e = pick[len(pick) // 2]
r1 = w[w.event_id == e]; t = r1.t.to_numpy(); a = r1.a_sg.to_numpy(); s = r1.s_sg.to_numpy()
ss = S[S.event_id == e]
fig, ax = plt.subplots(figsize=(9, 4.6))
tend = ss.t_trough.max() + 1.2
m = t <= tend
ax.plot(t[m], a[m], color=GRAY, lw=2); ax.axhline(0, color=RULE, lw=1)
for _, row in ss.iterrows():
    tt = row.t_trough; ax.axvline(tt, color=MUTED, ls=":", lw=1)
    ax.plot(tt + row.t_push, row.push, "o", color=IU_RED, ms=9)
    ax.annotate(f"{row.push:.1f}", (tt + row.t_push, row.push), xytext=(0, 9), textcoords="offset points", ha="center", color=IU_RED, fontsize=10, fontweight="bold")
ax.text(ss.t_trough.iloc[1] + .08, a[m].min() * .98, "dotted lines: lineman reverses direction", color=MUTED, fontsize=9, va="bottom")
ax.set_xlabel("Seconds into the rep"); ax.set_ylabel("Acceleration (yd/s$^2$)")
ax.set_title("Push-off is the burst out of each direction change", loc="left")
ax.text(0.30, 0.97, "crimson dot: push-off, the peak acceleration\nin the 0.6 s after each reversal", transform=ax.transAxes, ha="left", va="top", color=IU_RED, fontsize=10, bbox=dict(fc="white", ec="none", pad=2))
ax.set_ylim(top=a[m].max() + 1.2)
fig.text(0.01, 0.005, "Source: NFL Combine tracking, 5-yard wave drill, one offensive lineman. Smoothed with a Savitzky-Golay filter.", fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(FIG / "story_fig1_pushoff.png", dpi=200); plt.close()

# ---- Figure 2: terciles ----
g = N["tercile_gap_pp"]
fig, ax = plt.subplots(figsize=(8.4, 5))
order = ["Slowest third", "Middle third", "Quickest third"]
for i, tname in enumerate(order):
    v = q[q.tier == tname].poe_pp.to_numpy(); jit = rng.normal(0, .05, len(v))
    ax.scatter(np.full(len(v), i) + jit - 0.0, v, s=22, color=GRAY if tname != "Quickest third" else "#D9A3A3", zorder=2)
    mm = N["terciles"][tname]
    col = IU_RED if tname == "Quickest third" else MUTED
    ax.plot([i - .28, i + .28], [mm["poe_pp"]] * 2, color=col, lw=4, zorder=3)
    ax.plot([i + .33] * 2, [mm["lo"], mm["hi"]], color=col, lw=1.5)
    ax.text(i - .33, mm["poe_pp"] + (.25 if tname == "Middle third" else 0), f"{mm['poe_pp']:+.1f}", ha="right", va="center", color=col, fontsize=11, fontweight="bold")
ax.axhline(0, color=INK, lw=1); ax.text(2.45, 0.1, "as expected", color=MUTED, fontsize=9, ha="right", va="bottom")
ax.set_xticks(range(3), [f"{o}\n(n = {N['terciles'][o]['n']})" for o in order])
ax.set_ylabel("Pressure allowed over expected\n(percentage points, one dot per lineman)")
ax.set_title(f"The quickest third at the wave drill allowed 1.3 fewer pressure points than the slowest third, given the situations faced", loc="left", fontsize=11.5, wrap=True)
ax.set_xlim(-.6, 2.5)
fig.text(0.01, 0.005, f"Thirds of push-off among linemen of the same position and Combine class. Bars show 95% intervals for each mean; gap interval {g['lo']:.1f} to {g['hi']:.1f}. Observed minus expected pressure, 50 linemen with 100+ pass snaps. {SRC}", fontsize=7, color=MUTED, wrap=True)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(FIG / "story_fig2_terciles.png", dpi=200); plt.close()

# ---- Figure 3: how far the link goes ----
rows = [("All 50 linemen, as planned", N["pooled"], IU_RED),
        ("Within each Combine class", N["within_class"], IU_RED)]
for yr, v in N["by_class"].items(): rows.append((f"  {yr} class (n = {v['n']})", dict(r=v["r"], lo=v["lo"], hi=v["hi"]), INK))
rows += [(f"Teammates only ({N['teammates']['n']} linemen, {N['teammates']['teams']} teams)", N["teammates"], MUTED),
         (f"Mirror drill instead of wave ({N['mirror']['n']})", N["mirror"], MUTED)]
fig, ax = plt.subplots(figsize=(9, 4.8))
for i, (lab, v, col) in enumerate(rows[::-1]):
    ax.plot([v["lo"], v["hi"]], [i, i], color=col, lw=2.2); ax.plot(v["r"], i, "o", color=col, ms=9)
    ax.text(max(v["hi"], 0) + .04, i, f"{v['r']:+.2f}", va="center", color=col, fontsize=10, fontweight="bold")
ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]], fontsize=10)
ax.axvline(0, color=INK, lw=1); ax.text(0.02, -0.75, "no link", color=MUTED, fontsize=9)
ax.set_xlim(-0.85, 0.7); ax.set_xlabel("Correlation of wave push-off with pressure over expected\n(negative: quicker push-off, less pressure)")
fig.suptitle("Quicker push-off goes with less pressure in each class, but not among teammates", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Intervals are 95%. Within-class and by-class views were chosen after the class differences were seen. Source: BDB 2027 tracking, 2023-25.", fontsize=7, color=MUTED)
ax.set_ylim(-1, len(rows) - .4)
fig.tight_layout(rect=(0, .03, 1, .94)); fig.savefig(FIG / "story_fig3_link_strength.png", dpi=200); plt.close()
