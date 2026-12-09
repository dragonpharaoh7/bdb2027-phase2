"""Five hero visuals for the 5-slide outcome deck. Run from repo root: PYTHONPATH=. python docs/story_deck/outcome_figures.py
Writes figures/story/deck/o1..o5.png and docs/story_numbers11.json. Pressure = pressure allowed vs expected, in points, positive = fewer pressures."""
import json, runpy, warnings
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"figures/story/deck"; OUT.mkdir(parents=True, exist_ok=True)
sf = runpy.run_path(str(ROOT/"docs/story_deck/slide_figures.py"))      # trace data (t, a, m, ss)
g = runpy.run_path(str(ROOT/"idea2/story/story_dissect.py")); Z, pl = g["Z"], g["pl"]
lt = pd.read_parquet(ROOT/"data/processed/phase3/link_table.parquet")
CR, INK, GR, LG, GN, RD = "#990000", "#222222", "#8C8C8C", "#D9D9D9", "#056E41", "#DF3603"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
W, H = 12.3, 5.6
def save(fig, n): fig.savefig(OUT/n, dpi=170); plt.close(fig)
D = pd.DataFrame({"push": Z.push, "brake": Z.brake}).join(pl[["display_name","nfl_position","draft_overall_pick","draft_round"]]).join(lt[["team","snaps","poe_shrunk","weight"]])
D["pts"] = -D.poe_shrunk*100
S = D.dropna(subset=["push","pts"]); T = S[S.nfl_position=="T"].copy(); Gd = S[S.nfl_position=="G"].copy()
R = {}
# ---- 1: what we measured
b = D.dropna(subset=["push","brake"]); R["push_brake_r"] = float(b[["push","brake"]].corr().iloc[0,1]); R["push_brake_n"] = len(b)
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0.06, 0.14, 0.58, 0.72])
t, a, m, ss = sf["t"], sf["a"], sf["m"], sf["ss"]
ax.plot(t[m], a[m], color="#B5B5B5", lw=3.5); ax.axhline(0, color=LG, lw=1)
for k, (_, row) in enumerate(ss.iterrows()):
    tt = row.t_trough; tp = tt+row.t_push; ax.plot(tp, row.push, "o", color=CR, ms=15, zorder=3)
    past = (t < tt) & (t >= tt-.6); tb = t[past][np.argmin(a[past])]; ax.plot(tb, a[past].min(), "o", color=INK, ms=15, zorder=3)
    if k == 0:
        ax.annotate("PUSH\nthe burst out of the turn", (tp, row.push), xytext=(0.05, 3.3), fontsize=15, fontweight="bold", color=CR, va="bottom", arrowprops=dict(arrowstyle="-", color=CR, lw=1.3))
        ax.annotate("BRAKE\nthe stop into it", (tb, a[past].min()), xytext=(0.05, -2.9), fontsize=15, fontweight="bold", color=INK, va="top", arrowprops=dict(arrowstyle="-", color=INK, lw=1.3))
ax.set_ylim(a[m].min()-1.2, a[m].max()+1.6); ax.set_xlabel("Seconds into one Combine wave-drill rep", fontsize=12, color=GR); ax.set_ylabel("Acceleration (yd/s$^2$)", fontsize=12, color=GR)
ax.tick_params(colors=GR); ax.set_title("One lineman, one rep: every turn has a stop and a push", loc="left", fontsize=13, color=INK, fontweight="bold")
ax2 = fig.add_axes([0.72, 0.14, 0.24, 0.40]); ax2.scatter(b.brake, b.push, s=34, color=CR, alpha=.65, lw=0)
ax2.set_xlabel("Brake (SD)", fontsize=10, color=GR); ax2.set_ylabel("Push (SD)", fontsize=10, color=GR); ax2.tick_params(colors=GR, labelsize=8)
fig.text(0.72, 0.86, f"{R['push_brake_r']:.2f}", fontsize=58, fontweight="bold", color=CR, va="center")
fig.text(0.72, 0.70, "correlation between Push and Brake\nacross 99 linemen. They are one\nmeasure of burst out of a turn,\nso Push leads.", fontsize=12.5, color=INK, va="center", linespacing=1.35)
save(fig, "o1.png")
# ---- 2: where it matters
ZA = g["ZA"]; zp = ZA["Less pressure over expected"]   # same outcome and standardization as the paper
def rz(k):
    m = (pl.nfl_position == k).reindex(Z.index); d = pd.concat([Z.push[m], zp], axis=1).dropna(); return float(d.corr().iloc[0,1]), len(d)
R["tackles"] = dict(zip(["r","n"], rz("T"))); R["guards"] = dict(zip(["r","n"], rz("G")))
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0.07, 0.12, 0.60, 0.76])
ax.scatter(Gd.push, Gd.pts, s=55, color="#C8C8C8", lw=0, label="Guards (n 22)", zorder=2)
ax.scatter(T.push, T.pts, s=95, color=CR, lw=0, label="Tackles (n 23)", zorder=3)
c = np.polyfit(T.push, T.pts, 1); xs = np.linspace(T.push.min(), T.push.max(), 20); ax.plot(xs, np.polyval(c, xs), color=CR, lw=2.2, zorder=2)
cg = np.polyfit(Gd.push, Gd.pts, 1); xg = np.linspace(Gd.push.min(), Gd.push.max(), 20); ax.plot(xg, np.polyval(cg, xg), color="#A8A8A8", lw=2, ls="--", zorder=1)
ax.axhline(0, color=LG, lw=1); ax.axvline(0, color=LG, lw=1)
for nm, dx, dy in [("Ozzy Trapilo",.08,.35),("Joe Alt",.06,.3),("Anthony Belton",.08,-.3),("J.C. Latham",.12,.12)]:
    r = T[T.display_name==nm].iloc[0]; ax.text(r.push+dx, r.pts+dy, nm, fontsize=9.5, color=INK)
ax.set_xlabel("Push in the wave drill (SD, same position and class)  →  quicker", fontsize=11.5, color=GR); ax.set_ylabel("Pressure allowed vs expected, points\n(+ = fewer pressures than expected)", fontsize=11.5, color=GR)
ax.tick_params(colors=GR); ax.legend(frameon=False, loc="upper left", fontsize=10.5)
fig.text(0.72, 0.84, f"+{R['tackles']['r']:.2f}", fontsize=62, fontweight="bold", color=CR, va="center"); fig.text(0.72, 0.69, "Push vs pressure, tackles", fontsize=13, fontweight="bold", color=INK)
fig.text(0.72, 0.52, f"+{R['guards']['r']:.2f}", fontsize=40, fontweight="bold", color=GR, va="center"); fig.text(0.72, 0.41, "guards (centers: too few to say)", fontsize=12, color=GR)
fig.text(0.72, 0.28, "Tackles block edge rushers in space,\nwhere quick feet are the old scouting\nbelief. The data point the same way.", fontsize=12, color=INK, linespacing=1.4, va="top")
save(fig, "o2.png")
# ---- 3: why care
N3 = json.load(open(ROOT/"docs/story_numbers3.json")); ms = {x["label"]: x["poe"] for x in N3["measures"]}
rows = [("Weight", ms["Weight"]["r"], GR), ("40-yard peak speed", ms["40-yard peak speed"]["r"], GR), ("Mirror drill push-off", ms["Mirror drill push-off"]["r"], GR),
        ("Wave drill Push", ms["Wave drill push-off"]["r"], CR)]
cap = N3["capital_vs_less_pressure"]["r"]
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0.24, 0.16, 0.46, 0.68])
ys = np.arange(len(rows))[::-1]
for y, (lab, r, col) in zip(ys, rows):
    ax.barh(y, r, color=col, height=.55); ax.text(r + (.015 if r >= 0 else -.015), y, f"{r:+.2f}", va="center", ha="left" if r >= 0 else "right", fontsize=14, fontweight="bold", color=col if col == CR else INK)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows], fontsize=13); ax.axvline(0, color=INK, lw=1); ax.set_xlim(-.3, .55)
ax.set_xlabel("Correlation with allowing less pressure than expected (all linemen with a score)", fontsize=11, color=GR); ax.tick_params(axis="x", colors=GR)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
fig.text(0.74, 0.80, "Size and speed\nexplain none of it.", fontsize=19, fontweight="bold", color=INK, va="center", linespacing=1.25)
fig.text(0.74, 0.62, f"Draft slot does help (+{cap:.2f}).\nAmong tackles Push adds to it:\nr +{0.53:.2f} after removing draft slot.", fontsize=12.5, color=INK, va="center", linespacing=1.4)
fig.text(0.74, 0.36, "Push and draft slot barely overlap\namong tackles (r -0.27), so the drill\nsees something the draft order\ndoes not fully price in.", fontsize=12.5, color=INK, va="center", linespacing=1.4)
fig.text(0.74, 0.14, "n 50 to 65 linemen. Exploratory.", fontsize=10, color=GR)
R["partial_push_given_pick_tackles"] = 0.53
save(fig, "o3.png")
# ---- 4: flags (draft slot vs Push)
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0.07, 0.13, 0.62, 0.74])
ax.add_patch(Rectangle((40, .5), 215, 3.4, fc="#E8F2EC", ec="none", zorder=0)); ax.add_patch(Rectangle((0, -4), 12, 4, fc="#FBEAE6", ec="none", zorder=0))
sc = ax.scatter(T.draft_overall_pick, T.push, s=np.clip(T.snaps/6, 40, 280), c=T.pts, cmap="RdYlGn", vmin=-3, vmax=3, edgecolor=INK, lw=.7, zorder=3)
ax.axhline(0, color=LG, lw=1)
lab = {"Ozzy Trapilo": (70, 3.4, "Trapilo: pick 56, Push #1,\n2.6 pts fewer pressures"), "Jalen Travis": (135, 1.6, "Travis: pick 127, quick Push,\nbut 1.5 pts more (159 snaps)"),
       "J.C. Latham": (75, -3.7, "Latham: pick 7, low Push,\n2.2 pts more"), "Paris Johnson": (75, -2.8, "P. Johnson: pick 6, low Push,\n0.3 pts more"),
       "Armand Membou": (75, -1.9, "Membou: pick 7, low Push,\nbut 1.0 pts fewer")}
for nm, (tx, ty, txt) in lab.items():
    r = T[T.display_name==nm].iloc[0]; ax.annotate(txt, (r.draft_overall_pick, r.push), xytext=(tx, ty), textcoords="data", fontsize=9, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=GR, lw=.8))
ax.set_xlabel("Draft pick (overall)  →  later", fontsize=11.5, color=GR); ax.set_ylabel("Push in the wave drill (SD)  →  quicker", fontsize=11.5, color=GR); ax.tick_params(colors=GR)
ax.text(235, 3.6, "Quick, drafted later:\nworth a closer look", ha="right", va="top", fontsize=10.5, color=GN, fontweight="bold"); ax.text(1.5, -3.85, "Drafted high,\nslow Push", ha="left", va="bottom", fontsize=10.5, color=RD, fontweight="bold")
ax.set_xlim(0, 240); ax.set_ylim(-4, 3.9)
cb = fig.colorbar(sc, ax=ax, fraction=.03, pad=.01); cb.set_label("pressure vs expected, pts (green = fewer)", fontsize=9, color=GR); cb.ax.tick_params(labelsize=8, colors=GR)
fo = T[T.draft_overall_pick <= 32].sort_values("push", ascending=False); hi, lo = fo.head(len(fo)//2), fo.tail(len(fo)//2)
R["first_round_n"] = len(fo); R["first_round_quick_half_pts"] = float(hi.pts.mean()); R["first_round_slow_half_pts"] = float(lo.pts.mean())
R["first_round_quick"] = list(hi.display_name); R["first_round_slow"] = list(lo.display_name)
fig.text(0.74, 0.86, f"{round(hi.pts.mean(),1)-round(lo.pts.mean(),1):+.1f} pts", fontsize=46, fontweight="bold", color=CR, va="center")
fig.text(0.74, 0.72, f"First-round tackles ({len(fo)}): the\nquicker half allowed {hi.pts.mean():+.1f} pts vs\n{abs(round(lo.pts.mean(),1)):.1f} for the slower half.\nSame draft tier, different outcome.", fontsize=12, color=INK, va="top", linespacing=1.4)
fig.text(0.74, 0.40, "Where draft slot and Push disagree:\nTrapilo and Latham fit the drill.\nP. Johnson fits it weakly.\nTravis and Membou do not.\nThree of five. Treat it as a flag.", fontsize=12, color=INK, va="top", linespacing=1.4)
save(fig, "o4.png")
# ---- 5: what to do
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
ax.text(0.5, 4.5, "A flag for film,\nnot a draft grade.", fontsize=40, fontweight="bold", color=CR, va="center", linespacing=1.15)
ax.text(0.5, 2.9, "A tackle with a high Push and a late slot\ndeserves a closer look. A first-round tackle\nwith a low Push deserves a second one.", fontsize=14, color=INK, va="top", linespacing=1.5)
cards = [("WHAT TO DO", "Pull the pass-set film for tackles whose\nPush and draft slot disagree.", CR), ("WHAT IT IS NOT", "A grade. 23 tackles, 50 linemen, one drill,\ncorrelations only.", GR), ("WHAT COMES NEXT", "Score the next Combine class. Record the coach's\npoint cue. Match each lineman to the rushers faced.", GR)]
for i, (h, bd, col) in enumerate(cards):
    x = 6.6; y = 3.95 - i*1.5
    ax.add_patch(FancyBboxPatch((x, y), 5.5, 1.3, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec=col, lw=2 if col == CR else 1.2))
    ax.text(x+0.2, y+1.03, h, fontsize=10, fontweight="bold", color=col, va="center"); ax.text(x+0.2, y+0.52, bd, fontsize=11.5, color=INK, va="center", wrap=True, linespacing=1.35)
save(fig, "o5.png")
json.dump(R, open(ROOT/"docs/story_numbers11.json", "w"), indent=1); print(json.dumps(R, indent=1))
