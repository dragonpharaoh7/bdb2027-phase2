"""Block A extra: how much of the reliability gap depends on how the halves are cut."""
import json, numpy as np, pandas as pd
from common import *
rng = np.random.default_rng(SEED)
f = load_snaps(); m = fit_expected(f); f["xp"] = m.predict(f); f["oe"] = f.y - f.xp
cnt = f.groupby("nfl_id").size()
res = {}
for label, minn in [("100+", 100), ("300+", 300)]:
    k = f[f.nfl_id.isin(cnt[cnt >= minn].index)]
    for how in ["random_snaps", "by_game", "odd_even_week"]:
        out = {"y": [], "oe": []}
        games = k.game_id.unique()
        for _ in range(200):
            if how == "random_snaps": h = rng.random(len(k)) < .5
            elif how == "by_game":
                gh = dict(zip(games, rng.random(len(games)) < .5)); h = k.game_id.map(gh).values
            else:
                gm = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet").set_index("game_id").week
                h = (k.game_id.map(gm) % 2 == 0).values
            a = k[h].groupby("nfl_id")[["y", "oe"]].mean(); b = k[~h].groupby("nfl_id")[["y", "oe"]].mean(); a, b = a.align(b, join="inner", axis=0)
            for c in out: out[c].append(spearman_brown(np.corrcoef(a[c], b[c])[0, 1]))
            if how == "odd_even_week": break
        res[f"{label}|{how}"] = dict(n=int(k.nfl_id.nunique()), **{c: float(np.mean(v)) for c, v in out.items()})
df = pd.DataFrame(res).T; print(df.round(3)); df.round(3).to_csv(TABLES / "A3b_reliability_by_split.csv")
