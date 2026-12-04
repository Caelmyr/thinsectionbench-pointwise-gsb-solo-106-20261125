import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
from collections import defaultdict

d = '/workspace/data/quartz-inputs/'
chem = np.array(Image.open(d + 'chemistry-10x.png')).astype(np.float32)
print("chem10 shape:", chem.shape)

# parse SPF manually (mineral header then "color count" then count lines of x y ...)
spf = open(d + 'chemistry-control-10x.spf').read().splitlines()
i = 0
n_class = int(spf[i]); i += 1
classes = {}
while i < len(spf):
    name = spf[i].strip(); i += 1
    if not name:
        continue
    header = spf[i].split(); i += 1
    count = int(header[1])
    pts = []
    for _ in range(count):
        parts = spf[i].split(); i += 1
        pts.append((float(parts[0]), float(parts[1])))
    classes[name] = pts

def median_rgb(x, y, rad=4):
    x0 = max(0, int(x) - rad); x1 = min(chem.shape[1], int(x) + rad + 1)
    y0 = max(0, int(y) - rad); y1 = min(chem.shape[0], int(y) + rad + 1)
    patch = chem[y0:y1, x0:x1].reshape(-1, 3)
    return np.median(patch, axis=0)

for name, pts in classes.items():
    rgbs = np.array([median_rgb(x, y) for x, y in pts])
    med = np.median(rgbs, axis=0)
    print(f"{name:12s} n={len(pts):2d}  median RGB=({med[0]:6.1f},{med[1]:6.1f},{med[2]:6.1f})  "
          f"range R[{rgbs[:,0].min():.0f},{rgbs[:,0].max():.0f}] "
          f"G[{rgbs[:,1].min():.0f},{rgbs[:,1].max():.0f}] B[{rgbs[:,2].min():.0f},{rgbs[:,2].max():.0f}]")
