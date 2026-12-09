"""POE slide: how pressure is scored against the situation. Run: PYTHONPATH=. python docs/story_deck/poe_slide.py -> figures/story/deck/poe.png"""
import sys; from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"idea2/phase3")); import common as c
INK, CR, CREAM, MUTE, SLATE, LR, GN = "#0E1825", "#990000", "#EDEBEB", "#A0ABB4", "#75838F", "#E03A3A", "#4FBF8B"
W, H = 13.333, 7.5
snaps = c.load_snaps(); mod = c.fit_expected(snaps); POS = "T" if "T" in set(snaps.nfl_position) else snaps.nfl_position.mode()[0]
tab = c.names() if False else None
dbc = np.linspace(1.5, 5.5, 41); mw = snaps.combine_weight.mean()
def curve(r): return mod.predict(pd.DataFrame(dict(dbc=dbc, rush=str(r), nfl_position=POS, combine_weight=mw))).values
c1, c2 = curve(1), curve(2)
lt = pd.read_parquet(ROOT/"data/processed/phase3/link_table.parquet").set_index("display_name")
ex = []
for nm in ["Ozzy Trapilo", "J.C. Latham"]:
    r = lt.loc[nm]; ex.append((nm.split()[-1], r.pressure_rate*100, (r.pressure_rate-r.poe)*100, int(r.snaps)))
fig = plt.figure(figsize=(W, H), facecolor=INK); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis("off")
ax.text(0.7, 6.9, "METHODS // HOW PRESSURE IS SCORED", fontsize=13, color=MUTE, fontweight="bold")
ax.text(0.7, 6.25, "Pressure is scored against the situation", fontsize=40, color="white", fontweight="bold", va="center")
ax.text(0.7, 5.55, "A long drop against two rushers breaks down more often than a quick one against a single rusher\nExpected pressure comes from drop time, rushers faced, position and weight", fontsize=14, color=MUTE, va="center", linespacing=1.5)
cx = fig.add_axes([0.07, 0.17, 0.40, 0.31], facecolor=INK)
for s in ["top","right"]: cx.spines[s].set_visible(False)
for s in ["left","bottom"]: cx.spines[s].set_color(MUTE)
cx.tick_params(colors=MUTE, labelsize=10)
cx.plot(dbc, c2*100, color=LR, lw=4); cx.plot(dbc, c1*100, color="white", lw=4)
cx.text(5.45, c2[-1]*100, "2+ rushers", color=LR, fontsize=13, fontweight="bold", ha="right", va="bottom"); cx.text(5.45, c1[-1]*100-5, "1 rusher", color="white", fontsize=13, fontweight="bold", ha="right", va="top")
cx.set_xlabel("seconds of dropback", color=MUTE, fontsize=11); cx.set_ylabel("expected pressure, %", color=MUTE, fontsize=11)
ax.text(7.35, 4.55, "Expected versus actual", fontsize=15, color=MUTE, fontweight="bold")
for i, (nm, act, exp, n) in enumerate(ex):
    y = 3.55 - i*1.35; good = act < exp; col = GN if good else LR
    x0, sc = 7.55, 0.3  # inches per point
    ax.plot([x0, x0+16*sc*0.9], [y, y], color="#26364B", lw=1)
    xe, xa = x0+exp*sc*0.9, x0+act*sc*0.9
    ax.plot([xe, xa], [y, y], color=col, lw=5, solid_capstyle="round"); ax.plot(xe, y, "o", color=MUTE, ms=14); ax.plot(xa, y, "o", color=col, ms=14)
    ax.text(7.35, y+0.5, nm, fontsize=18, color="white", fontweight="bold"); ax.text(12.6, y+0.5, f"{n} snaps", fontsize=11, color=MUTE, ha="right")
    ax.text(xe, y-0.4, f"expected {exp:.1f}%", fontsize=11, color=MUTE, ha="center"); ax.text(xa, y+0.28, f"actual {act:.1f}%", fontsize=11, color=col, ha="center", fontweight="bold")
ax.text(7.35, 0.95, "A lineman is judged on the gap, not on the raw pressure rate", fontsize=13, color=CREAM)
ax.text(0.7, 0.2, "Logistic model on 46,364 pass-block snaps, 2023 to 2025. Pressure over expected, in points per 100 snaps", fontsize=10.5, color=SLATE)
fig.savefig(ROOT/"figures/story/deck/poe.png", dpi=150, facecolor=INK); print(ex, c1[[0,20,-1]], c2[[0,20,-1]])
