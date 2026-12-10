"""Render the manuscript for visual inspection and report basic layout checks."""
import json
import subprocess
import sys
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
OUT = HERE / 'render_check'
OUT.mkdir(exist_ok=True)
subprocess.run(['pdftoppm','-png','-r','120',str(HERE/'main.pdf'),str(OUT/'page')],check=True,capture_output=True)
doc = fitz.open(HERE/'main.pdf')
digits = len(str(len(doc)))
files = [OUT / f'page-{i:0{digits}d}.png' for i in range(1, len(doc)+1)]
assert len(files) == len(doc)
summaries=[]
for i,page in enumerate(doc):
    text = page.get_text()
    summaries.append({'page':i+1,'characters':len(text),'start':text[:160], 'end':text[-170:]})
    assert '\ufffd' not in text, f'replacement character on page {i+1}'
    assert len(text.strip())>30, f'empty page {i+1}'
for start in range(0,len(files),4):
    chunk=files[start:start+4]
    sheet=Image.new('RGB',(1000,1340),'#DDE2E7')
    draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(chunk):
        im=Image.open(p).convert('RGB')
        im.thumbnail((480,630))
        x=(j%2)*500+(500-im.width)//2
        y=(j//2)*670+30
        sheet.paste(im,(x,y))
        draw.text(((j%2)*500+20,(j//2)*670+9),f'Page {start+j+1}',fill='black')
    sheet.save(OUT/f'contact_{start+1:02d}_{start+len(chunk):02d}.png')
(OUT/'PAGE_MAP.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
print(json.dumps({'pages':len(doc),'rendered_pages':len(files),'status':'PASS'},indent=2))
for x in summaries:
    print(x['page'],x['start'].replace('\n',' ')[:100], '| END:',x['end'].replace('\n',' ')[:130])
