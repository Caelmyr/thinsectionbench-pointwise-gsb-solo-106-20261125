import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
sys.path.insert(0, "/workspace")
import json, csv, io, os
from thinbench.storage import StudyStore
from petro.domain import mineral_point, id_value

DATA = '/workspace/data/quartz-inputs/'
OUT = '/workspace/analysis/thinbench-data'
os.makedirs('/workspace/analysis/deliver', exist_ok=True)

store = StudyStore(OUT)
store.initialize()

primary = open(DATA + 'visible-10x.png', 'rb').read()
ppl = open(DATA + 'check-ppl-10x.png', 'rb').read()

metadata = {
    "title": "384D22 剪切带石英取向复查 10x 单视场角扫",
    "specimen": "384D22",
    "notes": (
        "本轮只做一个视场完整角扫：36 台角×5 照明=180 曝光，选用 10x（原格 0.49um，加聚光镜）。"
        "实际全角共同视场按支持罩最大内切圆：台心约(1677,1641)、半径1003.6px≈492um（直径≈984um）；"
        "视域取该圆外接方(673,637)2008x2008，仅圆内104粒享36角全支持，外接方角不享全角支持。"
        "圆内104候选：95石英型暗青(石英证)、8暗青待核(石英/钠长石PCA码不可分)、1不透明(氧化物)。"
        "投影(u,v)与两个相容无向倾向(w±)见随件 tenx-circle-projections.csv；EBSD倾向结论本轮不预写，回件按15度核。"
        "5x仅可查看不得代本轮写结果；延伸点M1(3060,1316)在5x全角圆外无原位支持，M2(1585,2294)在5x圆内。"
    ),
}
study_id = store.create(metadata, primary, "visible-10x.png")
rev = 1
# attach PPL crosscheck (same FoV, same size)
store.attach(study_id, rev, {"kind": "crosscheck", "name": "同视场单偏最大值 PPL"}, ppl)
rev += 1

# set field = bounding square of the supported circle (angle 0), and scale 0.49 um/px
field_spec = {"x": 673.0, "y": 637.0, "width": 2008.0, "height": 2008.0, "angle": 0.0}
store.update_state(study_id, {"revision": rev, "kind": "field", "value": field_spec})
rev += 1
# 1000 px line = 490 um (placed fully inside the field)
scale_spec = {"line": {"start": {"x": 800.0, "y": 2400.0}, "end": {"x": 1800.0, "y": 2400.0}},
              "length_um": 490.0}
store.update_state(study_id, {"revision": rev, "kind": "scale", "value": scale_spec})
rev += 1

# load 104 in-circle records
recs = json.load(open('/workspace/analysis/out/tenx_circle_records.json'))
assert len(recs) == 104

def note_for(t):
    if t['mineral'] == 'quartz':
        base = "石英证：同处XFM暗青+光学候选"
    elif t['mineral'] == 'opaque':
        return "不透明(氧化物)：XFM黄绿，非石英，排除"
    else:
        base = "待核：暗青石英/钠长石不可分，留未分"
    g = f"；EBSD同粒 g{t['ebsd_grain']}" if t['ebsd_grain'] else ""
    return base + g

# add points one at a time (validation + revision increments)
for t in recs:
    payload = {"mineral": t['mineral'], "note": note_for(t),
               "x": float(t['x']), "y": float(t['y'])}
    store.update_state(study_id, {"revision": rev, "kind": "point", "value": payload})
    rev += 1

doc = store.study(study_id)
print("study_id:", study_id, "final revision:", doc['revision'])
print("points:", len(doc['state']['points']), "assets:", [(a['kind'], a['name']) for a in doc['assets']])
print("field:", doc['state']['field'])
print("scale um_per_px:", doc['state']['scale']['um_per_px'])

# write companion projection CSV (full 3D unoriented axes, both plunges)
with open('/workspace/analysis/deliver/tenx-circle-projections.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(["x_source","y_source","u","v","w_abs",
                "axis_plus_x","axis_plus_y","axis_plus_z",
                "axis_minus_x","axis_minus_y","axis_minus_z",
                "radius_from_stage_centre_px","chemistry_verdict","mineral_class","ebsd_grain"])
    for t in recs:
        w.writerow([t['x'],t['y'],t['u'],t['v'],round(t['w'],6),
                    *t['axis_plus'],*t['axis_minus'],round(t['r'],2),
                    t['chem'],t['mineral'],t['ebsd_grain'] or ""])
print("companion CSV written")
json.dump({"study_id": study_id, "data_dir": OUT}, open('/workspace/analysis/out/study_ref.json','w'))
