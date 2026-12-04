import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
import csv, json

d = '/workspace/data/quartz-inputs/'
chem10 = np.array(Image.open(d + 'chemistry-10x.png')).astype(np.float32)
chem5 = np.array(Image.open(d + 'chemistry-5x.png')).astype(np.float32)

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

def sample(img, x, y, rad=5):
    x0 = max(0, int(x)-rad); x1 = min(img.shape[1], int(x)+rad+1)
    y0 = max(0, int(y)-rad); y1 = min(img.shape[0], int(y)+rad+1)
    return np.median(img[y0:y1, x0:x1].reshape(-1,3), axis=0)

# what colors are the 5x ambiguous-other?
c5 = json.load(open('/workspace/analysis/out/class_5.json'))
amb = np.array([t['rgb'] for t in c5 if t['cls'] == 'ambiguous-other'])
print("5x ambiguous-other n=", len(amb))
for ch, nm in zip(range(3), 'RGB'):
    print(f"  {nm}: p5={np.percentile(amb[:,ch],5):.0f} med={np.median(amb[:,ch]):.0f} p95={np.percentile(amb[:,ch],95):.0f}")
# show a sample
for t in [t for t in c5 if t['cls']=='ambiguous-other'][:12]:
    print("   ", t['rgb'])

# cross-check linked grains: same physical grain color in 5x vs 10x
print("\n== linked-grain chemistry colors (5x vs 10x) ==")
links = load_csv('grain-links.csv')
for g in ['210','230','234','369','407','446']:
    a = [r for r in links if r['ebsd_grain']==g and r['magnification']=='5'][0]
    b = [r for r in links if r['ebsd_grain']==g and r['magnification']=='10'][0]
    c5v = sample(chem5, float(a['x_optical_original']), float(a['y_optical_original']))
    c10v = sample(chem10, float(b['x_optical_original']), float(b['y_optical_original']))
    print(f"g{g}: 5x={np.round(c5v,1)}  10x={np.round(c10v,1)}")
