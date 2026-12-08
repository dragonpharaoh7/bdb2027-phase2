"""R3-F spacing/gap integrity between adjacent cohort OL (exploratory, expected null)."""
import json, numpy as np, pandas as pd
from scipy import stats
from common import SEED, TABLES, spearman_brown
D="../../data/processed/"
w=pd.read_parquet(D+"clean/ol_passset_window.parquet",columns=["game_id","play_id","nfl_id","x","y","t","glitch_track"])
w=w[~w.glitch_track]
pp=pd.read_parquet(D+"clean/player_play.parquet"); print([c for c in pp.columns if "team" in c.lower()])
tc=[c for c in pp.columns if "team" in c.lower()][0]
tm=pp[["game_id","play_id","nfl_id",tc]].drop_duplicates()
def at(t):
    d=w[(w.t-t).abs()<0.06].groupby(["game_id","play_id","nfl_id"])[["x","y"]].mean(); return d
a0,a1=at(0.0),at(1.0)
d=a0.join(a1,lsuffix="0",rsuffix="1",how="inner").reset_index().merge(tm,on=["game_id","play_id","nfl_id"])
rows=[]
for (g,p,t),s in d.groupby(["game_id","play_id",tc]):
    if len(s)<2: continue
    s=s.sort_values("y0").reset_index(drop=True)
    for i in range(len(s)-1):
        a,b=s.loc[i],s.loc[i+1]
        gap0=b.y0-a.y0; gap1=b.y1-a.y1
        if gap0>3.5 or gap0<0.3: continue  # not adjacent
        rows.append((g,p,a.nfl_id,gap1-gap0)); rows.append((g,p,b.nfl_id,gap1-gap0))
r=pd.DataFrame(rows,columns=["game_id","play_id","nfl_id","dgap"])
print(len(r),r.nfl_id.nunique())
pl=r.groupby("nfl_id").dgap.agg(["mean","size"]).query("size>=30")
# reliability by game halves
gm=r.groupby("nfl_id").game_id.apply(lambda s:sorted(s.unique()))
h1,h2=[],[]
for n,gs in gm.items():
    if n not in pl.index or len(gs)<4: continue
    ga=set(gs[::2]); x=r[r.nfl_id==n]
    h1.append(x[x.game_id.isin(ga)].dgap.mean()); h2.append(x[~x.game_id.isin(ga)].dgap.mean())
rho=stats.spearmanr(h1,h2)[0]; rel=spearman_brown(rho) if rho==rho else np.nan
lk=pd.read_parquet(D+"phase3/link_table.parquet")
j=pl.join(lk[["push_c","poe_shrunk"]],how="inner").dropna()
rp=stats.pearsonr(j.push_c,j["mean"]); rq=stats.pearsonr(j.poe_shrunk,j["mean"])
out={"players_30plus":len(pl),"reliability_halves":round(float(rel),2),"n_split":len(h1),
 "link_wave":{"n":len(j),"r":round(rp[0],2),"p":round(rp[1],3)},"link_poe":{"n":len(j),"r":round(rq[0],2),"p":round(rq[1],3)}}
print(out); json.dump(out,open(f"{TABLES}/M_spacing.json","w"),indent=1)
# team-confound check: within-team correlation
j=j.join(lk[["team"]])
jj=j.copy()
for c in ["mean","poe_shrunk"]: jj[c+"_w"]=jj[c]-jj.groupby("team")[c].transform("mean")
k=jj.groupby("team").filter(lambda s:len(s)>=2)
rw=stats.pearsonr(k["mean_w"],k["poe_shrunk_w"])
tv=jj.groupby("team")["mean"].transform("mean").var()/jj["mean"].var()
out["within_team_link_poe"]={"n":len(k),"r":round(rw[0],2),"p":round(rw[1],3)}
out["team_share_of_gap_variance"]=round(float(tv),2)
print(out); json.dump(out,open(f"{TABLES}/M_spacing.json","w"),indent=1)
