"""Five full-bleed slide designs (13.33 x 7.5 in). Run: PYTHONPATH=. python docs/story_deck/slides_full.py
Needs staged data (runs outcome_figures.py first for its tables). Writes figures/story/deck/f1..f5.png."""
import runpy
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
ROOT = Path(__file__).resolve().parents[2]
g = runpy.run_path(str(ROOT/"docs/story_deck/outcome_figures.py"))
T, Gd, b, t, a, m, ss, R, cap, hi, lo = (g[k] for k in ["T","Gd","b","t","a","m","ss","R","cap","hi","lo"])
INK, CR, CREAM, MUTE, SLATE, GN, RD = "#0E1825", "#990000", "#EDEBEB", "#A0ABB4", "#75838F", "#056E41", "#DF3603"
OUT = ROOT/"figures/story/deck"; W, H = 13.333, 7.5
plt.rcParams.update({"font.family": "DejaVu Sans"})
def canvas(bg):
    fig = plt.figure(figsize=(W, H), facecolor=bg); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off"); return fig, ax
def inset(fig, box, bg, fg):
    ax = fig.add_axes(box, facecolor=bg)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: ax.spines[s].set_color(fg)
    ax.tick_params(colors=fg, labelsize=10); return ax
def yardlines(ax, color, n=14, alpha=.07):
    for i in range(n):
        x = 0.4 + i*(W-0.8)/(n-1); ax.plot([x, x], [0, H], color=color, lw=1.2, alpha=alpha, zorder=0)
def save(fig, n): fig.savefig(OUT/n, dpi=150, facecolor=fig.get_facecolor()); plt.close(fig)
# ---- 1: burst out of a turn (ink ground, trace across the slide)
fig, ax = canvas(INK); yardlines(ax, CREAM)
ax.text(0.6, 6.75, "BURST OUT OF A TURN", fontsize=15, color=MUTE, fontweight="bold")
ax.text(0.6, 6.05, "Stop in, burst out", fontsize=48, color="white", fontweight="bold", va="center")
ax.text(0.6, 5.35, "The Combine wave drill is a string of turns, like a pass set\nBrake is the stop going in, Push is the burst coming out", fontsize=15, color=CREAM, va="center", linespacing=1.5)
tr = inset(fig, [0.05, 0.10, 0.62, 0.50], INK, MUTE); tr.plot(t[m], a[m], color="#C9D0D6", lw=3.6); tr.axhline(0, color=SLATE, lw=.8)
for k, (_, row) in enumerate(ss.iterrows()):
    tt = row.t_trough; tp = tt+row.t_push; tr.plot(tp, row.push, "o", color="#E03A3A", ms=17, zorder=3)
    past = (t < tt) & (t >= tt-.6); tb = t[past][np.argmin(a[past])]; tr.plot(tb, a[past].min(), "o", color="white", ms=17, zorder=3)
    if k == 0:
        tr.annotate("PUSH", (tp, row.push), xytext=(tp-.1, row.push+1.5), fontsize=17, fontweight="bold", color="#E03A3A", ha="center", arrowprops=dict(arrowstyle="-", color="#E03A3A"))
        tr.annotate("BRAKE", (tb, a[past].min()), xytext=(tb, a[past].min()-1.2), fontsize=17, fontweight="bold", color="white", ha="center", arrowprops=dict(arrowstyle="-", color="white"))
tr.set_ylim(a[m].min()-1.8, a[m].max()+2.2); tr.set_xlabel("seconds into one rep", color=MUTE, fontsize=10); tr.set_ylabel("acceleration, yd/s²", color=MUTE, fontsize=10)
ax.text(8.95, 5.2, f"{R['push_brake_r']:.2f}", fontsize=96, color="#E03A3A", fontweight="bold", va="center")
ax.text(8.95, 4.15, "Push and Brake move together\nacross 99 linemen", fontsize=15, color=CREAM, va="center", linespacing=1.4)
sc = inset(fig, [0.70, 0.12, 0.26, 0.34], INK, MUTE); sc.scatter(b.brake, b.push, s=30, color="#E03A3A", alpha=.75, lw=0); sc.set_xlabel("Brake", color=MUTE, fontsize=10); sc.set_ylabel("Push", color=MUTE, fontsize=10)
ax.text(12.75, 6.8, "NFL Big Data Bowl 2027\nLogan Johnson, IU Indianapolis", fontsize=10, color=SLATE, ha="right", va="center", linespacing=1.5)
save(fig, "f1.png")
# ---- 2: tackles (white ground, two giant numbers left, chart right)
fig, ax = canvas("white")
ax.add_patch(Rectangle((0, 0), 4.6, H, fc=INK, ec="none")); yardlines(ax, "white", 6, .05)
ax.text(0.5, 6.7, "RESULTS // WHERE IT MATTERS", fontsize=13, color=MUTE, fontweight="bold")
ax.text(0.5, 5.35, f"+{R['tackles']['r']:.2f}", fontsize=72, color="white", fontweight="bold", va="center"); ax.text(0.5, 4.5, "tackles", fontsize=24, color="#E03A3A", fontweight="bold")
ax.text(0.5, 3.15, f"+{R['guards']['r']:.2f}", fontsize=54, color=MUTE, fontweight="bold", va="center"); ax.text(0.5, 2.4, "guards", fontsize=18, color=MUTE)
ax.text(0.5, 1.3, "Push against pressure allowed\nover expected, by position", fontsize=12, color=CREAM, va="center", linespacing=1.4)
ax.text(5.1, 6.85, "Quick feet pay off at tackle", fontsize=34, color=INK, fontweight="bold", va="center")
ax.text(5.1, 6.3, "Edge rushers get space on a tackle, where scouts have always wanted quickness", fontsize=13, color=SLATE, va="center")
cx = inset(fig, [0.43, 0.12, 0.54, 0.62], "white", SLATE)
cx.scatter(Gd.push, Gd.pts, s=60, color="#CFCFCF", lw=0); cx.scatter(T.push, T.pts, s=120, color=CR, lw=0, zorder=3)
c1 = np.polyfit(T.push, T.pts, 1); xs = np.linspace(T.push.min(), T.push.max(), 20); cx.plot(xs, np.polyval(c1, xs), color=CR, lw=2.5)
cx.axhline(0, color="#DDDDDD", lw=1); cx.axvline(0, color="#DDDDDD", lw=1)
for nm, dx, dy in [("Ozzy Trapilo", -.9, .25), ("Joe Alt", .1, .25), ("Anthony Belton", .1, -.45), ("J.C. Latham", .15, .2)]:
    r = T[T.display_name == nm].iloc[0]; cx.text(r.push+dx, r.pts+dy, nm, fontsize=10.5, color=INK)
cx.text(2.6, -2.9, "tackles", color=CR, fontsize=12, fontweight="bold"); cx.text(1.3, -1.95, "guards", color="#9A9A9A", fontsize=12, fontweight="bold")
cx.set_xlabel("Push, quicker to the right", fontsize=11, color=SLATE); cx.set_ylabel("pressure vs expected, points\n(above 0: fewer pressures)", fontsize=11, color=SLATE)
save(fig, "f2.png")
# ---- 3: size and speed vs Push (cream ground, bars with direct labels)
fig, ax = canvas(CREAM)
ax.text(0.7, 6.65, "WHY IT MATTERS", fontsize=13, color=SLATE, fontweight="bold")
ax.text(0.7, 5.85, "Size and speed say nothing about pressure", fontsize=36, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.15, "Push does", fontsize=36, color=CR, fontweight="bold", va="center")
bx = inset(fig, [0.19, 0.12, 0.40, 0.44], CREAM, SLATE); bx.spines["left"].set_visible(False)
N3 = g["N3"]; ms = {x["label"]: x["poe"]["r"] for x in N3["measures"]}
items = [("Draft slot", cap, INK), ("Weight", ms["Weight"], SLATE), ("40-yard speed", ms["40-yard peak speed"], SLATE), ("Mirror drill", ms["Mirror drill push-off"], SLATE), ("Wave drill Push", ms["Wave drill push-off"], CR)]
ys = np.arange(5)[::-1]
for y, (lab, r, col) in zip(ys, items):
    bx.barh(y, r, color=col, height=.6); bx.text(max(r, 0)+.012, y, f"{r:+.2f}", va="center", ha="left", fontsize=17, fontweight="bold", color=col)
bx.set_yticks(ys); bx.set_yticklabels([i[0] for i in items], fontsize=15, color=INK); bx.tick_params(axis="y", length=0); bx.set_xlim(-.2, .5); bx.set_ylim(-.5, 4.5)
bx.set_xlabel("correlation with allowing less pressure than expected", fontsize=11, color=SLATE)
ax.add_patch(FancyBboxPatch((8.55, 0.8), 4.1, 3.9, boxstyle="round,pad=0,rounding_size=0.1", fc=INK, ec="none"))
ax.text(8.85, 3.95, "+0.53", fontsize=64, color="white", fontweight="bold", va="center"); ax.text(8.85, 3.0, "Push after removing draft slot,\namong tackles", fontsize=13, color=CREAM, va="center", linespacing=1.4)
ax.text(8.85, 1.95, "Push and draft pick barely overlap\n(-0.27), so Push sees what the\ndraft order misses", fontsize=13, color=MUTE, va="center", linespacing=1.4)
save(fig, "f3.png")
# ---- 4: flags (white ground, play-diagram style chart)
fig, ax = canvas("white")
ax.text(0.6, 6.95, "WHAT IT FINDS", fontsize=13, color=SLATE, fontweight="bold")
ax.text(0.6, 6.4, "Quick Push, late pick", fontsize=36, color=INK, fontweight="bold", va="center"); ax.text(0.6, 5.7, "Slow Push, top pick", fontsize=36, color=CR, fontweight="bold", va="center")
fx = inset(fig, [0.05, 0.10, 0.66, 0.54], "white", SLATE)
fx.add_patch(Rectangle((40, .5), 215, 3.5, fc="#E8F2EC", ec="none", zorder=0)); fx.add_patch(Rectangle((0, -4.2), 12, 4.2, fc="#FBEAE6", ec="none", zorder=0))
scn = fx.scatter(T.draft_overall_pick, T.push, s=np.clip(T.snaps/5, 50, 330), c=T.pts, cmap="RdYlGn", vmin=-3, vmax=3, edgecolor=INK, lw=.8, zorder=3)
fx.axhline(0, color="#CCCCCC", lw=1)
lab = {"Ozzy Trapilo": (72, 3.45, "Trapilo, pick 56\n2.6 points better than expected"), "Jalen Travis": (140, 1.7, "Travis, pick 127\n1.5 points worse"),
       "J.C. Latham": (82, -3.75, "Latham, pick 7\n2.2 points worse"), "Paris Johnson": (82, -2.9, "P. Johnson, pick 6\n0.3 points worse"), "Armand Membou": (82, -2.05, "Membou, pick 7\n1.0 points better")}
for nm, (tx, ty, txt) in lab.items():
    r = T[T.display_name == nm].iloc[0]; fx.annotate(txt, (r.draft_overall_pick, r.push), xytext=(tx, ty), textcoords="data", fontsize=11, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=SLATE, lw=.9))
fx.text(237, 3.75, "quick, drafted later", ha="right", va="top", fontsize=12, color=GN, fontweight="bold"); fx.text(2, -4.05, "drafted high, slow", fontsize=12, color=RD, fontweight="bold", va="bottom")
fx.set_xlim(0, 240); fx.set_ylim(-4.2, 4.0); fx.set_xlabel("draft pick, later to the right", fontsize=11, color=SLATE); fx.set_ylabel("Push, quicker up", fontsize=11, color=SLATE)
ax.add_patch(Rectangle((9.7, 0), 3.633, H, fc=INK, ec="none"))
ax.text(10.0, 6.35, f"{round(hi.pts.mean(),1)-round(lo.pts.mean(),1):+.1f}", fontsize=80, color="white", fontweight="bold", va="center"); ax.text(10.0, 5.3, "points of pressure\nbetter than expected", fontsize=15, color=CREAM, va="center", linespacing=1.4)
ax.text(10.0, 4.0, "first-round tackles,\nquicker half of Push\nversus slower half", fontsize=13, color=MUTE, va="center", linespacing=1.5)
ax.text(10.0, 2.1, "Trapilo, Latham and Johnson\nfit the drill\nTravis and Membou do not", fontsize=13, color=CREAM, va="center", linespacing=1.5)
save(fig, "f4.png")
# ---- 5: close (crimson ground)
fig, ax = canvas(CR); yardlines(ax, "white", 14, .08)
ax.text(0.8, 6.55, "WHAT A TEAM DOES WITH IT", fontsize=14, color="#FFD6DB", fontweight="bold")
ax.text(0.8, 5.5, "Watch the film on quick tackles", fontsize=46, color="white", fontweight="bold", va="center")
steps = [("1", "Pull the film", "tackles with a quick Push\nand a late pick"), ("2", "Ask the same", "of first-round tackles\nwith a slow Push"), ("3", "Score 2026", "the next Combine class,\nrecord the coach's point cue")]
for i, (n, h, d) in enumerate(steps):
    x = 0.8 + i*4.0; ax.text(x, 3.45, n, fontsize=70, color="#FFD6DB", fontweight="bold", va="center", alpha=.9)
    ax.text(x+0.95, 3.7, h, fontsize=22, color="white", fontweight="bold", va="center"); ax.text(x+0.95, 3.05, d, fontsize=13, color="#FFD6DB", va="top", linespacing=1.4)
ax.add_patch(Rectangle((0.8, 1.75), 11.7, 0.03, fc="white", ec="none", alpha=.5))
ax.text(0.8, 1.2, "23 tackles, 50 linemen, 2023 to 2025 Combine classes", fontsize=12, color="#FFD6DB"); ax.text(12.5, 1.2, "Logan Johnson, IU Indianapolis", fontsize=12, color="white", ha="right")
save(fig, "f5.png"); print("ok")
