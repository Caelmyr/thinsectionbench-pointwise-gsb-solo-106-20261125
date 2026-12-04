import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
import csv, math, json

d = '/workspace/data/quartz-inputs/'
chem10 = np.array(Image.open(d + 'chemistry-10x.png')).astype(np.float32)
chem5 = np.array(Image.open(d + 'chemistry-5x.png')).astype(np.float32)

# SPF reference medians (from 05)
REF = {
 'K-feldspar': (221.5, 3.5, 93.5),
 'quartz':    (6.0, 61.0, 60.0),
 'oxide':     (146.5, 255.0, 0.0),
 'biotite':   (255.0, 255.0, 0.0),
 'albite':    (10.0, 68.0, 86.0),
 'epidote':   (93.0, 255.0, 255.0),
}

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

def sample(img, x, y, rad=5):
    x0 = max(0, int(x)-rad); x1 = min(img.shape[1], int(x)+rad+1)
    y0 = max(0, int(y)-rad); y1 = min(img.shape[0], int(y)+rad+1)
    return np.median(img[y0:y1, x0:x1].reshape(-1,3), axis=0)

def nearest_ref(rgb):
    return min(REF, key=lambda k: np.linalg.norm(rgb - np.array(REF[k])))

def classify(rgb):
    r_, g_, b_ = rgb
    # strong chromatic classes are unambiguous
    if r_ > 180 and b_ < 140 and g_ < 60:
        return 'K-feldspar'
    if g_ > 200 and b_ < 60 and r_ > 120:
        return 'oxide/biotite'
    if g_ > 200 and b_ > 200:
        return 'epidote'
    # dark cyan family: quartz vs albite ambiguity by blue level
    if r_ < 40 and 40 <= g_ <= 95:
        if b_ >= 78:
            return 'albite-like'
        if b_ <= 72:
            return 'quartz-like'
        return 'ambiguous-dark(quartz/albite/hole)'
    return 'ambiguous-other'

for mag, img, fn in [('10', chem10, 'candidates-10x.csv'), ('5', chem5, 'candidates-5x.csv')]:
    rows = load_csv(fn)
    from collections import Counter
    cnt = Counter()
    detail = []
    for r in rows:
        x, y = float(r['x_source']), float(r['y_source'])
        rgb = sample(img, x, y)
        cls = classify(rgb)
        cnt[cls] += 1
        detail.append((x, y, float(r['u']), float(r['v']), cls, *[round(v,1) for v in rgb]))
    print(f"== {mag}x candidates chemistry classification (n={len(rows)}) ==")
    for k, v in cnt.most_common():
        print(f"  {k:32s} {v}")
    json.dump([dict(x=float(t[0]), y=float(t[1]), u=float(t[2]), v=float(t[3]),
                    cls=t[4], rgb=[float(z) for z in t[5:8]]) for t in detail],
              open(f'/workspace/analysis/out/class_{mag}.json', 'w'))
    print()
