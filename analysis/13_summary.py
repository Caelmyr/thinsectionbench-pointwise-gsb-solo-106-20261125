import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import json, math
from collections import Counter

cls = json.load(open('/workspace/analysis/out/class_final.json'))
C5 = dict(cx=1590.0, cy=1339.0, r=1049.08, um=0.97)
C10 = dict(cx=1677.0, cy=1641.0, r=1003.58, um=0.49)

def inside(t, c):
    return math.hypot(t['x']-c['cx'], t['y']-c['cy']) <= c['r']

for mag, c in [('5', C5), ('10', C10)]:
    inn = [t for t in cls[mag] if inside(t, c)]
    cnt = Counter(t['cls'] for t in inn)
    qz = [t for t in inn if t['cls']=='石英型暗青']
    print(f"== {mag}x INSIDE full-angle circle: {len(inn)} candidates ==")
    for k,v in cnt.most_common(): print(f"   {k:28s} {v}")
    # physical field
    print(f"   circle diameter {2*c['r']:.0f} px = {2*c['r']*c['um']:.0f} um")
    print()

# 5x shear-zone trace: diagonal band. From chemistry image the dark band runs
# upper-left (x~0,y~700) to right (x~3192,y~1250). Build a band in 5x crop coords.
# Estimate line through two points (in delivered crop px): (300,760) and (3000,1230)
def band_dist(x, y, p=(300,760), q=(3000,1230)):
    px, py = p; qx, qy = q
    return abs((qy-py)*x-(qx-px)*y+qx*py-qy*px)/math.hypot(qx-px, qy-py)

inn5 = [t for t in cls['5'] if inside(t, C5)]
band5 = [t for t in inn5 if band_dist(t['x'], t['y']) <= 120]
print(f"5x in-circle candidates within 120px(116um) of shear-zone trace: {len(band5)}")
print("  classes:", Counter(t['cls'] for t in band5))

# markers support (recompute, in circle)
for m in [(3060.052,1315.784,'M1'),(1585.212,2293.588,'M2')]:
    rr = math.hypot(m[0]-C5['cx'], m[1]-C5['cy'])
    print(f"{m[2]} r={rr:.0f} inside5circle={rr<=C5['r']} bandDist={band_dist(m[0],m[1]):.0f}")

# EBSD 5x grains class
links = __import__('csv').DictReader(open('/workspace/data/quartz-inputs/grain-links.csv'))
print("\n5x EBSD grains inside circle + chemistry class:")
clsmap = {(round(t['x'],1),round(t['y'],1)): t['cls'] for t in cls['5']}
for r in links:
    if r['magnification']!='5': continue
    x,y=float(r['x_optical_original']),float(r['y_optical_original'])
    key=min(cls['5'], key=lambda t:(t['x']-x)**2+(t['y']-y)**2)
    rr=math.hypot(x-C5['cx'],y-C5['cy'])
    print(f"  g{r['ebsd_grain']:>3} r={rr:5.0f} {key['cls']}")
