"""Second adjacent metric: candidate list fixed here BEFORE looking at outcomes.
Candidates (all position-centered, then z within Combine class): wave brake (hard stop before the push), mirror brake,
mirror push-off (already shown null), 40 peak speed, 40 peak acceleration. Outcomes: pressure allowed over expected
(primary), raw pressure rate, set peak speed. Evaluation: pooled within-class r with bootstrap CI, class-by-class r, LOCO linear R2.
Sign: brake is negative acceleration, so 'harder stop' = more negative; scores are flipped so higher = better.
The choice of which candidate becomes the named second metric is made after seeing these results and is reported as such.
Run: PYTHONPATH=. python idea2/story/story_pair.py   Writes docs/story_numbers6.json"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"idea2"/"phase3"))
from common import OUT, CLEAN, PQ, SEED  # noqa
rng = np.random.default_rng(SEED)
L = pd.read_parquet(OUT/"link_table.parquet")
W = pd.read_parquet(OUT/"wave_player_scores.parquet"); Mi = pd.read_parquet(OUT/"wave_player_scores_mirror.parquet")
D = L[["poe_shrunk","pressure_rate","position","draft_year"]].copy()
D["wave"]=W.push_c.where(W.n_sub>=2).reindex(D.index); D["wave_brake"]=-W.brake_c.where(W.n_sub>=2).reindex(D.index)
D["mirror"]=Mi.push_c.where(Mi.n_sub>=2).reindex(D.index); D["mirror_brake"]=-Mi.brake_c.where(Mi.n_sub>=2).reindex(D.index)
c=pd.read_parquet(CLEAN/"combine_tracking.parquet")
fo=c[c.drill_name.eq("FORTY_YARD_DASH")&c.entity_type.eq("PLAYER")&~c.glitch_track&c.nfl_id.isin(D.index)]
fe=fo.groupby(["event_id","nfl_id"]).agg(v=("s_sg","max"),a=("a_sg","max")).reset_index().groupby("nfl_id")[["v","a"]].mean()
D["f_speed"]=fe.v.reindex(D.index); D["f_accel"]=fe.a.reindex(D.index)
ft=pd.read_parquet(CLEAN/"ol_passset_features.parquet"); ft=ft[ft.dropback_duration>2]
mv=ft.groupby("nfl_id").agg(sp=("peak_speed","mean"),pos=("nfl_position","first"),n=("pressure_allowed","size")); mv=mv[mv.n>=100]
mv["sp"]=mv.sp-mv.groupby("pos").sp.transform("mean"); D["set_speed"]=mv.sp.reindex(D.index)
D["less_pressure"]=-D.poe_shrunk; D["lower_rate"]=-D.pressure_rate
cands=["wave","wave_brake","mirror","mirror_brake","f_speed","f_accel"]
for m in cands: D[m]=D[m]-D.groupby("position")[m].transform("mean")
Z=D[cands].copy()
for m in cands: Z[m]=D.groupby("draft_year")[m].transform(lambda s:(s-s.mean())/s.std())
Z["pair_mean"]=Z[["wave","wave_brake"]].mean(axis=1,skipna=False)
Z["pair_mean_all"]=Z[["wave","wave_brake"]].mean(axis=1)
def boot(a,b,n=3000):
    d=pd.concat([a,b],axis=1).dropna().values; r0=np.corrcoef(d.T)[0,1]
    bs=[np.corrcoef(d[rng.integers(0,len(d),len(d))].T)[0,1] for _ in range(n)]
    return dict(r=float(r0),lo=float(np.nanpercentile(bs,2.5)),hi=float(np.nanpercentile(bs,97.5)),n=len(d))
cls=sorted(D.draft_year.unique())
def loco(x,y):
    d=pd.concat([x.rename("x"),y.rename("y"),D.draft_year],axis=1).dropna(); pr=pd.Series(np.nan,index=d.index); nm=pr.copy()
    for k in cls:
        tr,te=d[d.draft_year!=k],d[d.draft_year==k]; b=np.polyfit(tr.x,tr.y,1); pr[te.index]=np.polyval(b,te.x); nm[te.index]=tr.y.mean()
    return dict(r2=float(1-((d.y-pr)**2).sum()/((d.y-nm)**2).sum()),r_pred=float(np.corrcoef(pr,d.y)[0,1]))
outs={"less_pressure":"Pressure over expected","lower_rate":"Raw pressure rate","set_speed":"Peak speed in the set"}
R={}
for oc in outs:
    R[oc]={}
    for m in cands+["pair_mean"]:
        R[oc][m]=boot(Z[m],D[oc]); R[oc][m]["loco"]=loco(Z[m],D[oc])
        R[oc][m]["by_class"]={int(k):dict(n=int(((D.draft_year==k)&Z[m].notna()&D[oc].notna()).sum()),
            r=float(pd.concat([Z[m],D[oc]],axis=1)[D.draft_year==k].dropna().corr().iloc[0,1])) for k in cls}
R["wave_vs_brake_r"]=float(Z[["wave","wave_brake"]].dropna().corr().iloc[0,1]); R["wave_vs_mirror_brake_r"]=float(Z[["wave","mirror_brake"]].dropna().corr().iloc[0,1])
R["wave_vs_f_accel_r"]=float(Z[["wave","f_accel"]].dropna().corr().iloc[0,1])
json.dump(R,open(ROOT/"docs"/"story_numbers6.json","w"),indent=1)
for oc in outs:
    print(oc)
    for m in cands+["pair_mean"]:
        d=R[oc][m]; print(f"  {m:13s} n{d['n']:3d} r {d['r']:+.2f} ({d['lo']:+.2f},{d['hi']:+.2f}) loco r2 {d['loco']['r2']:+.2f} rpred {d['loco']['r_pred']:+.2f}  cls",[round(v['r'],2) for v in d['by_class'].values()])
print({k:R[k] for k in R if k.startswith('wave_vs')})

# ---- figure 6: the pair ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import IU_RED, INK, MUTED, RULE
GRAY="#A9B2BA"; FIG=ROOT/"figures"/"story"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":MUTED,"font.size":11})
fig,axs=plt.subplots(1,3,figsize=(13,4.7),gridspec_kw={"width_ratios":[1,1,1.25]})
cm={2023:GRAY,2024:INK,2025:IU_RED}
for ax,(m,ttl,xl) in zip(axs[:2],[("wave","Push score","wave-drill push-off"),("wave_brake","Brake score","wave-drill hard stop")]):
    q=pd.concat([(Z[m]*10+50).rename("s"),D.less_pressure.rename("y"),D.draft_year],axis=1).dropna()
    for k,g in q.groupby("draft_year"): ax.scatter(g.s,g.y*100,s=28,color=cm[k],label=f"{k} class",zorder=3)
    b=np.polyfit(q.s,q.y*100,1); xs=np.linspace(q.s.min(),q.s.max(),40); ax.plot(xs,np.polyval(b,xs),color=IU_RED,lw=2.2)
    ax.axhline(0,color=RULE,lw=1); ax.axvline(50,color=RULE,lw=1); d=R["less_pressure"][m]
    ax.set_title(f"{ttl}: r {d['r']:+.2f} (n {d['n']})",loc="left",fontsize=12,fontweight="bold",color=INK)
    ax.set_xlabel(f"{ttl} (50 = average for position and class)"); 
axs[0].set_ylim(-3,4.3); axs[1].set_ylim(-3,4.3); axs[0].set_ylabel("Pressure avoided vs expected\n(percentage points)"); axs[0].legend(frameon=False,fontsize=8.5,loc="upper left",ncol=3,columnspacing=0.8,handletextpad=0.1)
ax=axs[2]; items=[("wave","Push score (wave push-off)"),("wave_brake","Brake score (wave hard stop)"),("mirror_brake","Mirror drill hard stop"),("mirror","Mirror drill push-off"),("f_speed","40-yard peak speed"),("f_accel","40-yard peak acceleration")]
for i,(m,lb) in enumerate(items):
    d=R["less_pressure"][m]; yy=len(items)-1-i; col=IU_RED if i<2 else MUTED
    ax.plot([d["lo"],d["hi"]],[yy,yy],color=col,lw=2.2); ax.plot(d["r"],yy,"o",color=col,ms=9,zorder=3)
    ax.text(0.8,yy,f"n {d['n']}",ha="right",va="center",color=MUTED,fontsize=8.5)
ax.set_yticks(range(len(items)),[lb for _,lb in items][::-1]); ax.axvline(0,color=INK,lw=1); ax.set_xlim(-0.6,0.8)
ax.set_xlabel("Correlation with pressure avoided"); ax.set_title("Every second metric we tried",loc="left",fontsize=12,fontweight="bold",color=INK)
fig.suptitle("The pair: linemen who push off harder and stop harder in the wave drill allow fewer pressures; other measures do not",x=0.01,ha="left",fontsize=12.5,fontweight="bold",color=INK)
fig.text(0.01,0.005,"Scores are position-centered and z-scored within Combine class. Brake = deceleration into each wave-drill reversal, sign flipped so higher is a harder stop. 95% bootstrap intervals. Source: BDB 2027.",fontsize=7,color=MUTED)
fig.tight_layout(rect=(0,.03,1,.93)); fig.savefig(FIG/"story_fig6_pair.png",dpi=200); plt.close()
