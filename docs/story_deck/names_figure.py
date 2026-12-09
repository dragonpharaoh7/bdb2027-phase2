"""Names slide: top tackles by Push with pressure vs expected and public honors, plus the contrast row.
Run from repo root after staging data: PYTHONPATH=. python docs/story_deck/names_figure.py
Writes figures/story/deck/s_names.png and docs/story_numbers10.json. Honors come from public pages cited in docs/oline-names-sources.md."""
import json, runpy, warnings
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
g = runpy.run_path(str(ROOT/"idea2"/"story"/"story_dissect.py"))
Z, pl = g["Z"], g["pl"]
lt = pd.read_parquet(ROOT/"data/processed/phase3/link_table.parquet")
d = pd.DataFrame({"push": Z.push, "brake": Z.brake}).join(pl[["display_name","nfl_position","draft_round","draft_overall_pick"]]).join(lt[["team","snaps","poe_shrunk"]])
d["pts"] = -d.poe_shrunk*100          # positive = fewer pressures than expected, in percentage points
t = d[(d.nfl_position=="T") & d.push.notna() & d.pts.notna()].sort_values("push", ascending=False).copy()
t["rank"] = range(1, len(t)+1)
top, bot = t.head(5), t.tail(5)
out = dict(n_tackles=len(t), top5_mean_pts=float(top.pts.mean()), bottom5_mean_pts=float(bot.pts.mean()),
           top5_names=list(top.display_name), bottom5_names=list(bot.display_name),
           r_push_pts_tackles=float(t[["push","pts"]].corr().iloc[0,1]))
rows = t.set_index("display_name")
HON = {  # public record, see docs/oline-names-sources.md
 "Ozzy Trapilo": "Seven straight starts at LT.\nTorn patellar tendon in the playoffs.",
 "Josh Conerly": "Starter. No honors listed.",
 "Troy Fautanu": "Rookie year ended by a knee injury.\n2025 starter at RT.",
 "Joe Alt": "First Pro Bowl selection (2025).\nSeason ended by ankle surgery.",
 "Kelvin Banks": "Started all 17. PFWA All-Rookie.",
}
CON = {
 "Armand Membou": ("Counterexample", "Below-average Push. PFWA All-Rookie 2025."),
 "Roger Rosengarten": ("Counterexample", "Middle of the pack. PFWA All-Rookie 2024."),
 "J.C. Latham": ("Bottom of list", "17 starts in 2024, 13 in 2025. No honors."),
 "Anthony Belton": ("Bottom of list", "Lowest Push in the sample. No honors."),
}
CRIM, GRAY, DK = "#990000", "#8C8C8C", "#222222"
fig = plt.figure(figsize=(12.3, 5.6)); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,12.3); ax.set_ylim(0,5.6); ax.axis("off")
def pick(r, nm=""):
    if nm == "J.C. Latham": return "R1"   # pick number not verified from a page I could read
    return f"R{int(r.draft_round)} #{int(r.draft_overall_pick)}" if pd.notna(r.draft_overall_pick) else ""
def card(x, y, w, h, name, r, note, tag=None, hl=False):
    nm = name
    ax.add_patch(FancyBboxPatch((x,y), w, h, boxstyle="round,pad=0.0,rounding_size=0.08", fc="white", ec=CRIM if hl else "#CCCCCC", lw=1.6 if hl else 1))
    ax.text(x+0.14, y+h-0.28, name, fontsize=12.5, fontweight="bold", color=DK, va="center")
    ax.text(x+0.14, y+h-0.54, f"{r.team.split(',')[0]}  {pick(r, nm)}  {int(r.snaps)} snaps", fontsize=8.5, color=GRAY, va="center")
    ax.text(x+0.14, y+h-1.02, f"{r.push:+.1f}", fontsize=22, fontweight="bold", color=CRIM, va="center")
    ax.text(x+0.14, y+h-1.32, "Push (SD)", fontsize=8, color=GRAY, va="center")
    col = "#056E41" if r.pts > 0 else "#DF3603"
    ax.text(x+w/2+0.05, y+h-1.02, f"{r.pts:+.1f}", fontsize=22, fontweight="bold", color=col, va="center")
    ax.text(x+w/2+0.0, y+h-1.40, "pts vs expected\n(+ = fewer pressures)", fontsize=7.4, linespacing=1.15, color=GRAY, va="center")
    ax.text(x+0.14, y+0.42, note, fontsize=8.6, color=DK, va="center", linespacing=1.3)
    if tag: ax.text(x+w-0.12, y+h-0.54, tag, fontsize=8, color=CRIM, ha="right", va="center", fontweight="bold")
w, gap = 2.36, 0.1
ax.text(0.05, 5.42, "TOP FIVE TACKLES BY PUSH (of 23 with a pressure score)", fontsize=9.5, color=CRIM, fontweight="bold", va="center")
for i, (nm, r) in enumerate(top.set_index("display_name").iterrows()):
    card(0.05 + i*(w+gap), 3.0, w, 2.2, nm, r, HON.get(nm, ""), tag=f"#{i+1}", hl=True)
ax.text(0.05, 2.78, "CONTRAST: A COUNTEREXAMPLE AND THE BOTTOM OF THE LIST", fontsize=9.5, color=GRAY, fontweight="bold", va="center")
w2 = 2.92
for i, (nm, (tag, note)) in enumerate(CON.items()):
    r = rows.loc[nm]; r = r if isinstance(r, pd.Series) else r.iloc[0]
    card(0.05 + i*(w2+0.12), 0.1, w2, 2.4, nm, r, note, tag=tag)
Path(ROOT/"figures/story/deck").mkdir(parents=True, exist_ok=True)
fig.savefig(ROOT/"figures/story/deck/s_names.png", dpi=170); json.dump(out, open(ROOT/"docs/story_numbers10.json","w"), indent=1)
print(json.dumps(out, indent=1)); print(t[["display_name","push","pts","snaps"]].head(5).round(2)); print(rows.loc[list(CON)][["push","pts","snaps"]].round(2))
