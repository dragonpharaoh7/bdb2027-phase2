"""Self-contained HTML viewer: route path plus any number of time-series panels per play,
one layer per smoothing setting, toggled with checkboxes."""
import json
from pathlib import Path

import pandas as pd

TEMPLATE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Break Physics Viewer</title>
<style>
body{font-family:system-ui,sans-serif;margin:16px;background:#fff;color:#222}
select,button{font-size:14px;padding:4px}.row{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}
svg{border:1px solid #ddd;background:#fafafa;max-width:100%}label{margin-right:12px;font-size:13px}
#panels svg{display:block;margin-bottom:6px}
</style></head><body>
<h3>__TITLE__</h3>
<button id="prev">&lt;</button> <select id="p"></select> <button id="next">&gt;</button> <span id="info"></span>
<div id="tog" style="margin-top:6px"></div>
<label style="display:block;margin-top:4px"><input type="checkbox" id="heat"> color path by |normal accel| (first checked smoothed layer; dark red = hardest turning)</label>
<div class="row"><svg id="xy" width="400" height="400"></svg><div id="panels"></div></div>
<p style="font-size:12px;color:#666">Dots = frames (0.1 s). Red dashed = pass forward. Path: green = snap. Hover a chart to mark that moment on the path.</p>
<script>
const D=__DATA__, S=__SERIES__, P=__PANELS__, on=S.map(s=>s.on!==false);
const sel=document.getElementById('p'), tog=document.getElementById('tog'), heat=document.getElementById('heat');
D.forEach((d,i)=>{const o=document.createElement('option');o.value=i;o.text=d.label;sel.add(o)});
S.forEach((s,i)=>{const l=document.createElement('label');l.innerHTML=`<input type="checkbox" ${on[i]?'checked':''}> <span style="color:${s.color}">&#9632;</span> ${s.name}`;
 l.firstChild.onchange=e=>{on[i]=e.target.checked;draw()};tog.appendChild(l)});
heat.onchange=()=>draw();
P.forEach((p,i)=>{const e=document.createElementNS('http://www.w3.org/2000/svg','svg');e.id='pn'+i;e.setAttribute('width',560);e.setAttribute('height',150);document.getElementById('panels').appendChild(e)});
let cur=0, hov=null;
const ok=v=>v!==null&&v!==undefined&&!Number.isNaN(v);
function poly(p,c,w){return `<polyline fill="none" stroke="${c}" stroke-width="${w}" points="${p.join(' ')}"/>`}
function dots(p,c){return p.map(q=>`<circle cx="${q.split(',')[0]}" cy="${q.split(',')[1]}" r="1.7" fill="${c}"/>`).join('')}
function nice(r){const raw=r/4,m=Math.pow(10,Math.floor(Math.log10(raw)));return [1,2,5,10].map(f=>f*m).find(v=>v>=raw)}
function chart(i,d){
 const pn=P[i],id='pn'+i,W=560,H=150,m=36,act=S.filter((s,j)=>on[j]&&s.f[pn.field]);
 const el=document.getElementById(id);
 const vals=act.flatMap(s=>d[s.f[pn.field]]).filter(ok);if(!vals.length){el.innerHTML=`<text x="40" y="20" font-size="11">${pn.label}: no data</text>`;return}
 let lo=Math.min(...vals),hi=Math.max(...vals);if(pn.zero){lo=Math.min(lo,0);hi=Math.max(hi,0)}
 if(pn.clip){lo=Math.max(lo,-pn.clip);hi=Math.min(hi,pn.clip)}
 const pad=(hi-lo)*0.05||1;lo-=pad;hi+=pad;
 const t0=d.t[0],t1=d.t[d.t.length-1],X=t=>m+(t-t0)/(t1-t0)*(W-2*m),Y=v=>H-24-(Math.max(lo,Math.min(hi,v))-lo)/(hi-lo)*(H-38);
 let g='';if(lo<0&&hi>0)g+=`<line x1="${m}" y1="${Y(0)}" x2="${W-m}" y2="${Y(0)}" stroke="#bbb"/>`;
 const st=nice(hi-lo);for(let v=Math.ceil(lo/st)*st;v<=hi;v+=st)g+=`<text x="2" y="${Y(v)+4}" font-size="10">${+v.toFixed(2)}</text>`;
 for(let t=Math.ceil(t0*2)/2;t<=t1;t+=0.5)g+=`<text x="${X(t)-6}" y="${H-6}" font-size="10">${t}</text>`;
 if(ok(d.t_pf))g+=`<line x1="${X(d.t_pf)}" y1="14" x2="${X(d.t_pf)}" y2="${H-24}" stroke="#c00" stroke-dasharray="4"/>`;
 act.forEach(s=>{const a=d[s.f[pn.field]],p=d.t.map((t,k)=>ok(a[k])?`${X(t)},${Y(a[k])}`:null).filter(ok);g+=poly(p,s.color,s.width)+dots(p,s.color)});
 if(hov!==null)g+=`<line x1="${X(d.t[hov])}" y1="14" x2="${X(d.t[hov])}" y2="${H-24}" stroke="#888"/>`;
 g+=`<text x="${m}" y="11" font-size="11">${pn.label}${pn.clip?' (clipped at ±'+pn.clip+')':''}</text>`;
 el.innerHTML=g;
 el.onmousemove=e=>{const r=el.getBoundingClientRect(),t=t0+((e.clientX-r.left)*(W/r.width)-m)/(W-2*m)*(t1-t0);
  let k=0;d.t.forEach((tt,j)=>{if(Math.abs(tt-t)<Math.abs(d.t[k]-t))k=j});if(k!==hov){hov=k;draw()}};
 el.onmouseleave=()=>{hov=null;draw()};
}
function path(d){
 const N=400,Q=18,act=S.filter((s,i)=>on[i]&&s.x);
 const xs=act.flatMap(s=>d[s.x]).filter(ok),ys=act.flatMap(s=>d[s.y]).filter(ok);const el=document.getElementById('xy');if(!xs.length){el.innerHTML='';return}
 const mnx=Math.min(...xs),mny=Math.min(...ys),r=Math.max(Math.max(...xs)-mnx,Math.max(...ys)-mny,1),sc=(N-2*Q)/r;
 const F=(x,y)=>[Q+(x-mnx)*sc,N-Q-(y-mny)*sc];
 let h='';const hs=heat.checked?act.find(s=>!s.raw&&s.f.a_n):null;
 act.forEach(s=>{
  const pts=d[s.x].map((x,k)=>ok(x)&&ok(d[s.y][k])?F(x,d[s.y][k]):null);
  if(s===hs){const an=d[s.f.a_n].map(v=>ok(v)?Math.abs(v):0),mx=Math.max(...an,1);
   for(let k=1;k<pts.length;k++)if(pts[k]&&pts[k-1]){const u=an[k]/mx,c=`rgb(${Math.round(80+175*u)},${Math.round(160*(1-u))},${Math.round(200*(1-u))})`;
    h+=`<line x1="${pts[k-1][0]}" y1="${pts[k-1][1]}" x2="${pts[k][0]}" y2="${pts[k][1]}" stroke="${c}" stroke-width="5" stroke-linecap="round"/>`}}
  else{const p=pts.filter(ok).map(q=>q.join(','));h+=poly(p,s.color,s.width)+dots(p,s.color)}});
 const s0=act[0],k0=d.t.findIndex(t=>t>=0);
 if(k0>=0&&ok(d[s0.x][k0])){const q=F(d[s0.x][k0],d[s0.y][k0]);h+=`<circle cx="${q[0]}" cy="${q[1]}" r="5" fill="green"/>`}
 if(hov!==null)act.forEach(s=>{if(ok(d[s.x][hov])){const q=F(d[s.x][hov],d[s.y][hov]);h+=`<circle cx="${q[0]}" cy="${q[1]}" r="6" fill="none" stroke="${s.color}" stroke-width="2"/>`}});
 h+=`<text x="6" y="13" font-size="11">route path (yards, equal scale)${hov!==null?' | t = '+d.t[hov]+' s':''}</text>`;
 el.innerHTML=h;
}
function draw(){const d=D[cur];path(d);P.forEach((p,i)=>chart(i,d));document.getElementById('info').textContent=d.info}
sel.onchange=e=>{cur=+e.target.value;hov=null;draw()};
document.getElementById('prev').onclick=()=>{cur=(cur-1+D.length)%D.length;sel.value=cur;draw()};
document.getElementById('next').onclick=()=>{cur=(cur+1)%D.length;sel.value=cur;draw()};
draw();
</script></body></html>"""


def write_viewer(df: pd.DataFrame, keys: list[str], series: list[dict], panels: list[dict], out: Path,
                 label_cols: list[str], info_cols: list[str], title: str = "Break physics viewer") -> Path:
    """One entry per play in `df` (column `t` in seconds, column `t_pf`).
    series: [{name, color, width, x, y, f: {field: column}, on, raw}]
    panels: [{field, label, zero, clip}] where field matches a key in each series' f."""
    cols = sorted({s[k] for s in series for k in ("x", "y") if s.get(k)}
                  | {c for s in series for c in s["f"].values()})
    data = []
    for _, r in df.groupby(keys, sort=False):
        d = {"t": r["t"].round(2).tolist(),
             "t_pf": None if pd.isna(r["t_pf"].iloc[0]) else float(r["t_pf"].iloc[0]),
             "label": " | ".join(str(r[c].iloc[0]) for c in label_cols),
             "info": " | ".join(f"{c}: {r[c].iloc[0]}" for c in info_cols)}
        for c in cols:
            d[c] = [None if pd.isna(v) else round(float(v), 3) for v in r[c]]
        data.append(d)
    html = (TEMPLATE.replace("__DATA__", json.dumps(data)).replace("__SERIES__", json.dumps(series))
            .replace("__PANELS__", json.dumps(panels)).replace("__TITLE__", title))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out
