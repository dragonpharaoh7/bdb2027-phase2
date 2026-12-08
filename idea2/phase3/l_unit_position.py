"""R3-G unit level (team means) and position-level (T/G/C) wave-POE links. Exploratory."""
import json, numpy as np, pandas as pd
from scipy import stats
from common import PQ, SEED, TABLES
rng=np.random.default_rng(SEED)
l=pd.read_parquet(PQ if False else "../../data/processed/phase3/link_table.parquet").dropna(subset=["push_c","poe_shrunk"])
out={}
def boot_r(x,y,B=2000,idx=None):
    n=len(x); rs=[]
    for _ in range(B):
        i=rng.integers(0,n,n) if idx is None else idx()
        if np.std(x[i])==0 or np.std(y[i])==0: continue
        rs.append(np.corrcoef(x[i],y[i])[0,1])
    return np.percentile(rs,[2.5,97.5]).round(2).tolist()
# unit: team means, teams with 2+ linemen
g=l.groupby("team").agg(n=("poe_shrunk","size"),poe=("poe_shrunk","mean"),push=("push_c","mean")).query("n>=2")
r,p=stats.pearsonr(g.push,g.poe)
out["team_means"]={"teams":len(g),"r":round(r,2),"p":round(p,3),"ci":boot_r(g.push.values,g.poe.values)}
# position level
for pos,d in l.groupby("position"):
    if len(d)<8: out[pos]={"n":len(d),"note":"too few"}; continue
    r,p=stats.pearsonr(d.push_c,d.poe_shrunk)
    out[pos]={"n":len(d),"r":round(r,2),"p":round(p,3),"ci":boot_r(d.push_c.values,d.poe_shrunk.values)}
# interaction: tackles vs interior
l["tackle"]=(l.position=="T").astype(int)
import statsmodels.formula.api as smf
m=smf.ols("I(poe_shrunk*100) ~ push_c*tackle + weight",l).fit(cov_type="HC3")
out["interaction"]={"coef_push":round(m.params["push_c"],2),"coef_inter":round(m.params["push_c:tackle"],2),"p_inter":round(m.pvalues["push_c:tackle"],3)}
print(json.dumps(out,indent=1)); json.dump(out,open(f"{TABLES}/L_unit_position.json","w"),indent=1)
