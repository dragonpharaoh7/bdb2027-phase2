import json, zipfile, re, subprocess, sys
from pptx import Presentation
from PIL import Image
B="/root/.claude/skills/synced/1943bf63-1e99-4ed8-ab61-3abd700adc4d_c1375fea-8133-4416-b44e-7a822f9d6ddd/iu-indy-deck-toolbox"
FIG='/home/user/bdb2027-phase2/figures/story/'
spec=json.load(open('spec.json'))
prs=Presentation('deck_raw.pptx')
for sl,sp in zip(prs.slides,spec['slides']):
    if 'img' in sp:
        for sh in list(sl.shapes):
            if sh.has_text_frame and sh.text_frame.text.strip()=='x':
                l,t,w,h=sh.left,sh.top,sh.width,sh.height
                sh._element.getparent().remove(sh._element)
                im=Image.open(FIG+sp['img']); ar=im.width/im.height
                pw,ph=w,int(w/ar)
                if ph>h: ph,pw=h,int(h*ar)
                pic=sl.shapes.add_picture(FIG+sp['img'],l,t,pw,ph)
                pic._element.nvPicPr.cNvPr.set('descr',sp['title'])
cp=prs.core_properties; cp.title='Quick Feet, Fewer Pressures'; cp.author='Logan Johnson'; cp.last_modified_by='Logan Johnson'
prs.save('deck_pic.pptx')
subprocess.run([sys.executable,B+'/scripts/deplaceholder.py','deck_pic.pptx'],check=True)
zin=zipfile.ZipFile('deck_pic.pptx'); seen=set()
with zipfile.ZipFile('deck_final.pptx','w',zipfile.ZIP_DEFLATED) as zo:
    for it in zin.infolist():
        if it.filename in seen: continue
        seen.add(it.filename); d=zin.read(it.filename)
        if it.filename=='docProps/app.xml':
            x=d.decode(); x=re.sub(r'<Slides>\d+</Slides>',f'<Slides>{len(spec["slides"])}</Slides>',x); x=re.sub(r'<Company>.*?</Company>','<Company></Company>',x); d=x.encode()
        zo.writestr(it,d)
