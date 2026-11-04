"""Idea 2 deck figures (run from idea2/ after 02_poe_combine_link). Writes figures/idea2_deck_*.png."""
import pandas as pd, numpy as np, matplotlib.pyplot as plt, statsmodels.formula.api as smf, warnings
from scipy import stats
warnings.filterwarnings('ignore')
import sys; sys.path.insert(0,'..')
from shared.reliability import split_half
D='../data/processed/'
FIG='../figures/'
INK,CR,BL,MU,RULE='#0E1825','#990000','#006298','#75838F','#E2E7E9'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.edgecolor':MU,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,
  'axes.spines.top':False,'axes.spines.right':False,'font.size':12,'axes.titlesize':14,'axes.titleweight':'bold','axes.titlecolor':INK,'axes.titlelocation':'left'})
KEYS=['game_id','play_id','nfl_id']
f=pd.read_parquet(D+'clean/ol_passset_features.parquet')
pp=pd.read_parquet(D+'clean/player_play.parquet',columns=KEYS+['time_to_pressure_allowed'])
f=f.merge(pp,on=KEYS,how='left'); f=f[~(f.time_to_pressure_allowed<=1.5)].copy()
f['y']=f.pressure_allowed.astype(int); f['rush']=f.pass_rushers_encountered.clip(upper=2).astype(int).astype(str)
fit=smf.logit('y ~ dropback_duration + rush + nfl_position + combine_weight',f).fit(disp=0)
f['oe']=f.y-fit.predict(f)
n=f.groupby('nfl_id').size(); k=f[f.nfl_id.isin(n[n>=100].index)]
poe=k.groupby('nfl_id').agg(rate=('y','mean'),poe=('oe','mean'),pos=('nfl_position','first'),snaps=('y','size'))
print(len(k),len(poe))

# ---- A: situation drives pressure
g=k[k.rush!='0'].copy()
g['db']=pd.cut(g.dropback_duration,[0,2,2.5,3,3.5,4,5,10],labels=['<2','2–2.5','2.5–3','3–3.5','3.5–4','4–5','5+'])
t=g.groupby(['rush','db']).y.agg(['mean','size']).reset_index()
fig,ax=plt.subplots(figsize=(8.2,5.2))
for r,c,lab in [('1',INK,'faced 1 rusher'),('2',CR,'faced 2+ rushers (double duty)')]:
    q=t[(t.rush==r)&(t['size']>=40)]
    ax.plot(q.db.astype(str),q['mean']*100,'-o',color=c,lw=3,ms=8,label=lab)
ax.set_ylabel('pressure allowed (% of snaps)'); ax.set_xlabel('time the QB held the ball (s)')
ax.yaxis.grid(True,color=RULE); ax.set_axisbelow(True)
ax.legend(frameon=False,loc='upper left',fontsize=13)
lo=t[(t.rush=='1')].iloc[0]['mean']*100; hi=t[(t.rush=='1')&(t['size']>=40)].iloc[-1]['mean']*100
ax.set_title('Pressure tracks the situation: QB clock and double duty')
fig.tight_layout(); fig.savefig(FIG+'idea2_deck_situation.png',dpi=220); plt.close()
print(t)

# ---- B: raw vs POE scatter + reliability
rel=split_half(k,'nfl_id',['y','oe'])
fig,(a1,a2)=plt.subplots(1,2,figsize=(12.3,5),gridspec_kw={'width_ratios':[2.3,1]})
for p,c in [('T',INK),('G',CR),('C',BL)]:
    q=poe[poe.pos==p]; a1.scatter(q.rate*100,q.poe*100,s=40+q.snaps/25,color=c,alpha=.85,edgecolor='white',label={'T':'Tackle','G':'Guard','C':'Center'}[p]+f' ({len(q)})')
a1.axhline(0,color=MU,lw=1); a1.axvline(k.y.mean()*100,color=MU,lw=1,ls=':')
a1.set_xlabel('raw pressure rate (%)'); a1.set_ylabel('pressure over expected (pct pts)')
a1.legend(frameon=False,fontsize=11,loc='upper left'); a1.set_title('Raw rate vs what his situations predicted')
rr=np.corrcoef(poe.rate,poe.poe)[0,1]
a1.text(0.98,0.04,f'r = {rr:.2f} between the two\npoint size = snaps',transform=a1.transAxes,ha='right',color=MU,fontsize=10)
b=a2.bar(['Raw rate','POE'],[rel['y'],rel['oe']],color=[MU,CR],width=.6)
a2.axhline(.6,color=INK,ls='--',lw=1); a2.text(-.45,.62,'gate 0.60',ha='left',fontsize=10,color=INK)
for bb,v in zip(b,[rel['y'],rel['oe']]): a2.text(bb.get_x()+bb.get_width()/2,v+.02,f'{v:.2f}',ha='center',fontsize=13,fontweight='bold')
a2.set_ylim(0,1); a2.set_title('Split-half reliability'); a2.set_yticks([])
a2.spines['left'].set_visible(False)
fig.tight_layout(); fig.savefig(FIG+'idea2_deck_poe.png',dpi=220); plt.close()
print(rel, rr)

# ---- C: forest with raw hollow + wave scatter
res=pd.read_csv(D+'idea2/poe_link_results.csv')
L=pd.read_parquet(D+'idea2/poe_combine_link.parquet')
res['r_raw']=[stats.pearsonr(*L[[f+'_z','pressure_rate']].dropna().T.values)[0] for f in res.feature]
LABEL={'forty_peak_speed':'40: peak speed','forty_peak_accel':'40: peak accel','drop_peak_speed':'Drop drill: peak speed','mirror_peak_speed':'Mirror: peak speed','mirror_peak_accel':'Mirror: peak accel','mirror_peak_decel':'Mirror: peak decel','mirror_mean_speed_6s':'Mirror: mean speed','wave_peak_speed':'Wave: peak speed','wave_peak_accel':'Wave: peak accel','wave_peak_decel':'Wave: peak decel','wave_mean_speed_6s':'Wave: mean speed'}
s=res.sort_values('r',ascending=False).reset_index(drop=True)
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5.6),gridspec_kw={'width_ratios':[1.25,1]})
for i,row in s.iterrows():
    c=CR if row.p_holm<.05 else '#A9B2BA'
    a1.plot([row.ci_lo,row.ci_hi],[i,i],color=c,lw=3 if row.p_holm<.05 else 2,solid_capstyle='round')
    a1.plot(row.r,i,'o',color=c,ms=9)
    a1.plot(row.r_raw,i,'o',mfc='white',mec=MU,ms=7,mew=1.5)
a1.axvline(0,color=INK,lw=1)
a1.set_yticks(range(len(s)),[LABEL[x] for x in s.feature]); a1.set_xlabel('correlation with pressure over expected')
a1.set_title('11 Combine features, 95% compatibility intervals')
a1.plot([],[],'o',color='#A9B2BA',label='vs POE'); a1.plot([],[],'o',mfc='white',mec=MU,label='vs raw rate (baseline)')
a1.legend(frameon=False,fontsize=10,loc='lower left')
w=s[s.feature=='wave_peak_accel'].iloc[0]
a1.annotate(f'r = {w.r:.2f}  [{w.ci_lo:.2f}, {w.ci_hi:.2f}]\nHolm p = {w.p_holm:.3f}',(w.r,s.index[s.feature=='wave_peak_accel'][0]),xytext=(0.06,s.index[s.feature=="wave_peak_accel"][0]-1.2),fontsize=11,color=CR,fontweight='bold',arrowprops=dict(arrowstyle='-',color=CR))
x=L.wave_peak_accel_z; yv=L.poe*100; ok=x.notna()
for p,c in [('T',INK),('G',CR),('C',BL)]:
    m=ok&(L.nfl_position==p); a2.scatter(x[m],yv[m],s=55,color=c,alpha=.85,edgecolor='white',label={'T':'Tackle','G':'Guard','C':'Center'}[p])
bb=np.polyfit(x[ok],yv[ok],1); xs=np.linspace(x.min(),x.max(),50); a2.plot(xs,np.polyval(bb,xs),color=INK,lw=2.5)
a2.axhline(0,color=MU,lw=1)
a2.set_xlabel('wave drill peak accel vs position avg (yd/s²)'); a2.set_ylabel('pressure over expected (pct pts)')
a2.set_title('The survivor: wave drill explosiveness'); a2.legend(frameon=False,fontsize=10,loc='upper right')
fig.tight_layout(); fig.savefig(FIG+'idea2_deck_finding.png',dpi=220); plt.close()
