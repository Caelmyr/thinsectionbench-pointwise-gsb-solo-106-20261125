import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import json, math

cls = json.load(open('/workspace/analysis/out/class_final.json'))
C10 = dict(cx=1677.0, cy=1641.0, r=1003.58, um=0.49)
C5 = dict(cx=1590.0, cy=1339.0, r=1049.08, um=0.97)

def inside(t, c):
    return math.hypot(t['x']-c['cx'], t['y']-c['cy']) <= c['r']

# 10x candidate density on a grid within circle
pts = [t for t in cls['10'] if inside(t, C10)]
xs = np.array([t['x'] for t in pts]); ys = np.array([t['y'] for t in pts])
print(f"10x candidates inside circle: {len(pts)}")
# nearest-neighbour distance as grain-size proxy
def nn_density(records, c, cell=150):
    x0 = c['cx']-c['r']; x1 = c['cx']+c['r']
    y0 = c['cy']-c['r']; y1 = c['cy']+c['r']
    nx = int((x1-x0)/cell); ny = int((y1-y0)/cell)
    grid = np.zeros((ny, nx))
    for t in records:
        i = int((t['x']-x0)/cell); j = int((t['y']-y0)/cell)
        if 0 <= i < nx and 0 <= j < ny:
            grid[j, i] += 1
    return grid, (x0, y0, cell)

grid, origin = nn_density(pts, C10, 150)
x0, y0, cell = origin
print("10x candidate-count per 150px (73.5um) cell; hottest cells = fine-grained zones:")
flat = [(grid[j, i], i, j) for j in range(grid.shape[0]) for i in range(grid.shape[1]) if grid[j, i] > 0]
for cnt, i, j in sorted(flat, reverse=True)[:10]:
    print(f"  cell({i},{j}) center=({x0+(i+.5)*cell:.0f},{y0+(j+.5)*cell:.0f}) count={int(cnt)}")

# nearest neighbour distance per candidate (grain packing proxy)
P = np.column_stack([xs, ys])
from scipy.spatial import cKDTree
tree = cKDTree(P)
d, _ = tree.query(P, k=2)
nn = d[:, 1]
print("\n10x nearest-neighbour spacing px (um):")
for q in (5, 25, 50, 75, 95):
    print(f"  p{q}: {np.percentile(nn,q):.1f} px = {np.percentile(nn,q)*0.49:.1f} um")

# candidates in the upper shear band region (dark band y ~ 700-1050 in 10x, x across)
band = [t for t in pts if 650 <= t['y'] <= 1100]
print(f"\n10x candidates in upper shear band (y 650-1100): {len(band)}")
for t in band[:20]:
    print(f"  ({t['x']:.0f},{t['y']:.0f}) {t['cls']}")
