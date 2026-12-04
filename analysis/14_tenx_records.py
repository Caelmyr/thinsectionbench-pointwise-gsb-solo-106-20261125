import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
import csv, json, math

d = '/workspace/data/quartz-inputs/'
C10 = dict(cx=1677.0, cy=1641.0, r=1003.58, um=0.49)
cls = { (round(t['x'],4),round(t['y'],4)): t for t in json.load(open('/workspace/analysis/out/class_final.json'))['10'] }

def load_csv(n):
    with open(d+n, newline='') as f: return list(csv.DictReader(f))

# EBSD link positions in 10x
links = { (round(float(r['x_optical_original']),4), round(float(r['y_optical_original']),4)): r['ebsd_grain']
          for r in load_csv('grain-links.csv') if r['magnification']=='10' }

rows = load_csv('candidates-10x.csv')
recs = []
for r in rows:
    x, y = float(r['x_source']), float(r['y_source'])
    rr = math.hypot(x-C10['cx'], y-C10['cy'])
    if rr > C10['r']:
        continue
    u, v = float(r['u']), float(r['v'])
    w = math.sqrt(max(0.0, 1 - u*u - v*v))
    ap = np.array([u,v,w]); ap/=np.linalg.norm(ap)
    am = np.array([u,v,-w]); am/=np.linalg.norm(am)
    key = (round(x,4), round(y,4))
    chem = cls[key]['cls']
    gid = links.get(key)
    recs.append(dict(x=x,y=y,u=u,v=v,w=w,r=rr,
                     axis_plus=[round(float(z),4) for z in ap],
                     axis_minus=[round(float(z),4) for z in am],
                     chem=chem, ebsd_grain=gid))
print("10x in-circle records:", len(recs))
print("with EBSD same-grain link:", sorted([t['ebsd_grain'] for t in recs if t['ebsd_grain']]))
from collections import Counter
print(Counter(t['chem'] for t in recs))

# mineral palette mapping for workbench points
def mineral(chem):
    if chem == '石英型暗青': return 'quartz'
    if chem == 'oxide/biotite(明黄-绿)': return 'other'
    return 'undetermined'   # 钠长石型暗青(待核) -> 无法判读/待复核

for t in recs:
    t['mineral'] = mineral(t['chem'])
print(Counter(t['mineral'] for t in recs))
json.dump(recs, open('/workspace/analysis/out/tenx_circle_records.json','w'), ensure_ascii=False, indent=1)

# ---- internal EBSD decision preview (NOT written as this-round result) ----
ebsd = {}
for r in load_csv('reference-ebsd.csv'):
    v = np.array([float(r['x']),float(r['y']),float(r['z'])]); v/=np.linalg.norm(v)
    ebsd[r['ID']] = v
def ang(a,b): return math.degrees(math.acos(np.clip(abs(float(np.dot(a,b))),0,1)))
print("\n[内部预览·回件才核] 10x EBSD 15deg 判定 (noflip 约定):")
for t in recs:
    if not t['ebsd_grain']: continue
    e = ebsd[t['ebsd_grain']]
    a1 = ang(np.array(t['axis_plus']), e); a2 = ang(np.array(t['axis_minus']), e)
    ok = [a for a in (a1,a2) if a <= 15]
    verdict = '确认(仅1相容)' if len(ok)==1 else ('退(都超差)' if len(ok)==0 else '待补(两相容)')
    print(f"  g{t['ebsd_grain']:>3} plus={a1:5.1f} minus={a2:5.1f} -> {verdict}")
