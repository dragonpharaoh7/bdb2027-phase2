"""Options deck: 15 full-bleed designs (3 per beat). Run: PYTHONPATH=. python docs/story_deck/options_full.py  -> figures/story/deck/opt_{beat}{letter}.png"""
import runpy
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
ROOT = Path(__file__).resolve().parents[2]
g2 = runpy.run_path(str(ROOT/"docs/story_deck/slides_full.py")); g = g2["g"]; sf = g["sf"]
T, Gd, b, R, D, pl, N3, hi, lo = (g[k] for k in ["T","Gd","b","R","D","pl","N3","hi","lo"])
INK, CR, CREAM, MUTE, SLATE, GN, RD, LR = "#0E1825", "#990000", "#EDEBEB", "#A0ABB4", "#75838F", "#056E41", "#DF3603", "#E03A3A"
OUT = ROOT/"figures/story/deck"; W, H = 13.333, 7.5
plt.rcParams.update({"font.family": "DejaVu Sans"})
def canvas(bg, tag):
    fig = plt.figure(figsize=(W, H), facecolor=bg); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis("off")
    ax.text(W-0.3, H-0.3, f"OPTION {tag}", fontsize=10, fontweight="bold", color=MUTE if bg in (INK, CR) else SLATE, ha="right", va="top"); return fig, ax
def inset(fig, box, bg, fg):
    ax = fig.add_axes(box, facecolor=bg)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    for s in ["left","bottom"]: ax.spines[s].set_color(fg)
    ax.tick_params(colors=fg, labelsize=10); return ax
def yl(ax, color, n=14, alpha=.07):
    for i in range(n): x = 0.4+i*(W-0.8)/(n-1); ax.plot([x,x],[0,H], color=color, lw=1.2, alpha=alpha, zorder=0)
def save(fig, n): fig.savefig(OUT/f"opt_{n}.png", dpi=150, facecolor=fig.get_facecolor()); plt.close(fig)
Tn = T.set_index("display_name")
# ============ BEAT 1: what we measured
# 1A: reuse the current slide
import shutil; fig, ax = canvas(INK, "1A"); plt.close(fig)
im = plt.imread(OUT/"f1.png"); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off"); ax.text(im.shape[1]-40, 40, "OPTION 1A", fontsize=10, fontweight="bold", color=SLATE, ha="right", va="top"); save(fig, "1A")
# 1B: drill schematic
fig, ax = canvas(CREAM, "1B"); ax.text(0.7, 6.7, "THE DRILL", fontsize=13, color=SLATE, fontweight="bold")
ax.text(0.7, 5.95, "Slide, plant, push back", fontsize=40, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.5, "The five-yard wave drill, from above", fontsize=15, color=SLATE, va="center")
for x in [2.2, 8.2]: ax.add_patch(Circle((x, 4.9), 0.14, fc=RD, ec="none"))
ax.plot([2.2, 8.2], [1.45, 1.45], color=SLATE, lw=1.5); ax.text(5.2, 1.15, "5 yards", ha="center", fontsize=13, color=SLATE)
for x in [2.2, 8.2]: ax.plot([x, x], [1.7, 4.7], color="#CFCFCF", lw=1.5, ls=":")
px = [2.4, 8.0, 2.6, 7.8, 2.8, 7.6]; py = [4.6, 4.05, 3.5, 2.95, 2.4, 1.85]
ax.plot(px, py, color=INK, lw=3.2, alpha=.9)
for x, y in zip(px[1:-1], py[1:-1]): ax.plot(x, y, "o", color=CR, ms=14, zorder=3)
ax.text(5.2, 5.0, "side to side, time runs down the slide: each turn is a stop (Brake) then a burst (Push)", fontsize=13, color=INK, ha="center")
ax.add_patch(FancyBboxPatch((9.3, 1.9), 3.3, 3.4, boxstyle="round,pad=0,rounding_size=0.1", fc=INK, ec="none"))
ax.text(9.6, 4.7, "BRAKE", fontsize=20, color="white", fontweight="bold"); ax.text(9.6, 4.25, "hardest stop going in", fontsize=12, color=MUTE)
ax.text(9.6, 3.55, "PUSH", fontsize=20, color=LR, fontweight="bold"); ax.text(9.6, 3.1, "peak acceleration coming out", fontsize=12, color=MUTE)
ax.text(9.6, 2.35, f"{R['push_brake_r']:.2f}  together", fontsize=16, color="white", fontweight="bold")
ax.text(0.7, 0.5, "Schematic, not to scale. Sensor tracking at 10 samples a second.", fontsize=10, color=SLATE)
save(fig, "1B")
# 1C: quickest vs slowest tackle, same drill
Sb, w = sf["Sb"], sf["w"]; fig, ax = canvas(INK, "1C"); yl(ax, CREAM)
ax.text(0.7, 6.75, "SAME DRILL, TWO TACKLES", fontsize=13, color=MUTE, fontweight="bold"); ax.text(0.7, 6.05, "A quick Push and a slow Push", fontsize=38, color="white", fontweight="bold", va="center")
for j, (nm, col) in enumerate([("Ozzy Trapilo", LR), ("J.C. Latham", MUTE)]):
    nid =  int(pl.index[pl.display_name == nm][0]); e = Sb[Sb.nfl_id == nid].groupby("event_id").size().sort_values().index[-1]
    r1 = w[w.event_id == e]; tt = r1.t.to_numpy(); aa = r1.a_sg.to_numpy(); ssb = Sb[(Sb.event_id == e) & (Sb.t_trough <= 9.5)].sort_values("t_trough"); m = tt <= 10.5
    axx = inset(fig, [0.06+j*0.47, 0.12, 0.42, 0.40], INK, MUTE); axx.plot(tt[m], aa[m], color=col, lw=3.2); axx.axhline(0, color=SLATE, lw=.8)
    for _, row in ssb.iterrows(): axx.plot(row.t_trough+row.t_push, row.push, "o", color=col, ms=12, mec="white")
    axx.set_ylim(-6.5, 7); axx.set_xlim(0, 10.5); axx.set_xlabel("seconds", color=MUTE, fontsize=10)
    pz = float(Tn.loc[nm].push); axx.set_title(f"{nm}   Push {pz:+.1f} SD", loc="left", color="white", fontsize=17, fontweight="bold")
    if j == 0: axx.set_ylabel("acceleration, yd/s²", color=MUTE, fontsize=10)
ax.text(0.7, 4.95, "Each dot is the peak burst after a turn. Same position, same class, same drill.", fontsize=14, color=CREAM)
save(fig, "1C")
# ============ BEAT 2: where it matters
# 2A: current
im = plt.imread(OUT/"f2.png"); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off"); ax.text(im.shape[1]-40, 40, "OPTION 2A", fontsize=10, fontweight="bold", color=SLATE, ha="right", va="top"); save(fig, "2A")
# 2B: quarters
Ts = T.sort_values("push", ascending=False).reset_index(drop=True); qs = np.array_split(np.arange(len(Ts)), 4); qm = [Ts.pts.iloc[q].mean() for q in qs]
fig, ax = canvas("white", "2B"); ax.text(0.7, 6.8, "WHERE IT MATTERS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.1, "Split the tackles into four groups by Push", fontsize=34, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.45, "Pressure allowed vs expected, average of each group (above zero is better)", fontsize=14, color=SLATE)
bx = inset(fig, [0.07, 0.10, 0.88, 0.42], "white", SLATE); labs = ["Quickest", "Quick", "Slow", "Slowest"]
cols = [CR if v > 0 else "#9A9A9A" for v in qm]
for i, v in enumerate(qm): bx.bar(i, v, color=cols[i], width=.6); bx.text(i, v+(.12 if v >= 0 else -.12), f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=26, fontweight="bold", color=cols[i])
bx.axhline(0, color=INK, lw=1); bx.set_xticks(range(4)); bx.set_xticklabels([f"{l}\n{', '.join(Ts.display_name.iloc[q].str.split().str[-1].head(3))}..." for l, q in zip(labs, qs)], fontsize=11, color=INK); bx.set_ylim(-2.3, 2.3); bx.tick_params(axis="x", length=0)
save(fig, "2B"); R["quarters"] = [float(v) for v in qm]
# 2C: by class
fig, ax = canvas(CREAM, "2C"); ax.text(0.7, 6.8, "WHERE IT MATTERS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.1, "Tackles show it in every Combine class", fontsize=34, color=INK, fontweight="bold", va="center")
Tc = T.join(pl[["draft_year"]])
for j, yr in enumerate([2023, 2024, 2025]):
    d = Tc[Tc.draft_year == yr]; r = d[["push","pts"]].corr().iloc[0,1]
    axx = inset(fig, [0.06+j*0.315, 0.16, 0.27, 0.42], CREAM, SLATE); axx.scatter(d.push, d.pts, s=90, color=CR, lw=0)
    c1 = np.polyfit(d.push, d.pts, 1); xs = np.linspace(d.push.min(), d.push.max(), 10); axx.plot(xs, np.polyval(c1, xs), color=CR, lw=2); axx.axhline(0, color="#CCCCCC", lw=1)
    axx.set_title(f"{yr} class", loc="left", fontsize=16, fontweight="bold", color=INK); axx.text(.03, .93, f"{r:+.2f}", transform=axx.transAxes, fontsize=34, fontweight="bold", color=CR, va="top"); axx.text(.03, .74, f"n {len(d)}", transform=axx.transAxes, fontsize=11, color=SLATE)
    axx.set_xlabel("Push", fontsize=10, color=SLATE)
ax.text(0.7, 0.2, "Correlation of Push with pressure allowed vs expected, one panel per class", fontsize=11, color=SLATE)
save(fig, "2C")
# ============ BEAT 3: why care
im = plt.imread(OUT/"f3.png"); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off"); ax.text(im.shape[1]-40, 40, "OPTION 3A", fontsize=10, fontweight="bold", color=SLATE, ha="right", va="top"); save(fig, "3A")
# 3B: two scatters
S50 = D.dropna(subset=["push","pts","weight"])
fig, ax = canvas("white", "3B"); ax.text(0.7, 6.8, "WHY IT MATTERS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.1, "Weight says nothing, Push says something", fontsize=34, color=INK, fontweight="bold", va="center")
for j, (xc, lab, col) in enumerate([("weight", "Weight, lbs", "#9A9A9A"), ("push", "Push, quicker to the right", CR)]):
    axx = inset(fig, [0.07+j*0.47, 0.12, 0.40, 0.46], "white", SLATE); axx.scatter(S50[xc], S50.pts, s=70, color=col, lw=0, alpha=.85)
    c1 = np.polyfit(S50[xc], S50.pts, 1); xs = np.linspace(S50[xc].min(), S50[xc].max(), 10); axx.plot(xs, np.polyval(c1, xs), color=col, lw=2.5); axx.axhline(0, color="#DDDDDD", lw=1)
    r = S50[[xc, "pts"]].corr().iloc[0,1]; axx.set_title(f"{r:+.2f}", loc="left", fontsize=46, fontweight="bold", color=col, pad=14); axx.set_xlabel(lab, fontsize=11, color=SLATE); axx.set_ylim(-5, 5)
    if j == 0: axx.set_ylabel("pressure vs expected, points\n(above 0 is better)", fontsize=11, color=SLATE)
ax.text(0.7, 0.12, f"{len(S50)} linemen with a drill score and a pressure score", fontsize=11, color=SLATE)
save(fig, "3B")
# 3C: draft rewards vs protects
ms = {x["label"]: x for x in N3["measures"]}; items = [("Weight", "Weight"), ("40-yard speed", "40-yard peak speed"), ("Wave drill Push", "Wave drill push-off")]
fig, ax = canvas(INK, "3C"); ax.text(0.7, 6.8, "WHY IT MATTERS", fontsize=13, color=MUTE, fontweight="bold"); ax.text(0.7, 6.1, "The draft pays for size and speed, pressure does not", fontsize=30, color="white", fontweight="bold", va="center")
ax.text(3.3, 5.2, "WHAT THE DRAFT REWARDS", fontsize=13, color=MUTE, fontweight="bold", ha="center"); ax.text(10.0, 5.2, "WHAT STOPS PRESSURE", fontsize=13, color=MUTE, fontweight="bold", ha="center")
for i, (lab, key) in enumerate(items):
    y = 4.2-i*1.35; dv = ms[key]["draft"]["r"]; pv = ms[key]["poe"]["r"]
    ax.text(6.65, y, lab, fontsize=15, color="white", ha="center", va="center", fontweight="bold")
    ax.add_patch(Rectangle((5.6-dv*9, y-0.28), dv*9, 0.56, fc=MUTE, ec="none")); ax.text(5.6-dv*9-0.1, y, f"{dv:+.2f}", color=MUTE, fontsize=18, fontweight="bold", ha="right", va="center")
    ax.add_patch(Rectangle((7.7, y-0.28), max(pv, 0.01)*9 if pv > 0 else pv*9, 0.56, fc=LR if key.startswith("Wave") else SLATE, ec="none")); ax.text(7.7+max(pv, 0)*9+0.1, y, f"{pv:+.2f}", color=LR if key.startswith("Wave") else MUTE, fontsize=18, fontweight="bold", va="center")
ax.text(W/2, 0.7, "Correlation with being drafted earlier (left) and with allowing less pressure than expected (right)", fontsize=11, color=SLATE, ha="center")
save(fig, "3C")
# ============ BEAT 4: flags
im = plt.imread(OUT/"f4.png"); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off"); ax.text(im.shape[1]-40, 40, "OPTION 4A", fontsize=10, fontweight="bold", color=SLATE, ha="right", va="top"); save(fig, "4A")
# 4B: slopegraph
Tk = T.copy(); Tk["pr"] = Tk.draft_overall_pick.rank(method="first").astype(int); Tk["qr"] = Tk.push.rank(ascending=False, method="first").astype(int)
fig, ax = canvas("white", "4B"); ax.text(0.7, 7.05, "WHAT IT FINDS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.55, "Where the draft and the drill disagree", fontsize=30, color=INK, fontweight="bold", va="center")
ax.text(3.6, 5.82, "DRAFT ORDER", fontsize=11, color=SLATE, fontweight="bold", ha="right"); ax.text(9.7, 5.82, "PUSH ORDER", fontsize=11, color=SLATE, fontweight="bold")
y0, dy = 5.5, 0.222; hl = {"Ozzy Trapilo", "J.C. Latham", "Jalen Travis", "Armand Membou", "Paris Johnson"}
for _, r in Tk.iterrows():
    yl_, yr_ = y0-(r.pr-1)*dy, y0-(r.qr-1)*dy; good = r.pts > 0; col = GN if good else RD; big = r.display_name in hl
    ax.plot([3.75, 9.55], [yl_, yr_], color=col, lw=3 if big else 1, alpha=1 if big else .35)
    ax.text(3.6, yl_, f"{r.display_name}  {int(r.draft_overall_pick)}", fontsize=9.5 if not big else 11, ha="right", va="center", color=INK, fontweight="bold" if big else "normal")
    ax.text(9.7, yr_, f"{r.display_name}  {r.pts:+.1f}", fontsize=9.5 if not big else 11, va="center", color=col, fontweight="bold" if big else "normal")
ax.text(0.7, 6.1, "Green: fewer pressures than expected    Red: more    Thick lines: the biggest movers", fontsize=12, color=SLATE)
save(fig, "4B")
# 4C: first-round bars
fo = T[T.draft_overall_pick <= 32].sort_values("push", ascending=False); n = len(fo)
fig, ax = canvas(CREAM, "4C"); ax.text(0.7, 6.8, "WHAT IT FINDS", fontsize=13, color=SLATE, fontweight="bold"); ax.text(0.7, 6.1, "Ten first-round tackles, ranked by Push", fontsize=34, color=INK, fontweight="bold", va="center")
bx = inset(fig, [0.20, 0.10, 0.52, 0.55], CREAM, SLATE); ys = np.arange(n)[::-1]
for y, (_, r) in zip(ys, fo.iterrows()):
    bx.barh(y, r.pts, color=GN if r.pts > 0 else RD, height=.62); bx.text(r.pts+(.08 if r.pts >= 0 else -.08), y, f"{r.pts:+.1f}", va="center", ha="left" if r.pts >= 0 else "right", fontsize=12, fontweight="bold", color=INK)
bx.set_yticks(ys); bx.set_yticklabels([f"{r.display_name}  (pick {int(r.draft_overall_pick)})" for _, r in fo.iterrows()], fontsize=12, color=INK); bx.axvline(0, color=INK, lw=1); bx.tick_params(axis="y", length=0); bx.set_xlim(-3, 3.8)
bx.set_xlabel("pressure allowed vs expected, points (right of zero is better)", fontsize=10, color=SLATE); bx.axhline(n/2-0.5, color=INK, lw=1.2, ls="--")
ax.add_patch(FancyBboxPatch((9.9, 3.4), 3.0, 1.7, boxstyle="round,pad=0,rounding_size=0.1", fc=INK, ec="none")); ax.text(10.15, 4.55, f"{hi.pts.mean():+.1f}", fontsize=44, color="white", fontweight="bold", va="center"); ax.text(10.15, 3.8, "quicker half average", fontsize=12, color=MUTE, va="center")
ax.add_patch(FancyBboxPatch((9.9, 1.4), 3.0, 1.7, boxstyle="round,pad=0,rounding_size=0.1", fc="white", ec=SLATE)); ax.text(10.15, 2.55, f"{abs(round(lo.pts.mean(),1)):.1f}", fontsize=44, color=INK, fontweight="bold", va="center"); ax.text(10.15, 1.8, "slower half average", fontsize=12, color=SLATE, va="center")
save(fig, "4C")
# ============ BEAT 5: close
im = plt.imread(OUT/"f5.png"); fig = plt.figure(figsize=(W,H)); ax = fig.add_axes([0,0,1,1]); ax.imshow(im); ax.axis("off"); ax.text(im.shape[1]-40, 40, "OPTION 5A", fontsize=10, fontweight="bold", color=MUTE, ha="right", va="top"); save(fig, "5A")
# 5B: two rules with hit rates
late = T[(T.draft_overall_pick > 40) & (T.push > 0.4)]; early = T[(T.draft_overall_pick <= 32) & (T.push < 0)]
R["rule_late_quick"] = dict(names=list(late.display_name), better=int((late.pts > 0).sum()), n=len(late)); R["rule_early_slow"] = dict(names=list(early.display_name), worse=int((early.pts < 0).sum()), n=len(early))
fig, ax = canvas(INK, "5B"); yl(ax, CREAM); ax.text(0.7, 6.8, "TWO RULES FOR THE FILM ROOM", fontsize=13, color=MUTE, fontweight="bold"); ax.text(0.7, 6.1, "Draft and drill disagree? Watch the tape", fontsize=34, color="white", fontweight="bold", va="center")
for j, (cond, rule, hits, nn, nm_, col, verb) in enumerate([("TACKLE  +  PICK 41 OR LATER  +  QUICK PUSH", "Pull the film", R["rule_late_quick"]["better"], len(late), ", ".join(late.display_name.str.split().str[-1]), LR, "allowed fewer pressures than expected"), ("TACKLE  +  FIRST ROUND  +  SLOW PUSH", "Take a second look", R["rule_early_slow"]["worse"], len(early), ", ".join(early.display_name.str.split().str[-1]), MUTE, "allowed more pressures than expected")]):
    x = 0.7+j*6.2; ax.add_patch(FancyBboxPatch((x, 1.2), 5.8, 3.9, boxstyle="round,pad=0,rounding_size=0.1", fc="none", ec=col, lw=2))
    ax.text(x+0.3, 4.6, cond, fontsize=11.5, color=MUTE, fontweight="bold"); ax.text(x+0.3, 3.85, rule, fontsize=28, color="white", fontweight="bold")
    ax.text(x+0.3, 2.75, f"{hits} of {nn}", fontsize=60, color=col, fontweight="bold", va="center"); ax.text(x+0.3, 1.85, f"{verb}\n({nm_})", fontsize=12, color=CREAM, va="center", linespacing=1.5)
save(fig, "5B")
# 5C: statement + path
fig, ax = canvas(CREAM, "5C"); ax.text(0.8, 6.0, "Quick feet,\nclean pocket", fontsize=70, color=CR, fontweight="bold", va="center", linespacing=1.05)
ax.text(0.8, 3.75, "A Combine drill that reads tackles before the film does", fontsize=18, color=INK)
steps = [("NOW", "Push for every tackle\nin the 2023 to 2025 classes"), ("2026 COMBINE", "Score the new class,\nrecord the coach's point cue"), ("FILM ROOM", "Watch the tackles where\nPush and draft slot disagree")]
ax.plot([1.2, 11.0], [2.1, 2.1], color=SLATE, lw=2)
for i, (h, d) in enumerate(steps):
    x = 1.2+i*4.7; ax.add_patch(Circle((x, 2.1), 0.16, fc=CR, ec="none")); ax.text(x, 2.6, h, fontsize=13, color=CR, fontweight="bold"); ax.text(x, 1.55, d, fontsize=12.5, color=INK, va="top", linespacing=1.4)
ax.text(0.8, 0.4, "Logan Johnson, IU Indianapolis   |   NFL Big Data Bowl 2027", fontsize=10, color=SLATE)
save(fig, "5C")
import json; json.dump({k: v for k, v in R.items() if k in ("quarters","rule_late_quick","rule_early_slow")}, open(ROOT/"docs/story_numbers12.json","w"), indent=1); print("opts ok", R["rule_late_quick"], R["rule_early_slow"], R["quarters"])
