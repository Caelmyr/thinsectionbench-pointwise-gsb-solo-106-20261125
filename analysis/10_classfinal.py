import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
import csv, json
from collections import Counter

d = '/workspace/data/quartz-inputs/'
chem10 = np.array(Image.open(d + 'chemistry-10x.png')).astype(np.float32)
chem5 = np.array(Image.open(d + 'chemistry-5x.png')).astype(np.float32)

REF = {
 'K-feldspar': (221.5, 3.5, 93.5),
 'quartz':    (6.0, 61.0, 60.0),
 'oxide':     (146.5, 255.0, 0.0),
 'biotite':   (255.0, 255.0, 0.0),
 'albite':    (10.0, 68.0, 86.0),
 'epidote':   (93.0, 255.0, 255.0),
}
REFV = {k: np.array(v, dtype=np.float32) for k, v in REF.items()}

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

def sample(img, x, y, rad=5):
    x0 = max(0, int(x)-rad); x1 = min(img.shape[1], int(x)+rad+1)
    y0 = max(0, int(y)-rad); y1 = min(img.shape[0], int(y)+rad+1)
    return np.median(img[y0:y1, x0:x1].reshape(-1,3), axis=0)

def classify(rgb):
    r_, g_, b_ = rgb
    d_qz = np.linalg.norm(rgb - REFV['quartz'])
    d_ab = np.linalg.norm(rgb - REFV['albite'])
    d_kf = np.linalg.norm(rgb - REFV['K-feldspar'])
    d_ox = min(np.linalg.norm(rgb - REFV['oxide']), np.linalg.norm(rgb - REFV['biotite']))
    d_ep = np.linalg.norm(rgb - REFV['epidote'])
    # unambiguous bright classes
    if g_ > 200 and b_ < 80:
        return 'oxide/biotite(明黄-绿)'
    if g_ > 200 and b_ > 200:
        return 'epidote(青)'
    # feldspar family (magenta/pink, red-dominant with low green)
    if r_ > 120 and g_ < 90 and r_ > b_ * 1.15:
        return 'K-feldspar族(品红/粉)'
    # dark cyan family
    if r_ < 45 and 40 <= g_ <= 95:
        if d_qz <= d_ab:
            return '石英型暗青'
        return '钠长石型暗青(待核)'
    # transitional purple -> feldspar-leaning but not certain
    if r_ >= 45 and g_ < 100 and b_ > r_ * 0.5:
        return '过渡紫/边界(长石-石英未分)'
    return '未分'

out = {}
for mag, img, fn in [('10', chem10, 'candidates-10x.csv'), ('5', chem5, 'candidates-5x.csv')]:
    rows = load_csv(fn)
    cnt = Counter(); recs = []
    for r in rows:
        x, y = float(r['x_source']), float(r['y_source'])
        rgb = sample(img, x, y)
        cls = classify(rgb)
        cnt[cls] += 1
        recs.append(dict(x=x, y=y, u=float(r['u']), v=float(r['v']), cls=cls,
                         rgb=[float(z) for z in rgb]))
    out[mag] = recs
    print(f"== {mag}x (n={len(rows)}) ==")
    for k, v in cnt.most_common():
        print(f"  {k:28s} {v}")
    print()
json.dump(out, open('/workspace/analysis/out/class_final.json', 'w'))

# list the 10x non-quartz-like candidates explicitly (these are the doubt set)
print("== 10x candidates NOT 石英型暗青 (doubt / exclude) ==")
for t in out['10']:
    if t['cls'] != '石英型暗青':
        print(f"  ({t['x']:.0f},{t['y']:.0f}) {t['cls']:28s} rgb={t['rgb']}")
