"""Post-process the built deck: swap chart placeholders for pictures, set document properties, deplaceholder, repack.
Run from repo root: python3 docs/story_deck/post_build.py deck_raw.pptx deck_final.pptx"""
import json, zipfile, re, subprocess, sys, os
from pptx import Presentation
from PIL import Image
B = "/root/.claude/skills/synced/1943bf63-1e99-4ed8-ab61-3abd700adc4d_c1375fea-8133-4416-b44e-7a822f9d6ddd/iu-indy-deck-toolbox"
FIG = 'figures/story/'; spec = json.load(open('docs/story_deck/deck_spec.json'))
raw, final = sys.argv[1], sys.argv[2]; tmp = final + '.tmp.pptx'
def path(p): return FIG + p if os.path.exists(FIG + p) else FIG + 'deck/' + p
prs = Presentation(raw)
for sl, sp in zip(prs.slides, spec['slides']):
    if 'full' in sp:
        pic = sl.shapes.add_picture(path(sp['full']), 0, 0, prs.slide_width, prs.slide_height); pic._element.nvPicPr.cNvPr.set('descr', sp['title'])
    if 'img' in sp:
        for sh in list(sl.shapes):
            if sh.has_text_frame and sh.text_frame.text.strip() == 'x':
                l, t, w, h = sh.left, sh.top, sh.width, sh.height; sh._element.getparent().remove(sh._element)
                im = Image.open(path(sp['img'])); ar = im.width / im.height; pw, ph = w, int(w / ar)
                if ph > h: ph, pw = h, int(h * ar)
                pic = sl.shapes.add_picture(path(sp['img']), l + (w - pw) // 2, t, pw, ph); pic._element.nvPicPr.cNvPr.set('descr', sp['title'])
cp = prs.core_properties; cp.title = 'Inside the Wave Drill'; cp.author = 'Logan Johnson'; cp.last_modified_by = 'Logan Johnson'
prs.save(tmp); subprocess.run([sys.executable, B + '/scripts/deplaceholder.py', tmp], check=True)
zin = zipfile.ZipFile(tmp); seen = set()
with zipfile.ZipFile(final, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zin.infolist():
        if it.filename in seen: continue
        seen.add(it.filename); d = zin.read(it.filename)
        if it.filename == 'docProps/app.xml':
            x = d.decode(); x = re.sub(r'<Slides>\d+</Slides>', f'<Slides>{len(spec["slides"])}</Slides>', x); x = re.sub(r'<Company>.*?</Company>', '<Company></Company>', x); d = x.encode()
        zo.writestr(it, d)
os.remove(tmp)
