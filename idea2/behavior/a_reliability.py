"""Block 1: distributions and reliability gate for behavior features (gate 0.60)."""
import json, warnings
from common_b import *
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
d = build_snap_table(); d.to_parquet(BOUT / "snap_features.parquet", index=False)
cols = SINGLE + PAIR + ["depth_1p5"]
res = [c + "_r" for c in cols]
n = d.groupby("nfl_id").size(); d100 = d[d.nfl_id.isin(n[n >= MIN_PLAYS].index)].copy()
print("snaps", len(d), "players 100+", d100.nfl_id.nunique())

def split_game(df, c, nsplit=200, min_n=1):
    out = []; games = df.groupby("nfl_id").game_id.unique()
    for _ in range(nsplit):
        half = {p: set(rng.permutation(g)[: len(g) // 2]) for p, g in games.items()}
        h = df.game_id.values; ids = df.nfl_id.values
        isa = np.array([g in half[p] for g, p in zip(h, ids)])
        x = df[[c]].assign(a=isa, p=ids).dropna()
        A = x[x.a].groupby("p")[c].agg(["mean", "size"]); B = x[~x.a].groupby("p")[c].agg(["mean", "size"])
        A, B = A[A["size"] >= min_n].align(B[B["size"] >= min_n], join="inner")
        if len(A) < 10: continue
        out.append(spearman_brown(np.corrcoef(A["mean"], B["mean"])[0, 1]))
    return float(np.mean(out)), float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), len(A)

def split_season(df, c):
    g = df.dropna(subset=[c]).groupby(["nfl_id", "season"])[c].agg(["mean", "size"]).reset_index()
    g = g[g["size"] >= 20]; out = {}
    for a, b in [(2023, 2024), (2024, 2025)]:
        m = g[g.season == a].merge(g[g.season == b], on="nfl_id")
        out[f"{a}_{b}"] = (float(np.corrcoef(m.mean_x, m.mean_y)[0, 1]), len(m)) if len(m) > 8 else (None, len(m))
    return out

def icc1(df, c):
    x = df[["nfl_id", c]].dropna(); g = x.groupby("nfl_id")[c]; k = g.size(); N = len(x)
    gm = x[c].mean(); n0 = (N - (k ** 2).sum() / N) / (len(k) - 1)
    msb = (k * (g.mean() - gm) ** 2).sum() / (len(k) - 1); msw = ((x[c] - g.transform("mean")) ** 2).sum() / (N - len(k))
    return float((msb - msw) / (msb + (n0 - 1) * msw)), float(n0)

rows = []
for c in cols:
    r = c + "_r"
    sub = d100 if c in SINGLE + ["depth_1p5"] else d100[d100[c].notna()]
    if c in PAIR:                         # pair features: players with 30+ pair-snaps
        npair = sub.groupby("nfl_id")[c].count(); sub = sub[sub.nfl_id.isin(npair[npair >= 30].index)]
    m, lo, hi, np_ = split_game(sub, r, min_n=10 if c in PAIR else 1)
    ic, n0 = icc1(sub, r)
    rows.append(dict(feature=c, n_players=sub.nfl_id.nunique(), splithalf=m, lo=lo, hi=hi, icc1=ic,
                     mean=float(d[c].mean()), sd=float(d[c].std()), season=json.dumps(split_season(sub, r)),
                     passes_gate=bool(m >= 0.60)))
# reference columns from Phase 3 snaps (raw, unadjusted)
for c in ["peak_accel_05", "peak_speed"]:
    d100[c + "_r"] = smf.ols(f"{c} ~ {CTX}", d).fit().resid.loc[d100.index]
    m, lo, hi, _ = split_game(d100, c + "_r"); ic, _ = icc1(d100, c + "_r")
    rows.append(dict(feature=c, n_players=d100.nfl_id.nunique(), splithalf=m, lo=lo, hi=hi, icc1=ic, mean=float(d[c].mean()), sd=float(d[c].std()), season="", passes_gate=bool(m >= .6)))
T = pd.DataFrame(rows); T.to_csv(BTAB / "B1_reliability.csv", index=False)
print(T.round(3).to_string())
