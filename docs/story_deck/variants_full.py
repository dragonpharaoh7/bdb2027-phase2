"""Same message, three designs per beat. A = slides_full.py (f1..f5); B and C drawn here. Run: PYTHONPATH=. python docs/story_deck/variants_full.py -> figures/story/deck/v{beat}{A,B,C}.png"""
import runpy, os
NOTAG = os.environ.get("NOTAG") == "1"
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
ROOT = Path(__file__).resolve().parents[2]
g2 = runpy.run_path(str(ROOT/"docs/story_deck/slides_full.py")); g = g2["g"]; sf = g["sf"]
T, Gd, b, R, N3, hi, lo = (g[k] for k in ["T","Gd","b","R","N3","hi","lo"]); cap = g["cap"]
t, a, m, ss = (g2[k] for k in ["t","a","m","ss"])
INK, CR, CREAM, MUTE, SLATE, GN, RD, LR = "#0E1825", "#990000", "#EDEBEB", "#A0ABB4", "#75838F", "#056E41", "#DF3603", "#E03A3A"
OUT = ROOT/"figures/story/deck"; W, H = 13.333, 7.5; plt.rcParams.update({"font.family": "DejaVu Sans"})
def canvas(bg, tag):
    fig = plt.figure(figsize=(W,H), facecolor=bg); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis("off")
    if not NOTAG: ax.text(W-0.3, H-0.25, f"OPTION {tag}", fontsize=10, fontweight="bold", color=MUTE if bg in (INK, CR) else SLATE, ha="right", va="top")
    return fig, ax
def inset(fig, box, bg, fg):
    ax = fig.add_axes(box, facecolor=bg)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    for s in ["left","bottom"]: ax.spines[s].set_color(fg)
    ax.tick_params(colors=fg, labelsize=10); return ax
def save(fig, n): fig.savefig(OUT/f"v{n}.png", dpi=150, facecolor=fig.get_facecolor()); plt.close(fig)
def asA(n, src):
    im = plt.imread(OUT/src); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off")
    if not NOTAG: ax.text(im.shape[1]-40, 35, f"OPTION {n}", fontsize=10, fontweight="bold", color=SLATE, ha="right", va="top")
    save(fig, n)
for k, f in zip("12345", ["f1","f2","f3","f4","f5"]): asA(k+"A", f+".png")
def trace(ax, fg, push_c, brake_c, line_c, fs=15):
    ax.plot(t[m], a[m], color=line_c, lw=3.6); ax.axhline(0, color=SLATE, lw=.8)
    for k, (_, row) in enumerate(ss.iterrows()):
        tt = row.t_trough; tp = tt+row.t_push; ax.plot(tp, row.push, "o", color=push_c, ms=17, zorder=3)
        past = (t < tt) & (t >= tt-.6); tb = t[past][np.argmin(a[past])]; ax.plot(tb, a[past].min(), "o", color=brake_c, ms=17, zorder=3)
        if k == 0:
            ax.annotate("PUSH", (tp, row.push), xytext=(tp-.1, row.push+1.5), fontsize=fs+2, fontweight="bold", color=push_c, ha="center", arrowprops=dict(arrowstyle="-", color=push_c))
            ax.annotate("BRAKE", (tb, a[past].min()), xytext=(tb, a[past].min()-1.2), fontsize=fs+2, fontweight="bold", color=brake_c, ha="center", arrowprops=dict(arrowstyle="-", color=brake_c))
    ax.set_ylim(a[m].min()-1.8, a[m].max()+2.2); ax.set_xlabel("seconds into one rep", color=fg, fontsize=10); ax.set_ylabel("acceleration, yd/s²", color=fg, fontsize=10)
SUB1 = "The Combine wave drill is a string of turns, like a pass set\nBrake is the stop going in, Push is the burst coming out"
# ---------- BEAT 1
fig, ax = canvas(CREAM, "1B"); ax.text(0.7, 6.8, "METHODS // THE MEASURE", fontsize=13, color=SLATE, fontweight="bold")
ax.add_patch(Rectangle((0,0), 4.3, H, fc=CR, ec="none")); ax.text(0.5, 5.4, f"{R['push_brake_r']:.2f}", fontsize=84, color="white", fontweight="bold", va="center"); ax.text(0.5, 4.2, "Push and Brake move\ntogether across\n99 linemen", fontsize=15, color="#FFD6DB", va="center", linespacing=1.4)
sc = inset(fig, [0.04, 0.10, 0.22, 0.30], CR, "#FFD6DB"); sc.scatter(b.brake, b.push, s=22, color="white", alpha=.8, lw=0); sc.set_xlabel("Brake", color="#FFD6DB", fontsize=9); sc.set_ylabel("Push", color="#FFD6DB", fontsize=9)
ax.text(4.9, 6.75, "Stop in, burst out", fontsize=44, color=INK, fontweight="bold", va="center"); ax.text(4.9, 5.95, SUB1, fontsize=14, color=SLATE, va="center", linespacing=1.5)
tr = inset(fig, [0.38, 0.10, 0.58, 0.50], CREAM, SLATE); trace(tr, SLATE, CR, INK, "#9AA3AB"); save(fig, "1B")
fig, ax = canvas(INK, "1C"); ax.text(0.7, 6.8, "BURST OUT OF A TURN", fontsize=13, color=MUTE, fontweight="bold")
tr = inset(fig, [0.05, 0.12, 0.90, 0.55], INK, MUTE); trace(tr, MUTE, LR, "white", "#C9D0D6", fs=18)
ax.text(0.7, 6.15, "Stop in, burst out", fontsize=46, color="white", fontweight="bold", va="center")
ax.text(7.4, 6.45, f"{R['push_brake_r']:.2f}", fontsize=62, color=LR, fontweight="bold", va="center"); ax.text(10.0, 6.5, "Push and Brake\nmove together\nacross 99 linemen", fontsize=12, color=CREAM, va="center", linespacing=1.4)
ax.text(0.7, 5.5, SUB1.replace("\n", "  |  "), fontsize=13, color=CREAM, va="center"); save(fig, "1C")
# ---------- BEAT 2
def tackle_scatter(ax, fg, ptc, gc, lab=True, fs=10.5):
    ax.scatter(Gd.push, Gd.pts, s=60, color=gc, lw=0); ax.scatter(T.push, T.pts, s=120, color=ptc, lw=0, zorder=3)
    c1 = np.polyfit(T.push, T.pts, 1); xs = np.linspace(T.push.min(), T.push.max(), 20); ax.plot(xs, np.polyval(c1, xs), color=ptc, lw=2.5); ax.axhline(0, color="#DDDDDD", lw=1); ax.axvline(0, color="#DDDDDD", lw=1)
    if lab:
        for nm, dx, dy in [("Ozzy Trapilo", -.9, .25), ("Joe Alt", .1, .25), ("Anthony Belton", .1, -.45), ("J.C. Latham", .15, .2)]:
            r = T[T.display_name == nm].iloc[0]; ax.text(r.push+dx, r.pts+dy, nm, fontsize=fs, color=fg)
    ax.set_xlabel("Push, quicker to the right", fontsize=11, color=fg); ax.set_ylabel("pressure vs expected, points\n(above 0: fewer pressures)", fontsize=11, color=fg)
rt, rg = R["tackles"]["r"], R["guards"]["r"]
fig, ax = canvas("white", "2B"); ax.text(0.7, 6.95, "WHERE IT MATTERS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.3, "Quick feet pay off at tackle", fontsize=40, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.65, "Edge rushers get space on a tackle, where scouts have always wanted quickness", fontsize=14, color=SLATE, va="center")
cx = inset(fig, [0.07, 0.10, 0.90, 0.45], "white", SLATE); tackle_scatter(cx, SLATE, CR, "#CFCFCF")
ax.text(9.2, 6.35, f"+{rt:.2f}", fontsize=44, color=CR, fontweight="bold", va="center"); ax.text(9.25, 5.8, "tackles", fontsize=16, color=CR, fontweight="bold")
ax.text(11.5, 6.3, f"+{rg:.2f}", fontsize=30, color="#9A9A9A", fontweight="bold", va="center"); ax.text(11.55, 5.8, "guards", fontsize=14, color="#9A9A9A"); save(fig, "2B")
fig, ax = canvas(CREAM, "2C"); ax.text(0.7, 6.95, "WHERE IT MATTERS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.3, "Quick feet pay off at tackle", fontsize=40, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.65, "Edge rushers get space on a tackle, where scouts have always wanted quickness", fontsize=14, color=SLATE, va="center")
for j, (lab, d, col, r) in enumerate([("TACKLES", T, CR, rt), ("GUARDS", Gd, "#8A8A8A", rg)]):
    x0 = 0.06+j*0.48; axx = inset(fig, [x0, 0.10, 0.40, 0.38], CREAM, SLATE); axx.scatter(d.push, d.pts, s=100, color=col, lw=0)
    c1 = np.polyfit(d.push, d.pts, 1); xs = np.linspace(d.push.min(), d.push.max(), 10); axx.plot(xs, np.polyval(c1, xs), color=col, lw=2.5); axx.axhline(0, color="#CCCCCC", lw=1); axx.set_ylim(-4, 4); axx.set_xlim(-4, 3.2)
    axx.set_xlabel("Push, quicker to the right", fontsize=10, color=SLATE)
    ax.text(0.7+j*6.4, 4.95, f"+{r:.2f}", fontsize=64, color=col, fontweight="bold", va="center"); ax.text(3.7+j*6.4, 4.95, lab, fontsize=20, color=col, fontweight="bold", va="center")
save(fig, "2C")
# ---------- BEAT 3
ms = {x["label"]: x["poe"]["r"] for x in N3["measures"]}
items = [("Draft slot", cap, INK), ("Weight", ms["Weight"], SLATE), ("40-yard speed", ms["40-yard peak speed"], SLATE), ("Mirror drill", ms["Mirror drill push-off"], SLATE), ("Wave drill Push", ms["Wave drill push-off"], CR)]
def title3(ax, fg, hl, y=5.85):
    ax.text(0.7, 6.65, "RESULTS // WHY IT MATTERS", fontsize=13, color=SLATE if fg == INK else MUTE, fontweight="bold"); ax.text(0.7, y, "Size and speed say nothing about pressure", fontsize=36, color=fg, fontweight="bold", va="center"); ax.text(0.7, y-0.7, "Push does", fontsize=36, color=hl, fontweight="bold", va="center")
fig, ax = canvas(INK, "3B"); title3(ax, "white", LR)
bx = inset(fig, [0.17, 0.10, 0.50, 0.46], INK, MUTE); ys = np.arange(5)[::-1]
for y, (lab, r, col) in zip(ys, items):
    c = LR if col == CR else (CREAM if col == INK else SLATE); bx.hlines(y, 0, r, color=c, lw=5); bx.plot(r, y, "o", color=c, ms=20); bx.text(r+(.03 if r >= 0 else -.03), y, f"{r:+.2f}", va="center", ha="left" if r >= 0 else "right", fontsize=15, fontweight="bold", color=c)
bx.set_yticks(ys); bx.set_yticklabels([i[0] for i in items], fontsize=14, color="white"); bx.axvline(0, color=SLATE, lw=1); bx.set_xlim(-.25, .55); bx.tick_params(axis="y", length=0); bx.set_xlabel("correlation with allowing less pressure than expected", fontsize=10, color=MUTE)
ax.text(9.2, 3.9, "+0.53", fontsize=76, color=LR, fontweight="bold", va="center"); ax.text(9.2, 2.85, "Push after removing draft slot,\namong tackles", fontsize=14, color="white", va="center", linespacing=1.4)
ax.text(9.2, 1.7, "Push and draft pick barely overlap\n(-0.27), so Push sees what the\ndraft order misses", fontsize=13, color=MUTE, va="center", linespacing=1.4); save(fig, "3B")
fig, ax = canvas("white", "3C"); title3(ax, INK, CR)
ax.add_patch(Rectangle((0, 0), 4.2, 3.9, fc=CR, ec="none")); ax.text(0.45, 2.75, "+0.53", fontsize=68, color="white", fontweight="bold", va="center"); ax.text(0.45, 1.65, "Push after removing draft slot,\namong tackles", fontsize=13, color="#FFD6DB", va="center", linespacing=1.4)
ax.text(0.45, 0.6, "Push and draft pick barely overlap (-0.27),\nso Push sees what the draft order misses", fontsize=10.5, color="white", va="center", linespacing=1.4)
bx = inset(fig, [0.40, 0.10, 0.56, 0.46], "white", SLATE); xs_ = np.arange(5)
for x, (lab, r, col) in zip(xs_, items):
    bx.bar(x, r, color=col, width=.62); bx.text(x, r+(.015 if r >= 0 else -.015), f"{r:+.2f}", ha="center", va="bottom" if r >= 0 else "top", fontsize=17, fontweight="bold", color=col)
bx.set_xticks(xs_); bx.set_xticklabels([i[0].replace(" ", "\n", 1) for i in items], fontsize=12, color=INK); bx.axhline(0, color=INK, lw=1); bx.tick_params(axis="x", length=0); bx.set_ylim(-.2, .5); bx.set_ylabel("correlation with less pressure\nthan expected", fontsize=10, color=SLATE); save(fig, "3C")
# ---------- BEAT 4
def flag_scatter(ax, fg, bgc, shade_g, shade_r, lab_fs=11):
    ax.add_patch(Rectangle((40, .5), 215, 3.5, fc=shade_g, ec="none", zorder=0)); ax.add_patch(Rectangle((0, -4.2), 12, 4.2, fc=shade_r, ec="none", zorder=0))
    sc = ax.scatter(T.draft_overall_pick, T.push, s=np.clip(T.snaps/5, 50, 330), c=T.pts, cmap="RdYlGn", vmin=-3, vmax=3, edgecolor=fg, lw=.8, zorder=3); ax.axhline(0, color=SLATE, lw=.8, alpha=.5)
    lab = {"Ozzy Trapilo": (72, 3.45, "Trapilo, pick 56\n2.6 points better than expected"), "Jalen Travis": (140, 1.7, "Travis, pick 127\n1.5 points worse"), "J.C. Latham": (82, -3.75, "Latham, pick 7\n2.2 points worse"), "Paris Johnson": (82, -2.8, "P. Johnson, pick 6\n0.3 points worse"), "Armand Membou": (82, -1.9, "Membou, pick 7\n1.0 points better")}
    for nm, (tx, ty, txt) in lab.items():
        r = T[T.display_name == nm].iloc[0]; ax.annotate(txt, (r.draft_overall_pick, r.push), xytext=(tx, ty), fontsize=lab_fs, color=fg, va="center", arrowprops=dict(arrowstyle="-", color=SLATE, lw=.9))
    ax.set_xlim(0, 240); ax.set_ylim(-4.2, 4.0); ax.set_xlabel("draft pick, later to the right", fontsize=11, color=fg); ax.set_ylabel("Push, quicker up", fontsize=11, color=fg)
hp = round(hi.pts.mean(), 1)-round(lo.pts.mean(), 1)
fig, ax = canvas(INK, "4B"); ax.text(0.7, 6.95, "RESULTS // WHAT IT FINDS", fontsize=13, color=MUTE, fontweight="bold"); ax.text(0.7, 6.4, "Quick Push, late pick", fontsize=36, color="white", fontweight="bold", va="center"); ax.text(7.4, 6.4, "Slow Push, top pick", fontsize=36, color=LR, fontweight="bold", va="center")
fx = inset(fig, [0.06, 0.10, 0.70, 0.64], "#16212F", MUTE); flag_scatter(fx, "white", INK, "#173a2c", "#3a1a1a", 10.5)
ax.text(10.3, 4.6, f"{hp:+.1f}", fontsize=58, color="white", fontweight="bold", va="center"); ax.text(10.3, 3.6, "points of pressure\nbetter than expected", fontsize=13, color=CREAM, va="center", linespacing=1.4)
ax.text(10.3, 2.6, "first-round tackles,\nquicker half of Push\nversus slower half", fontsize=11.5, color=MUTE, va="center", linespacing=1.5); ax.text(10.3, 1.2, "Trapilo, Latham and\nJohnson fit the drill\nTravis and Membou do not", fontsize=11, color=CREAM, va="center", linespacing=1.5); save(fig, "4B")
fig, ax = canvas(CREAM, "4C"); ax.text(6.67, 7.0, "WHAT IT FINDS", fontsize=13, color=SLATE, fontweight="bold", ha="center"); ax.text(6.67, 6.35, "Quick Push, late pick", fontsize=40, color=INK, fontweight="bold", va="center", ha="center"); ax.text(6.67, 5.65, "Slow Push, top pick", fontsize=40, color=CR, fontweight="bold", va="center", ha="center")
fx = inset(fig, [0.30, 0.08, 0.66, 0.50], CREAM, SLATE); flag_scatter(fx, INK, CREAM, "#DCEBE2", "#F3DDD8", 10.5)
ax.text(0.6, 3.9, f"{hp:+.1f}", fontsize=64, color=CR, fontweight="bold", va="center"); ax.text(0.6, 2.75, "points of pressure\nbetter than expected", fontsize=14, color=INK, va="center", linespacing=1.4)
ax.text(0.6, 1.6, "first-round tackles, quicker half\nof Push versus slower half", fontsize=11.5, color=SLATE, va="center", linespacing=1.5)
ax.text(0.6, 0.65, "Trapilo, Latham and Johnson fit the drill\nTravis and Membou do not", fontsize=11, color=INK, va="center", linespacing=1.5); save(fig, "4C")
# ---------- BEAT 5
steps = [("1", "Pull the film", "tackles with a quick Push\nand a late pick"), ("2", "Ask the same", "of first-round tackles\nwith a slow Push"), ("3", "Score 2026", "the next Combine class,\nrecord the coach's point cue")]
foot = "50 linemen scored, correlation only, rusher faced not tracked"
fig, ax = canvas(INK, "5B"); ax.text(0.8, 6.55, "DISCUSSION // WHAT A TEAM DOES WITH IT", fontsize=13, color=MUTE, fontweight="bold"); ax.text(0.8, 5.7, "Watch the film on quick tackles", fontsize=46, color="white", fontweight="bold", va="center")
for i, (n, h, d) in enumerate(steps):
    x = 0.8+i*4.1; ax.add_patch(FancyBboxPatch((x, 1.6), 3.8, 2.9, boxstyle="round,pad=0,rounding_size=0.1", fc="#16212F", ec=LR if i == 0 else SLATE, lw=2 if i == 0 else 1))
    ax.text(x+0.3, 3.85, n, fontsize=54, color=LR, fontweight="bold", va="center"); ax.text(x+0.3, 2.85, h, fontsize=22, color="white", fontweight="bold", va="center"); ax.text(x+0.3, 2.2, d, fontsize=13, color=MUTE, va="center", linespacing=1.4)
ax.text(0.8, 0.7, foot, fontsize=11, color=SLATE); ax.text(12.5, 0.7, "Logan Johnson, IU Indianapolis", fontsize=11, color=MUTE, ha="right"); save(fig, "5B")
fig, ax = canvas("white", "5C"); ax.add_patch(Rectangle((0, 0), 5.3, H, fc=CR, ec="none")); ax.text(0.6, 6.5, "WHAT A TEAM\nDOES WITH IT", fontsize=13, color="#FFD6DB", fontweight="bold", va="center", linespacing=1.4)
ax.text(0.6, 4.2, "Watch the\nfilm on\nquick\ntackles", fontsize=40, color="white", fontweight="bold", va="center", linespacing=1.1); ax.text(0.6, 0.7, foot, fontsize=10, color="#FFD6DB"); ax.text(12.7, 0.5, "Logan Johnson, IU Indianapolis", fontsize=10, color=SLATE, ha="right")
for i, (n, h, d) in enumerate(steps):
    y = 5.6-i*2.0; ax.text(6.0, y, n, fontsize=66, color=CR, fontweight="bold", va="center"); ax.text(7.3, y+0.35, h, fontsize=28, color=INK, fontweight="bold", va="center"); ax.text(7.3, y-0.35, d.replace("\n", " "), fontsize=14, color=SLATE, va="center")
    if i < 2: ax.plot([6.0, 12.7], [y-1.0, y-1.0], color="#E3E3E3", lw=1)
save(fig, "5C"); print("variants ok")
