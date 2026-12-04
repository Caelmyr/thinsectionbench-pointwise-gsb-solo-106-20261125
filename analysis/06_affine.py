import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import csv, json

d = '/workspace/data/quartz-inputs/'

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

links = load_csv('grain-links.csv')
p5, p10, ids = [], [], []
for g in sorted({r['ebsd_grain'] for r in links}):
    a = [r for r in links if r['ebsd_grain'] == g and r['magnification'] == '5']
    b = [r for r in links if r['ebsd_grain'] == g and r['magnification'] == '10']
    if a and b:
        p5.append((float(a[0]['x_optical_original']), float(a[0]['y_optical_original'])))
        p10.append((float(b[0]['x_optical_original']), float(b[0]['y_optical_original'])))
        ids.append(g)
p5 = np.array(p5); p10 = np.array(p10)
print("common linked grains:", ids)

# affine x10 = A [x5,y5,1]
A5to10, res, rank, sv = np.linalg.lstsq(
    np.column_stack([p5, np.ones(len(p5))]), p10, rcond=None)
pred = np.column_stack([p5, np.ones(len(p5))]) @ A5to10
err = np.hypot(*(pred - p10).T)
print("affine 5x->10x matrix:\n", A5to10)
print("residual px (10x frame):", np.round(err, 2), " max", err.max().round(2))
# linear part only (rotation/scale), check similarity
lin = A5to10[:2]
print("linear part:\n", lin)
print("singular values:", np.linalg.svd(lin, compute_uv=False))
print("det:", np.linalg.det(lin))
# scale factors
sx = np.hypot(lin[0,0], lin[1,0]); sy = np.hypot(lin[0,1], lin[1,1])
print("scale x,y (10x px per 5x px):", sx, sy, " expected ~", 0.97/0.49)
ang = np.degrees(np.arctan2(lin[1,0], lin[0,0]))
print("rotation deg:", ang)

# inverse affine
M = np.column_stack([p5, np.ones(len(p5))])
# build inverse via least squares the other way
A10to5, *_ = np.linalg.lstsq(np.column_stack([p10, np.ones(len(p10))]), p5, rcond=None)
print("\naffine 10x->5x:\n", A10to5)

# map 10x circle centre/bounds into 5x frame
c10 = np.array([[1677.0, 1641.0, 1.0]])
c10_in5 = c10 @ A10to5
print("\n10x stage centre in 5x coords:", c10_in5.round(1))
r10_in5 = 1003.58 / sx
print(f"10x circle radius mapped to 5x: {r10_in5:.1f} px = {r10_in5*0.97:.1f} um")

# map 5x circle centre to 10x
c5_in10 = np.array([[1590.0, 1339.0, 1.0]]) @ A5to10
print("5x stage centre in 10x coords:", c5_in10.round(1))

# EBSD cluster (10x) -> 5x
cl = np.array([[1108.776, 1503.574, 1], [1583.897, 1914.145, 1]]) @ A10to5
print("EBSD cluster mapped to 5x:\n", cl.round(1))
# distance from 5x circle centre
cc = np.array([1590.0, 1339.0])
for q in cl:
    print("  r from 5x centre:", round(np.hypot(*(q[:2]-cc)),1), "inside5:", np.hypot(*(q[:2]-cc)) <= 1049.08)

# extension markers: map to 10x to see where they sit relative to 10x circle
for m in [(3060.052, 1315.784), (1585.212, 2293.588)]:
    q = np.array([[m[0], m[1], 1.0]]) @ A5to10
    rr = np.hypot(q[0,0]-1677, q[0,1]-1641)
    print(f"marker {m} -> 10x ({q[0,0]:.0f},{q[0,1]:.0f}), r10={rr:.0f} inside10circle={rr<=1003.58}")

json.dump({'A5to10': A5to10.tolist(), 'A10to5': A10to5.tolist(),
           'fit_max_err_px': float(err.max()), 'ids': ids},
          open('/workspace/analysis/out/affine.json', 'w'), indent=1)
