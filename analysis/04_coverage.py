import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import csv, json

d = '/workspace/data/quartz-inputs/'

# Practical full-angle-supported circles (largest disks fully inside support)
C5 = dict(cx=1590.0, cy=1339.0, r=1049.08, um=0.97)   # delivered-crop coords
C10 = dict(cx=1677.0, cy=1641.0, r=1003.58, um=0.49)  # full-frame coords

def inside(x, y, c, margin=0.0):
    return np.hypot(x - c['cx'], y - c['cy']) <= c['r'] - margin

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

# ---- extension markers (public 5x crop coords) ----
markers = [(3060.052, 1315.784), (1585.212, 2293.588)]
print("== 5x extension markers vs 5x full-angle circle ==")
for i, (x, y) in enumerate(markers):
    rr = np.hypot(x - C5['cx'], y - C5['cy'])
    print(f"  M{i+1} ({x},{y}): r={rr:.1f} px  inside={inside(x,y,C5)}  r*0.97={rr*0.97:.1f} um")

# ---- EBSD linked grains ----
links = load_csv('grain-links.csv')
print("\n== EBSD-linked grains: in-circle support ==")
for row in links:
    mag = row['magnification']
    g = row['ebsd_grain']
    x, y = float(row['x_optical_original']), float(row['y_optical_original'])
    c = C5 if mag == '5' else C10
    rr = np.hypot(x - c['cx'], y - c['cy'])
    ok = inside(x, y, c)
    # also nearest-margin
    print(f"  {mag}x grain {g}: ({x:.1f},{y:.1f}) r={rr:.1f} inside_full_circle={ok} margin={c['r']-rr:.1f}px")

# ---- candidate coverage ----
for mag, c, fn in [('5', C5, 'candidates-5x.csv'), ('10', C10, 'candidates-10x.csv')]:
    rows = load_csv(fn)
    xs = np.array([float(r['x_source']) for r in rows])
    ys = np.array([float(r['y_source']) for r in rows])
    rr = np.hypot(xs - c['cx'], ys - c['cy'])
    n_in = int((rr <= c['r']).sum())
    print(f"\n== {mag}x candidates: {len(rows)} total, {n_in} inside full-angle circle ==")
    # how many within annuli
    for edge in (0, 50, 100):
        n = int((rr <= c['r'] - edge).sum())
        print(f"   within r-{edge}px margin: {n}")
    # bbox of inside candidates
    m = rr <= c['r']
    if m.any():
        print(f"   inside-candidate bbox x:{xs[m].min():.0f}..{xs[m].max():.0f} y:{ys[m].min():.0f}..{ys[m].max():.0f}")
        # physical span of inside candidates
        print(f"   span um x:{(xs[m].max()-xs[m].min())*c['um']:.0f} y:{(ys[m].max()-ys[m].min())*c['um']:.0f}")

# ---- 10x EBSD cluster span and shear-zone location ----
l10 = [r for r in links if r['magnification'] == '10']
xs = np.array([float(r['x_optical_original']) for r in l10])
ys = np.array([float(r['y_optical_original']) for r in l10])
print("\n10x EBSD-linked cluster bbox: x", xs.min(), xs.max(), " y", ys.min(), ys.max())
print("  span um:", (xs.max()-xs.min())*0.49, (ys.max()-ys.min())*0.49)
l5 = [r for r in links if r['magnification'] == '5']
xs5 = np.array([float(r['x_optical_original']) for r in l5])
ys5 = np.array([float(r['y_optical_original']) for r in l5])
print("5x EBSD-linked cluster bbox: x", xs5.min(), xs5.max(), " y", ys5.min(), ys5.max())
print("  span um:", (xs5.max()-xs5.min())*0.97, (ys5.max()-ys5.min())*0.97)
