import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
import csv, json

d = '/workspace/data/quartz-inputs/'
chem10 = np.array(Image.open(d + 'chemistry-10x.png')).astype(np.float32)
chem5 = np.array(Image.open(d + 'chemistry-5x.png')).astype(np.float32)
cls = json.load(open('/workspace/analysis/out/class_final.json'))

def sample(img, x, y, rad=5):
    x0=max(0,int(x)-rad); x1=min(img.shape[1],int(x)+rad+1)
    y0=max(0,int(y)-rad); y1=min(img.shape[0],int(y)+rad+1)
    return np.median(img[y0:y1,x0:x1].reshape(-1,3),axis=0)

def find_cls(mag, x, y):
    best=min(cls[mag], key=lambda t: (t['x']-x)**2+(t['y']-y)**2)
    return best

links = list(csv.DictReader(open(d+'grain-links.csv')))
print("== EBSD linked grains chemistry verdict at each magnification ==")
for r in links:
    x,y=float(r['x_optical_original']),float(r['y_optical_original'])
    t=find_cls(r['magnification'],x,y)
    print(f"  {r['magnification']}x grain {r['ebsd_grain']:>3}: {t['cls']:18s} rgb={[round(v) for v in t['rgb']]}")

# SPF albite reference points: where do they land relative to candidates, what colors
print("\n== SPF albite control points (10x): colors and nearest candidate verdict ==")
spf = open(d+'chemistry-control-10x.spf').read().splitlines()
i=0; n=int(spf[0]); i+=1
spf_pts={}
while i < len(spf):
    name=spf[i].strip(); i+=1
    if not name: continue
    hdr=spf[i].split(); i+=1   # e.g. "16776960 23"
    cnt=int(hdr[1])
    pts=[]
    for _ in range(cnt):
        p=spf[i].split(); i+=1
        pts.append((float(p[0]),float(p[1])))
    spf_pts[name]=pts
for name in ['albite','quartz']:
    print(f" -- {name} ({len(spf_pts[name])} controls) --")
    for x,y in spf_pts[name]:
        rgb=sample(chem10,x,y)
        near=find_cls('10',x,y)
        dd=((near['x']-x)**2+(near['y']-y)**2)**.5
        print(f"   ctrl({x:.0f},{y:.0f}) rgb={np.round(rgb,0)} nearestCand d={dd:.0f} -> {near['cls']}")
