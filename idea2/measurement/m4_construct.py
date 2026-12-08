"""Q5: construct validity of OL Combine drill scores against 40, size, other drills, and in-game movement."""
import json
from mcommon import *

pl = players(); ol = pl[pl.nfl_position.isin(["T", "G", "C"])].set_index("nfl_id")
sw = pd.read_parquet(OUT / "subreps_wave.parquet"); sm = pd.read_parquet(OUT / "subreps_mirror.parquet")
A = pd.DataFrame(index=ol.index)
A["wave_push"] = sw.groupby("nfl_id").push.mean(); A["wave_entry"] = sw.groupby("nfl_id").entry.mean(); A["wave_n"] = sw.groupby("nfl_id").size()
A["mirror_push"] = sm.groupby("nfl_id").push.mean(); A["mirror_entry"] = sm.groupby("nfl_id").entry.mean(); A["mirror_n"] = sm.groupby("nfl_id").size()
G = pd.read_parquet(OUT / "wave_mirror_geometry.parquet")
A["wave_peak_shuffle_speed"] = G[G.drill == "wave"].set_index("nfl_id").shuffle_peak_speed
A["wave_runout_peak"] = G[G.drill == "wave"].set_index("nfl_id").runout_peak
A["wave_shuffle_peak_accel"] = G[G.drill == "wave"].set_index("nfl_id").shuffle_peak_accel
A["mirror_shuffle_peak_accel"] = G[G.drill == "mirror"].set_index("nfl_id").shuffle_peak_accel
f = pd.read_parquet(OUT / "reps_forty.parquet").groupby("nfl_id")[["t10", "fly_10_30", "peak_speed", "peak_accel"]].mean().add_prefix("s40_")
d = pd.read_parquet(OUT / "reps_forty.parquet")  # placeholder to keep import order simple
D = pd.read_parquet(OUT / "reps_drop.parquet"); D["side"] = np.where(D.y_shift < 0, "L", "R")
dd = D.sort_values("t0").drop_duplicates(["nfl_id", "side"]).groupby("nfl_id")[["peak_speed", "peak_accel_05", "depth"]].mean().add_prefix("drop_")
A = A.join(f).join(dd)
cols = ["combine_weight", "combine_height", "arm_length", "forty", "ten_yd_split", "vertical", "broad_jump", "three_cone", "short_shuttle", "bench_reps", "ngs_athleticism_score", "nfl_position", "draft_year"]
A = A.join(ol[cols])
# in-game movement: player means over pass-set snaps
gm = pd.read_parquet(CLEAN / "ol_passset_features.parquet")
gm = gm[gm.pass_rushers_encountered > 0]
ig = gm.groupby("nfl_id").agg(snaps=("play_id", "size"), g_peak_speed=("peak_speed", "mean"), g_peak_accel05=("peak_accel_05", "mean"), g_retreat=("retreat_depth", "mean"))
A = A.join(ig[ig.snaps >= 30])
# in-game reliability, split by game halves (random, 200 splits)
rng = np.random.default_rng(SEED); rel = {}
for col, nm in (("peak_speed", "g_peak_speed"), ("peak_accel_05", "g_peak_accel05"), ("retreat_depth", "g_retreat")):
    keep = ig[ig.snaps >= 30].index; g = gm[gm.nfl_id.isin(keep)]; rs = []
    games = g.groupby("nfl_id").game_id.unique()
    for _ in range(200):
        a, b = [], []
        for nid, gs in games.items():
            h = set(rng.permutation(gs)[: len(gs) // 2]); sub = g[g.nfl_id == nid]
            a.append(sub[sub.game_id.isin(h)][col].mean()); b.append(sub[~sub.game_id.isin(h)][col].mean())
        a, b = np.array(a), np.array(b); mk = ~(np.isnan(a) | np.isnan(b)); rs.append(spearman_brown(np.corrcoef(a[mk], b[mk])[0, 1]))
    rel[nm] = dict(rel=float(np.mean(rs)), lo=float(np.percentile(rs, 2.5)), hi=float(np.percentile(rs, 97.5)), players=len(keep))
A.to_parquet(OUT / "player_scores_measurement.parquet")

def center(df, col, by):
    return df[col] - df.groupby(by)[col].transform("mean")
def corr(x, y, df, by):
    m = df[[x, y]].notna().all(axis=1) & df[by[0]].notna() if by else df[[x, y]].notna().all(axis=1)
    z = df[m].copy()
    if by:
        z[x] = center(z, x, by); z[y] = center(z, y, by)
    n = len(z); r = z[x].corr(z[y]); lo, hi = fisher_ci(r, n - (z.groupby(by).ngroups if by else 0)) if n > 6 else (np.nan, np.nan)
    return n, r, lo, hi
A["pos"] = A.nfl_position
A["pc"] = A.pos + "_" + A.draft_year.astype(str)
ms = {"wave_push": ("wave push-off", 1), "mirror_push": ("mirror push-off", 1), "wave_shuffle_peak_accel": ("wave whole-shuffle peak accel", 1),
      "wave_entry": ("wave entry speed", 1), "mirror_entry": ("mirror entry speed", 1), "wave_runout_peak": ("wave run-out peak speed", 1),
      "drop_peak_speed": ("pass-rush drop peak speed", 1), "drop_peak_accel_05": ("pass-rush drop accel 0.5 s", 1)}
comp = {"forty": "stopwatch 40 (s)", "ten_yd_split": "stopwatch 10-yd (s)", "s40_peak_speed": "sensor 40 peak speed", "s40_fly_10_30": "sensor 10-30 yd split",
        "s40_peak_accel": "sensor 40 peak accel", "combine_weight": "weight", "combine_height": "height", "vertical": "vertical", "broad_jump": "broad jump",
        "three_cone": "3-cone", "short_shuttle": "short shuttle", "ngs_athleticism_score": "NGS athleticism", "g_peak_speed": "in-game pass-set peak speed",
        "g_peak_accel05": "in-game peak accel 0-0.5 s", "g_retreat": "in-game retreat depth"}
rows = []
for x in ms:
    for y in comp:
        for adj, by in (("position", ["pos"]), ("position+class", ["pc"])):
            n, r, lo, hi = corr(x, y, A, by); rows.append(dict(score=x, comparator=y, adj=adj, n=n, r=r, lo=lo, hi=hi))
C = pd.DataFrame(rows); C.to_csv(MT / "M5_construct_corr.csv", index=False)
# stand-alone checks: stopwatch 40 vs sensor 40 speed, sensor peak speed vs in-game peak speed
extra = []
for x, y in (("forty", "s40_peak_speed"), ("forty", "s40_fly_10_30"), ("ten_yd_split", "s40_t10"), ("s40_peak_speed", "g_peak_speed"), ("s40_peak_accel", "g_peak_accel05"),
             ("forty", "g_peak_speed"), ("combine_weight", "forty"), ("combine_weight", "s40_peak_speed"), ("wave_push", "wave_entry"), ("mirror_push", "mirror_entry"),
             ("wave_push", "mirror_push"), ("wave_entry", "mirror_entry"), ("drop_peak_speed", "g_peak_speed"), ("drop_peak_accel_05", "g_peak_accel05"), ("g_peak_speed", "g_peak_accel05")):
    for adj, by in (("position", ["pos"]), ("position+class", ["pc"])):
        n, r, lo, hi = corr(x, y, A, by); extra.append(dict(x=x, y=y, adj=adj, n=n, r=r, lo=lo, hi=hi))
E_ = pd.DataFrame(extra); E_.to_csv(MT / "M5_extra_pairs.csv", index=False)
json.dump(dict(ingame_reliability=rel), open(MT / "M5_ingame_reliability.json", "w"), indent=1)
print(rel)
print(E_.round(3).to_string(index=False))
v = C[(C.adj == "position+class") & C.comparator.isin(["forty", "ten_yd_split", "s40_peak_speed", "s40_fly_10_30", "combine_weight", "g_peak_speed", "g_peak_accel05", "g_retreat"])]
print(v.pivot(index="score", columns="comparator", values="r").round(2).to_string())
print(v.pivot(index="score", columns="comparator", values="n").to_string())
