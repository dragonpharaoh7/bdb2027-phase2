"""Map of wave push-off against other outcomes, in-game movement, Combine measures and draft capital.
Run from repo root after idea2/phase3 a, b, c and idea2/story/story_measures.py, story_draft.py:
    PYTHONPATH=. python idea2/story/story_map.py
Writes figures/story/extra/story_map_wave_vs_all.png and docs/story_numbers4.json. Exploratory. Every row is the correlation
of wave push-off (position-centered mean push-off, higher is quicker) with the named measure, same position.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "idea2" / "phase3"))
from common import OUT, CLEAN, PQ, KEYS, load_snaps, IU_RED, INK, MUTED, fisher_ci  # noqa
FIG = ROOT / "figures" / "story"; GRAY = "#A9B2BA"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK})
L = pd.read_parquet(OUT / "link_table.parquet")
S2 = json.load(open(ROOT / "docs" / "story_numbers2.json")); S3 = json.load(open(ROOT / "docs" / "story_numbers3.json"))
W = pd.read_parquet(OUT / "wave_player_scores.parquet")
push = W.push_c.where(W.n_sub >= 2)
cls = L.draft_year.reindex(push.index)
cls = cls.fillna(pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id").draft_year.reindex(push.index))
push_cc = push - push.groupby(cls).transform("mean")

def rci(x, y):
    d = pd.concat([x, y], axis=1).dropna(); r = d.corr().iloc[0, 1]; lo, hi = fisher_ci(r, len(d)); return dict(n=len(d), r=float(r), lo=float(lo), hi=float(hi))

# outcomes at player level, same snaps and same 65 linemen as POE
f = load_snaps()
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["sack_allowed", "time_to_qb_hurry", "quick_pressure"])
f = f.merge(pp, on=KEYS, how="left", suffixes=("", "_pp"))
f["sack"] = f["sack_allowed"].fillna(0).astype(float)   # hurry and quick-pressure fields exist on about 1% of snaps and are left out
ids = L.index
P = f[f.nfl_id.isin(ids)].groupby("nfl_id").agg(rate=("y", "mean"), sack=("sack", "mean"))
P["poe"] = L.poe_shrunk; P["ppoe"] = L.ppoe
# in-game set movement, all linemen with 100+ snaps in the features file
ft = pd.read_parquet(CLEAN / "ol_passset_features.parquet")
ft = ft[ft.dropback_duration > 2]
mv = ft.groupby("nfl_id").agg(retreat=("retreat_depth", "mean"), accel05=("peak_accel_05", "mean"), speed=("peak_speed", "mean"), pos=("nfl_position", "first"), n=("pressure_allowed", "size"))
mv = mv[mv.n >= 100]
for c in ["retreat", "accel05", "speed"]: mv[c] = mv[c] - mv.groupby("pos")[c].transform("mean")
# Combine
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
ol = pl[pl.nfl_position.isin(["T", "G", "C"])].join(cr[["combine_height", "combine_weight", "arm_length"]])
Mi = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet"); ol["mirror"] = Mi.push_c.where(Mi.n_sub >= 2).reindex(ol.index)
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
fo = c[c.drill_name.eq("FORTY_YARD_DASH") & c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.isin(ol.index)]
fe = fo.groupby(["event_id", "nfl_id"]).agg(v=("s_sg", "max"), a=("a_sg", "max")).reset_index().groupby("nfl_id")[["v", "a"]].mean()
ol["f_speed"] = fe.v.reindex(ol.index); ol["f_accel"] = fe.a.reindex(ol.index)
for col in ["combine_height", "combine_weight", "arm_length", "f_speed", "f_accel", "mirror"]: ol[col] = ol[col] - ol.groupby("nfl_position")[col].transform("mean")
zz = ol[["combine_weight", "combine_height", "arm_length"]]; ol["sizecomp"] = (zz / zz.std()).mean(axis=1, skipna=False)
ol["capital"] = -np.log(ol.draft_overall_pick)

rows = []
def add(lab, grp, y): rows.append(dict(label=lab, group=grp, **rci(push, y), cc=rci(push_cc, y)))
add("Pressure allowed over expected", "Pressure outcomes", P.poe)
add("Raw pressure rate", "Pressure outcomes", P.rate)
add("Peak pressure probability over expected", "Pressure outcomes", P.ppoe)
add("Sack rate", "Pressure outcomes", P.sack)
add("Retreat depth in the set", "In-game set movement", mv.retreat)
add("First-step acceleration in the set", "In-game set movement", mv.accel05)
add("Peak speed in the set", "In-game set movement", mv.speed)
g = S2["gap"]["gap_vs_wave_push"]; rows.append(dict(label="Gap control", group="In-game set movement", **g, cc=S2["gap"]["gap_vs_wave_push_within_class"]))
add("Mirror drill push-off", "Other Combine measures", ol.mirror)
add("40-yard peak speed", "Other Combine measures", ol.f_speed)
add("40-yard peak acceleration", "Other Combine measures", ol.f_accel)
add("Weight", "Other Combine measures", ol.combine_weight)
add("Size composite", "Other Combine measures", ol.sizecomp)
add("Drafted earlier", "Draft", ol.capital)
json.dump(rows, open(ROOT / "docs" / "story_numbers4.json", "w"), indent=1)
for r_ in rows: print(r_["group"][:10], r_["label"], r_["n"], round(r_["r"], 2), round(r_["lo"], 2), round(r_["hi"], 2))

fig, ax = plt.subplots(figsize=(9.6, 6))
y = 0; ypos = []
for i, r_ in enumerate(rows):
    if i and r_["group"] != rows[i - 1]["group"]: y += .8
    ypos.append(y); y += 1
top = max(ypos); cm = {"Pressure outcomes": IU_RED, "In-game set movement": INK, "Other Combine measures": MUTED, "Draft": GRAY}
for r_, yy in zip(rows, ypos):
    col = cm[r_["group"]]; yy = top - yy
    ax.plot([r_["lo"], r_["hi"]], [yy, yy], color=col, lw=2.2); ax.plot(r_["r"], yy, "o", color=col, ms=9, zorder=3)
    ax.plot(r_["cc"]["r"], yy - .27, "o", mfc="white", mec=col, mew=1.6, ms=7, zorder=3)
    ax.text(0.97, yy, f"n {r_['n']}", ha="right", va="center", color=MUTED, fontsize=8.5)
ax.set_yticks([top - yy for yy in ypos], [r_["label"] for r_ in rows], fontsize=9.5)
seen = set()
for r_, yy in zip(rows, ypos):
    if r_["group"] not in seen:
        seen.add(r_["group"]); ax.text(-0.97, top - yy + .62, r_["group"].upper(), fontsize=8, color=cm[r_["group"]], fontweight="bold")
ax.axvline(0, color=INK, lw=1); ax.set_xlim(-1, 1); ax.set_ylim(-.8, top + 1.1)
ax.plot([], [], "o", color=INK, label="as measured, same position"); ax.plot([], [], "o", mfc="white", mec=INK, mew=1.6, label="within Combine class")
ax.legend(frameon=False, loc="upper right", fontsize=9, bbox_to_anchor=(0.86, 0.98))
ax.set_xlabel("Correlation with wave push-off, same position")
fig.suptitle("Wave push-off goes with fewer pressures, and not with size, 40 speed or draft slot", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Dots are correlations with position-centered wave push-off, bars 95% intervals. Open dots compare linemen within their Combine class. Pressure outcomes: 65 linemen with 100+ snaps (50 with a wave score). Source: BDB 2027.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, .94)); fig.savefig(FIG / "extra/story_map_wave_vs_all.png", dpi=200); plt.close()
