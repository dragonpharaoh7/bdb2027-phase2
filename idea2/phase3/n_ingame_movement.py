"""Tracking-to-tracking: in-game set movement (retreat depth, peak accel 0.5s, peak speed) vs Combine wave/mirror push-off. Exploratory."""
import json, numpy as np, pandas as pd
from scipy import stats
from common import TABLES, spearman_brown
D="../../data/processed/"
f=pd.read_parquet(D+"clean/ol_passset_features.parquet")
f=f[f.season.between(2023,2025)]
lk=pd.read_parquet(D+"phase3/link_table.parquet")
mi=pd.read_parquet(D+"phase3/wave_player_scores_mirror.parquet"); print(mi.columns.tolist())
out={}
for m in ["retreat_depth","peak_accel_05","peak_speed"]:
    g=f.dropna(subset=[m]).groupby("nfl_id")[m].agg(["mean","size"]).query("size>=30")
    gm=f.dropna(subset=[m]).groupby("nfl_id").game_id.apply(lambda s:sorted(s.unique()))
    h1,h2=[],[]
    for n in g.index:
        gs=gm[n]
        if len(gs)<4: continue
        x=f[(f.nfl_id==n)].dropna(subset=[m]); a=set(gs[::2])
        h1.append(x[x.game_id.isin(a)][m].mean()); h2.append(x[~x.game_id.isin(a)][m].mean())
    rho=stats.spearmanr(h1,h2)[0]
    j=g.join(lk[["push_c"]],how="inner").dropna()
    r=stats.pearsonr(j.push_c,j["mean"])
    out[m]={"players":len(g),"reliability":round(float(spearman_brown(rho)),2),"link_wave_push_c":{"n":len(j),"r":round(r[0],2),"p":round(r[1],3)}}
print(json.dumps(out,indent=1)); json.dump(out,open(f"{TABLES}/N_ingame_movement.json","w"),indent=1)
