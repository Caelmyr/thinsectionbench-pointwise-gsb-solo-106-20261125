import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import csv, math

d = '/workspace/data/quartz-inputs/'

def load_csv(name):
    with open(d + name, newline='') as f:
        return list(csv.DictReader(f))

# --- EBSD reference: normalize (x,y,z) ---
ebsd = {}
for r in load_csv('reference-ebsd.csv'):
    gid = r['ID']
    v = np.array([float(r['x']), float(r['y']), float(r['z'])])
    n = np.linalg.norm(v)
    ebsd[gid] = dict(axis=v / n, raw=v, norm=n,
                     grainSize=int(r['grainSize']),
                     theta=float(r['theta']), rho=float(r['rho']))
print("EBSD raw vector norms (expect constant scale):",
      sorted({round(v['norm'], 4) for v in ebsd.values()}))

# --- optical candidate lookup by centroid (match to grain-link positions) ---
def opt_index(fn):
    rows = load_csv(fn)
    return [(float(r['x_source']), float(r['y_source']), float(r['u']), float(r['v'])) for r in rows]

opt = {'5': opt_index('candidates-5x.csv'), '10': opt_index('candidates-10x.csv')}

def nearest(mag, x, y):
    best, bd = None, 1e18
    for ox, oy, u, v in opt[mag]:
        dd = math.hypot(ox - x, oy - y)
        if dd < bd:
            bd, best = dd, (ox, oy, u, v)
    return best, bd

def axis_angle(a, b):
    return math.degrees(math.acos(np.clip(abs(float(np.dot(a, b))), 0, 1)))

links = load_csv('grain-links.csv')
print(f"\n{'mag':>3} {'gid':>4} {'dpx':>6} {'u2+v2':>6} {'|w|':>6} | convention NOFLIP: ang+  ang-  | FLIPY: ang+  ang-  | EBSDsize")
results = []
for r in links:
    mag, gid = r['magnification'], r['ebsd_grain']
    x, y = float(r['x_optical_original']), float(r['y_optical_original'])
    (ox, oy, u, v), dpx = nearest(mag, x, y)
    s2 = u*u + v*v
    w = math.sqrt(max(0.0, 1 - s2))
    ax_plus = np.array([u, v, w]); ax_plus /= np.linalg.norm(ax_plus)
    ax_minus = np.array([u, v, -w]); ax_minus /= np.linalg.norm(ax_minus)
    e = ebsd[gid]['axis']
    e_flip = np.array([e[0], -e[1], e[2]])
    a_nf = (axis_angle(ax_plus, e), axis_angle(ax_minus, e))
    a_fy = (axis_angle(ax_plus, e_flip), axis_angle(ax_minus, e_flip))
    results.append((mag, gid, dpx, s2, w, a_nf, a_fy, ebsd[gid]['grainSize']))
    print(f"{mag:>3} {gid:>4} {dpx:6.1f} {s2:6.3f} {w:6.3f} | "
          f"({a_nf[0]:5.1f},{a_nf[1]:5.1f}) | ({a_fy[0]:5.1f},{a_fy[1]:5.1f}) | {ebsd[gid]['grainSize']}")

# summarize how many grains have a <=15 compatible plunge under each convention
for conv_idx, conv in [(5, 'noflip'), (6, 'flipy')]:
    cnt15 = 0; cnt_both = 0
    for mag, gid, dpx, s2, w, a_nf, a_fy, gs in results:
        ang = a_nf if conv == 'noflip' else a_fy
        ok = [a for a in ang if a <= 15]
        if ok: cnt15 += 1
        if len(ok) == 2: cnt_both += 1
    print(f"convention {conv}: grains with >=1 compatible plunge (<=15deg): {cnt15}/{len(results)}; both plunges compatible: {cnt_both}")
