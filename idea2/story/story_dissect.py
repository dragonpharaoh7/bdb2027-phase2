"""Wave-drill deep dive: break the drill into components and line each up with in-game aspects.
Exploratory map. Every component and aspect is oriented so that higher is 'more of the quality named' (see labels),
position-centered, then centered within Combine class (z) so each cell compares like with like. Cells are Pearson r with
Fisher 95% intervals. Run from repo root after idea2/phase3 a, b, c:   PYTHONPATH=. python idea2/story/story_dissect.py
Writes docs/story_numbers7.json, figures/story/story_fig5_dissect.png, docs/wave_components_by_game.csv"""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.signal import find_peaks
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"idea2"/"phase3"))
from common import OUT, CLEAN, PQ, KEYS, load_snaps, IU_RED, INK, MUTED, RULE, fisher_ci  # noqa
FIG = ROOT/"figures"/"story"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":MUTED,"font.size":10.5})
L = pd.read_parquet(OUT/"link_table.parquet"); S = pd.read_parquet(OUT/"wave_subreps.parquet")
pl = pd.read_parquet(PQ/"nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")

# ---- drill components, per player ----
c = pd.read_parquet(CLEAN/"combine_tracking.parquet")
w = c[c.drill_name.eq("FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE") & c.entity_type.eq("PLAYER") & ~c.glitch_track].copy()
w["time"] = pd.to_datetime(w.time); w = w.sort_values(["event_id","time"])
w["t"] = (w.time - w.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
def phase_end(t, s):
    i = int(np.argmax(s)); pre = np.flatnonzero(s[:i] < 2.0); return t[pre[-1]] if len(pre) else t[i]
reps = []
for e, r in w.groupby("event_id"):
    t, s, a, x, y = (r[k].to_numpy() for k in ["t","s_sg","a_sg","x","y"])
    if np.isnan(s).any() or np.isnan(a).any(): continue
    te = phase_end(t, s); sh = (t <= te) & (t >= 0.5)
    if sh.sum() < 10: continue
    j = np.gradient(a[sh], 0.1)
    reps.append(dict(event_id=e, nfl_id=int(r.nfl_id.iloc[0]), shuffle_peak_speed=s[sh].max(), width=max(np.ptp(x[sh]), np.ptp(y[sh])),
                     jerk=np.abs(j).mean(), dur=te))
Rp = pd.DataFrame(reps)
pk = S.groupby("event_id").size().rename("n_rev"); Rp = Rp.join(pk, on="event_id"); Rp["n_rev"] = Rp.n_rev.fillna(0); Rp["tempo"] = Rp.n_rev / Rp.dur
Pl = Rp.groupby("nfl_id").agg(shuffle_peak_speed=("shuffle_peak_speed","mean"), width=("width","mean"), jerk=("jerk","mean"), tempo=("tempo","mean"))
g = S.groupby("nfl_id")
Pl["push"] = g.push.mean(); Pl["brake"] = -g.brake.mean(); Pl["quick_peak"] = -g.t_push.mean(); Pl["entry"] = g.entry.mean(); Pl["exit"] = g.exit.mean()
Pl["n_sub"] = g.size()
def fade(x):
    x = x.sort_values("t_trough"); h = len(x)//2
    return x.push.iloc[len(x)-h:].mean() - x.push.iloc[:h].mean() if h >= 1 else np.nan
Pl["hold_up"] = g.apply(fade)                       # later minus earlier reversals: higher = holds up
def asym(x):
    a = x[x.type.str.startswith("y+")].push.mean(); b = x[x.type.str.startswith("y-")].push.mean(); return -abs(a-b)
Pl["symmetry"] = g.apply(asym)                      # higher = same push both directions
Pl["abrupt"] = Pl.jerk                              # higher = more abrupt (jerk); scales with how hard the turns are
Pl = Pl[Pl.n_sub >= 2]
Pl["pos"] = pl.nfl_position.reindex(Pl.index); Pl["cls"] = pl.draft_year.reindex(Pl.index)
comp = {"push":"Push: acceleration out of each turn","brake":"Brake: deceleration into each turn","quick_peak":"Quick peak: time to reach the push",
        "entry":"Entry speed into the turn","exit":"Exit speed out of the turn","shuffle_peak_speed":"Shuffle peak speed","width":"Shuffle width (distance covered)",
        "tempo":"Tempo: turns per second","hold_up":"Hold-up: later turns vs earlier","symmetry":"Symmetry: push left vs right","abrupt":"Abruptness (jerk through the shuffle)"}
for k in comp: Pl[k] = Pl[k] - Pl.groupby("pos")[k].transform("mean")
Z = Pl[list(comp)].copy()
for k in comp: Z[k] = Z[k] - Pl.groupby("cls")[k].transform("mean")
Z = Z.div(Z.std())

# ---- in-game aspects, per player ----
f = load_snaps(); ids = L.index
P = f[f.nfl_id.isin(ids)].groupby("nfl_id").agg(rate=("y","mean"))
P["poe"] = L.poe_shrunk; P["ppoe"] = L.ppoe
pp = pd.read_parquet(CLEAN/"player_play.parquet", columns=KEYS+["sack_allowed"]); f2 = f.merge(pp, on=KEYS, how="left", suffixes=("","_pp"))
P["sack"] = f2[f2.nfl_id.isin(ids)].assign(s=lambda d: d.sack_allowed.fillna(0).astype(float)).groupby("nfl_id").s.mean()
ft = pd.read_parquet(CLEAN/"ol_passset_features.parquet"); ft = ft[ft.dropback_duration > 2]
mv = ft.groupby("nfl_id").agg(retreat=("retreat_depth","mean"), accel05=("peak_accel_05","mean"), speed=("peak_speed","mean"), pos=("nfl_position","first"), n=("pressure_allowed","size")); mv = mv[mv.n >= 100]
win = pd.read_parquet(CLEAN/"ol_passset_window.parquet", columns=["game_id","play_id","nfl_id","x","y","s_sg","a_sg","t","glitch_track"]); win = win[~win.glitch_track]
win = win.merge(ft[KEYS if False else ["game_id","play_id","nfl_id"]], on=["game_id","play_id","nfl_id"])
def first_move(d):
    m = d[(d.t >= 0) & (d.s_sg > 1.0)]; return m.t.min() if len(m) else np.nan
fm = win.groupby(["game_id","play_id","nfl_id"]).apply(first_move).groupby("nfl_id").mean()
sb = win[(win.t >= 0) & (win.t <= 1.5)].groupby(["game_id","play_id","nfl_id"]).a_sg.min().groupby("nfl_id").mean()
mv["start"] = -fm.reindex(mv.index); mv["set_brake"] = -sb.reindex(mv.index)
# gap control (as in story_measures): change in lateral gap to the neighbouring same-team lineman, snap to 1.0 s
tm = pp.merge(pd.read_parquet(CLEAN/"player_play.parquet", columns=KEYS+["team_abbr"]), on=KEYS)[KEYS+["team_abbr"]].drop_duplicates()
at = lambda t_: win[(win.t - t_).abs() < 0.06].groupby(["game_id","play_id","nfl_id"])[["x","y"]].mean()
d = at(0.0).join(at(1.0), lsuffix="0", rsuffix="1", how="inner").reset_index().merge(tm, on=KEYS)
rr = []
for (gm_, pm_, tm_), s in d.groupby(["game_id","play_id","team_abbr"]):
    if len(s) < 2: continue
    s = s.sort_values("y0").reset_index(drop=True)
    for i in range(len(s)-1):
        a, b = s.loc[i], s.loc[i+1]; g0 = b.y0-a.y0; g1 = b.y1-a.y1
        if g0 > 3.5 or g0 < 0.3: continue
        rr += [(a.nfl_id, g1-g0), (b.nfl_id, g1-g0)]
G = pd.DataFrame(rr, columns=["nfl_id","dg"]).groupby("nfl_id").dg.agg(["mean","count"]).query("count >= 30")
mv["gap_held"] = -G["mean"].reindex(mv.index)
asp = pd.DataFrame(index=sorted(set(P.index) | set(mv.index)))
asp["Less pressure over expected"] = -P.poe; asp["Lower raw pressure rate"] = -P.rate; asp["Lower peak pressure probability"] = -P.ppoe; asp["Fewer sacks"] = -P.sack
for k, lab in [("retreat","Deeper retreat in the set"),("accel05","First-step acceleration in the set"),("speed","Peak speed in the set"),("set_brake","Hard braking in the set"),
               ("start","Quicker first movement"),("gap_held","Gap held to neighbor")]:
    asp[lab] = mv[k] - mv.groupby("pos")[k].transform("mean")
for k in ["Less pressure over expected","Lower raw pressure rate","Lower peak pressure probability","Fewer sacks"]:
    pass
cls_a = pl.draft_year.reindex(asp.index)
ZA = asp - asp.groupby(cls_a).transform("mean")

def rci(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0,1]; lo, hi = fisher_ci(r, len(d)); return float(r), float(lo), float(hi), len(d)
cells = {}
for k in comp:
    for a in asp.columns:
        r, lo, hi, n = rci(Z[k], ZA[a]); r0 = rci(Pl[k], asp[a])
        cells[f"{k}|{a}"] = dict(r_cc=r, lo=lo, hi=hi, n=n, r_pos=r0[0])
cc = Z.corr()
json.dump(dict(cells=cells, component_corr=cc.round(3).to_dict(), n_players=len(Pl), comps=comp), open(ROOT/"docs"/"story_numbers7.json","w"), indent=1)
for a in asp.columns:
    print(a, " ".join(f"{k}:{cells[k+'|'+a]['r_cc']:+.2f}{'*' if cells[k+'|'+a]['lo']>0 or cells[k+'|'+a]['hi']<0 else ''}" for k in comp), "n", cells[f"push|{a}"]["n"])
print(cc.round(2).to_string())

# ---- figure 7 ----
ks = list(comp); aa = list(asp.columns)
M = np.array([[cells[f"{k}|{a}"]["r_cc"] for a in aa] for k in ks]); sig = np.array([[cells[f"{k}|{a}"]["lo"] > 0 or cells[f"{k}|{a}"]["hi"] < 0 for a in aa] for k in ks])
fig, axs = plt.subplots(1, 2, figsize=(14.5, 6.2), gridspec_kw={"width_ratios": [1.5, 1]})
ax = axs[0]; im = ax.imshow(M, cmap="RdBu_r", vmin=-.6, vmax=.6, aspect="auto")
for i in range(len(ks)):
    for j in range(len(aa)):
        ax.text(j, i, f"{M[i,j]:+.2f}", ha="center", va="center", fontsize=8.5, color="white" if abs(M[i,j]) > .38 else INK, fontweight="bold" if sig[i,j] else "normal")
ax.set_xticks(range(len(aa)), aa, rotation=40, ha="right", fontsize=9); ax.set_yticks(range(len(ks)), [comp[k] for k in ks], fontsize=9.5)
ax.axvline(3.5, color="white", lw=4); ax.set_title("Wave-drill component by in-game aspect (correlation)", loc="left", fontsize=12, fontweight="bold", color=INK)
ax = axs[1]; im2 = ax.imshow(cc.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
for i in range(len(ks)):
    for j in range(len(ks)): ax.text(j, i, f"{cc.values[i,j]:.1f}".replace("0.", ".").replace("-.", "-."), ha="center", va="center", fontsize=7.5, color="white" if abs(cc.values[i,j]) > .6 else INK)
ax.set_xticks(range(len(ks)), [k.replace("_"," ") for k in ks], rotation=60, ha="right", fontsize=8.5); ax.set_yticks([])
ax.set_title("How much the components overlap", loc="left", fontsize=12, fontweight="bold", color=INK)
fig.suptitle("What the wave drill tells us: pressure outcomes line up with Push and Brake, set movement mostly does not", x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Higher = more of the named quality, position-centered and centered within Combine class. Bold = 95% interval excludes zero. Pressure columns: 65 linemen with 100+ snaps; set columns: 100+ pass sets; 33 to 50 with wave scores. Source: BDB 2027.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .93)); fig.savefig(FIG/"story_fig5_dissect.png", dpi=200); plt.close()
