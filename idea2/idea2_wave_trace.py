"""Idea 2 deck figure: one illustrative wave drill rep (picked for a peak 0.2 to 0.4 s after a direction change, mid-drill). Run from idea2/."""
import pandas as pd,numpy as np,matplotlib.pyplot as plt
import sys; sys.path.insert(0,'..')
from shared.reversals import lateral_kinematics,find_reversals
INK,CR,BL,MU,RULE='#0E1825','#990000','#006298','#75838F','#E2E7E9'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'font.size':12,'axes.titlesize':13,'axes.titleweight':'bold','axes.titlelocation':'left','axes.edgecolor':MU})
c=pd.read_parquet('../data/processed/clean/combine_tracking.parquet')
w=c[(c.entity_type=='PLAYER')&(c.drill_name=='FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE')&~c.glitch_track].copy()
w['time']=pd.to_datetime(w.time); w=w.sort_values(['event_id','time'])
w['t']=(w.time-w.groupby('event_id').time.transform('first')).dt.total_seconds().round(1)
best=None
for e,r in w.groupby('event_id'):
    t,s,a=r.t.to_numpy(),r.s_sg.to_numpy(),r.a_sg.to_numpy(); imax=np.argmax(s)
    pre=np.flatnonzero(s[:imax]<2.0); te=t[pre[-1]] if len(pre) else t[imax]; d=t<=te
    vy,ay=lateral_kinematics(r.y.to_numpy()); rv=find_reversals(t[d],vy[d],ay[d])
    i=np.argmax(np.where(d,a,-9))
    if len(rv)>=3 and 5<te<9:
        lag=min(abs(t[i]-x['t_cross']) for x in rv)
        if 0.2<=lag<=0.4 and t[i]<te-2 and t[i]>1.5 and (best is None or len(rv)>best[0]): best=(len(rv),e)
r=w[w.event_id==best[1]]; t,s,a=r.t.to_numpy(),r.s_sg.to_numpy(),r.a_sg.to_numpy(); imax=np.argmax(s)
pre=np.flatnonzero(s[:imax]<2.0); te=t[pre[-1]]; d=t<=te
vy,ay=lateral_kinematics(r.y.to_numpy()); rv=find_reversals(t[d],vy[d],ay[d]); i=np.argmax(np.where(d,a,-9))
y=r.y.to_numpy()-r.y.iloc[0]
fig,(a1,a2)=plt.subplots(2,1,figsize=(5.4,5.2),sharex=True,gridspec_kw={'height_ratios':[1,1.1]})
a1.plot(t,y,color=INK,lw=2.5); a1.set_ylabel('lateral position (yd)')
for x in rv: a1.axvline(x['t_cross'],color=BL,lw=1,ls=':')
a1.axvspan(te,t.max(),color=RULE,alpha=.7); a1.text(te+.15,a1.get_ylim()[0]+.1,'sprint out\n(excluded)',fontsize=9,color=MU,va='bottom')
a1.set_title('One lineman\'s wave drill rep')
a2.plot(t,a,color=CR,lw=2.5); a2.axhline(0,color=MU,lw=.8)
for x in rv: a2.axvline(x['t_cross'],color=BL,lw=1,ls=':')
a2.plot(t[i],a[i],'o',ms=11,mfc='none',mec=CR,mew=2.5)
a2.annotate('peak push-off',(t[i],a[i]),xytext=(t[i]+.4,a[i]+.3),fontsize=10,color=CR,fontweight='bold',va='center')
a2.axvspan(te,t.max(),color=RULE,alpha=.7)
a2.set_ylabel('acceleration (yd/s²)'); a2.set_xlabel('seconds into the drill')
a1.plot([],[],':',color=BL,label='direction change'); a1.legend(frameon=False,fontsize=9,loc='upper left')
fig.tight_layout(); fig.savefig('../figures/idea2_deck_wave_trace.png',dpi=220)
print(best, te, t[i])
