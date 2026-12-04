import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
sys.path.insert(0, "/workspace")
import json, csv, math, zipfile, os
from thinbench.storage import StudyStore

ref = json.load(open('/workspace/analysis/out/study_ref.json'))
store = StudyStore(ref['data_dir'])
doc = store.study(ref['study_id'])
recs = json.load(open('/workspace/analysis/out/tenx_circle_records.json'))

checks = []
def ck(name, cond): checks.append((name, bool(cond)))

ck("study points == 104", len(doc['state']['points']) == 104)
ck("csv records == 104", len(recs) == 104)
ck("field circle-bounding square", doc['state']['field'] ==
   {'x':673.0,'y':637.0,'width':2008.0,'height':2008.0,'angle':0.0})
ck("scale 0.49", abs(doc['state']['scale']['um_per_px']-0.49) < 1e-9)
# every point inside the full-angle circle
cx,cy,r = 1677.0,1641.0,1003.58
ck("all 104 points inside circle",
   all(math.hypot(p['x']-cx,p['y']-cy) <= r for p in doc['state']['points']))
# every record carries both 3D unoriented axes, unit length
import numpy as np
ok_axes = all(abs(np.linalg.norm(t['axis_plus'])-1) < 1e-3 and
              abs(np.linalg.norm(t['axis_minus'])-1) < 1e-3 and
              abs(t['axis_plus'][2] - (-t['axis_minus'][2])) < 1e-3 and
              abs(t['axis_plus'][0]-t['axis_minus'][0]) < 1e-3 for t in recs)
ck("both plunges present & unit & shared (u,v)", ok_axes)
# EBSD 8 grains present
g = sorted(t['ebsd_grain'] for t in recs if t['ebsd_grain'])
ck("8 EBSD same-grain links", g == ['210','230','234','268','369','407','446','74'])
# classes
from collections import Counter
cc = Counter(p['mineral'] for p in doc['state']['points'])
ck("95 quartz/8 undetermined/1 other", cc==Counter({'quartz':95,'undetermined':8,'other':1}))
# zip valid and contains required entries
zp = '/workspace/analysis/deliver/384D22-10x-observation.zip'
with zipfile.ZipFile(zp) as z:
    names = z.namelist()
ck("zip has observation.json", 'observation.json' in names)
ck("zip has 2 images", sum(n.startswith('images/') for n in names) == 2)
ck("zip has companion csv", 'readouts/tenx-circle-projections.csv' in names)
for f in ['384D22-10x-observation.zip','384D22-10x-circle-qc.png','tenx-circle-projections.csv']:
    ck(f"deliverable {f} exists", os.path.exists('/workspace/analysis/deliver/'+f))
# work card extended
wc = open('/workspace/data/quartz-inputs/石英取向工卡.md').read()
ck("work card has machine section", '本机可上机安排与原位核验' in wc)
ck("work card keeps no pre-written EBSD verdict (no 确认倾向 on a grain)", '确认倾向】' not in wc)

for n, ok in checks:
    print(("PASS" if ok else "FAIL"), n)
print("\nALL PASS" if all(o for _,o in checks) else "\nSOME FAILED")
