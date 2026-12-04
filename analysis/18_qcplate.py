import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np, json, math
from PIL import Image, ImageDraw, ImageFont

d = '/workspace/data/quartz-inputs/'
recs = json.load(open('/workspace/analysis/out/tenx_circle_records.json'))
base = np.array(Image.open(d + 'visible-10x.png').convert('RGB'))
# brighten the dark XPL summary for visibility
img = Image.fromarray(base).convert('RGB')
draw = ImageDraw.Draw(img, 'RGBA')
cx, cy, r = 1677, 1641, 1003.58

# supported full-angle circle
draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(0,255,180,255), width=6)
# bounding-square field
draw.rectangle([673,637,673+2008,637+2008], outline=(255,255,255,200), width=3)
# stage centre
draw.ellipse([cx-8,cy-8,cx+8,cy+8], fill=(255,255,0,255))

col = {'quartz': (90,200,255,230), 'undetermined': (255,170,60,230), 'other': (255,80,80,230)}
for t in recs:
    x, y = t['x'], t['y']
    c = col[t['mineral']]
    rad = 16 if t['ebsd_grain'] else 10
    draw.ellipse([x-rad,y-rad,x+rad,y+rad], outline=c, width=4 if t['ebsd_grain'] else 2)
    if t['ebsd_grain']:
        draw.text((x+18,y-12), f"g{t['ebsd_grain']}", fill=(255,255,120,255))

# legend
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
except Exception:
    font = ImageFont.load_default()
lx, ly = 80, 80
draw.rectangle([lx-20, ly-20, lx+760, ly+200], fill=(0,0,0,170))
items = [("Quartz-evidenced (XFM dark-cyan + optical) n=95", (90,200,255,255)),
         ("Unresolved quartz/albite dark-cyan n=8", (255,170,60,255)),
         ("Opaque oxide, excluded n=1", (255,80,80,255)),
         ("EBSD same-grain (thick ring) n=8; green=full-angle circle r1004px", (0,255,180,255)),
         ("white=observation field (circumscribed sq); yellow=stage centre (1677,1641)", (255,255,0,255))]
for i,(txt,c) in enumerate(items):
    draw.ellipse([lx, ly+i*36, lx+22, ly+i*36+22], outline=c, width=4)
    draw.text((lx+34, ly+i*36-2), txt, fill=(255,255,255,255), font=font)

out = '/workspace/analysis/deliver/384D22-10x-circle-qc.png'
img.save(out)
print("saved", out, img.size)
