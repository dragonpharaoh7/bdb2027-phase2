"""Slide-sized figures for the deck (large type, one idea each). Run from repo root after the story scripts:
    PYTHONPATH=. python docs/story_deck/slide_figures.py     Writes figures/story/deck/*.png"""
import json, runpy
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"figures"/"story"/"deck"; OUT.mkdir(parents=True, exist_ok=True)
T = runpy.run_path(str(ROOT/"idea2"/"story"/"story_threads.py")); g = T["g"]
R, POE, SPD = T["R"], T["POE"], T["SPD"]
Z, cls, cells, comp, asp, cc = (g[k] for k in ["Z","cls","cells","comp","asp","cc"]) if "cls" in g else (g["Z"], T["cls"], g["cells"], g["comp"], g["asp"], g["cc"])
IU_RED, INK, MUTED, RULE = T["IU_RED"], T["INK"], T["MUTED"], T["RULE"]; GRAY = "#A9B2BA"; CM = {2023: GRAY, 2024: INK, 2025: IU_RED}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "font.size": 13, "axes.labelsize": 13})
def save(fig, name): fig.tight_layout(); fig.savefig(OUT/name, dpi=200); plt.close(fig)
def forest(ax, items, xlim, xlabel):
    for i, (lb, d, col) in enumerate(items):
        yy = len(items)-1-i
        if d is None: continue
        ax.plot([d["lo"], d["hi"]], [yy, yy], color=col, lw=3); ax.plot(d["r"], yy, "o", color=col, ms=11, zorder=3); ax.text(xlim[1], yy, f"n {d['n']}", ha="right", va="center", color=MUTED, fontsize=11)
    ax.set_yticks(range(len(items)), [i[0] for i in items][::-1], fontsize=13); ax.axvline(0, color=INK, lw=1.2); ax.set_xlim(*xlim); ax.set_xlabel(xlabel)
# tempo: two scatters
fig, axs = plt.subplots(1, 2, figsize=(8.2, 4.6))
for ax, y, yl, mult, ttl in [(axs[0], POE, "Pressure avoided vs expected (points)", 100, "Pressure"), (axs[1], SPD, "Peak speed in the set (yd/s)", 1, "Set speed")]:
    q = pd.concat([Z.tempo.rename("x"), y.rename("y"), cls.reindex(Z.index).rename("c")], axis=1).dropna()
    for k, gg in q.groupby("c"): ax.scatter(gg.x, gg.y*mult, s=36, color=CM[int(k)], zorder=3, label=str(int(k)))
    b = np.polyfit(q.x, q.y*mult, 1); xs = np.linspace(q.x.min(), q.x.max(), 30); ax.plot(xs, np.polyval(b, xs), color=IU_RED, lw=3)
    ax.axhline(0, color=RULE); ax.axvline(0, color=RULE); ax.set_ylabel(yl, fontsize=12); ax.set_xlabel("Turns per second (SD)", fontsize=12)
    ax.set_title(f"{ttl}: r {np.corrcoef(q.x, q.y)[0,1]:+.2f}", loc="left", fontsize=14, fontweight="bold", color=INK)
axs[0].set_ylim(top=4.3); axs[0].legend(frameon=False, fontsize=10, ncol=3, loc="upper right", columnspacing=.6, handletextpad=.1)
save(fig, "s_tempo.png")
# checks forest
fig, ax = plt.subplots(figsize=(8.2, 4.8)); P_, T_ = R["push_poe"], R["tempo"]
items = [("Push, all linemen", P_["all"], IU_RED), ("2023 class", P_["by_class"][2023], INK), ("2024 class", P_["by_class"][2024], INK), ("2025 class", P_["by_class"][2025], INK),
         ("Tackles", P_["by_pos"]["T"], IU_RED), ("Guards", P_["by_pos"]["G"], MUTED), ("Tempo, all linemen", T_["poe"], IU_RED), ("Tempo, after Push", T_["poe_given_push"], INK)]
forest(ax, items, (-1, 1), "Correlation with pressure avoided"); save(fig, "s_checks.png")
# pair: candidates
N6 = json.load(open(ROOT/"docs"/"story_numbers6.json"))["less_pressure"]
fig, ax = plt.subplots(figsize=(8.2, 4.8))
def j(k): d = N6[k]; return dict(r=d["r"], lo=d["lo"], hi=d["hi"], n=d["n"])
items = [("Push (wave push-off)", j("wave"), IU_RED), ("Brake (wave hard stop)", j("wave_brake"), IU_RED), ("Mirror drill hard stop", j("mirror_brake"), MUTED), ("Mirror drill push-off", j("mirror"), MUTED), ("40-yard peak speed", j("f_speed"), MUTED), ("40-yard peak acceleration", j("f_accel"), MUTED)]
forest(ax, items, (-0.6, 0.8), "Correlation with pressure avoided"); save(fig, "s_pair.png")
# heatmap (full width)
ks = list(comp); aa = list(asp.columns); M = np.array([[cells[f"{k}|{a}"]["r_cc"] for a in aa] for k in ks]); sig = np.array([[cells[f"{k}|{a}"]["lo"] > 0 or cells[f"{k}|{a}"]["hi"] < 0 for a in aa] for k in ks])
fig, ax = plt.subplots(figsize=(12.3, 5.2)); ax.imshow(M, cmap="RdBu_r", vmin=-.6, vmax=.6, aspect="auto")
for i in range(len(ks)):
    for jx in range(len(aa)): ax.text(jx, i, f"{M[i,jx]:+.2f}", ha="center", va="center", fontsize=11.5, color="white" if abs(M[i,jx]) > .38 else INK, fontweight="bold" if sig[i,jx] else "normal")
ax.set_xticks(range(len(aa)), aa, rotation=32, ha="right", fontsize=11.5); ax.set_yticks(range(len(ks)), [comp[k] for k in ks], fontsize=12); ax.axvline(3.5, color="white", lw=5)
ax.text(1.5, -0.9, "PRESSURE", ha="center", fontsize=12, fontweight="bold", color=IU_RED); ax.text(7, -0.9, "SET MOVEMENT", ha="center", fontsize=12, fontweight="bold", color=INK); ax.set_ylim(len(ks)-0.5, -1.2)
for s in ax.spines.values(): s.set_visible(False)
save(fig, "s_heat.png")

def flipd(d): return dict(r=-d["r"], lo=-d["hi"], hi=-d["lo"], n=d.get("n", 0))
# route: draft and pressure side by side
N3 = json.load(open(ROOT/"docs"/"story_numbers3.json"))["measures"]
fig, axs = plt.subplots(1, 2, figsize=(8.2, 4.8), sharey=True)
labs = [m["label"] for m in N3]
for ax, key, ttl, flip in [(axs[0], "draft", "Drafted earlier", False), (axs[1], "poe", "Less pressure allowed", True)]:
    for i, m in enumerate(N3):
        d = m[key]; yy = len(N3)-1-i
        if d is None: continue
        r, lo, hi = (-d["r"], -d["hi"], -d["lo"]) if flip else (d["r"], d["lo"], d["hi"])
        col = IU_RED if "Wave" in m["label"] else (MUTED if m["group"] in ("Size",) else INK)
        ax.plot([lo, hi], [yy, yy], color=col, lw=3); ax.plot(r, yy, "o", color=col, ms=10, zorder=3)
    ax.axvline(0, color=INK, lw=1.2); ax.set_xlim(-.6, .8); ax.set_title(ttl, loc="left", fontsize=14, fontweight="bold", color=INK); ax.set_xlabel("Correlation", fontsize=12)
axs[0].set_yticks(range(len(N3)), [l.replace("Wave drill push-off", "Push (wave)") for l in labs][::-1], fontsize=12)
save(fig, "s_route.png")
# lead: link by class and view (pressure avoided, positive = better)
N1 = json.load(open(ROOT/"docs"/"story_numbers.json"))
fig, ax = plt.subplots(figsize=(8.2, 4.4))
bc = N1["by_class"]
items = [("All 50 linemen", dict(flipd(N1["pooled"]), n=50), IU_RED), ("Within Combine class", dict(flipd(N1["within_class"]), n=50), IU_RED),
         ("  2023 class", flipd(bc["2023"]), INK), ("  2024 class", flipd(bc["2024"]), INK), ("  2025 class", flipd(bc["2025"]), INK),
         ("Teammates only", flipd(N1["teammates"]), MUTED)]
forest(ax, items, (-0.8, 1.0), "Correlation of Push with pressure avoided"); save(fig, "s_lead.png")
