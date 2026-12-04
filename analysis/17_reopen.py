import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
sys.path.insert(0, "/workspace")
import io, os
from thinbench.storage import StudyStore
from thinbench.archives import verify_package

# fresh store = simulate opening on another machine
fresh = '/workspace/analysis/thinbench-data-reopen'
os.makedirs(fresh, exist_ok=True)
store = StudyStore(fresh)
store.initialize()
zb = open('/workspace/analysis/deliver/384D22-10x-observation.zip','rb').read()
record, blobs = verify_package(io.BytesIO(zb))
new_id = store.import_observation(record, blobs)
doc = store.study(new_id)
print("re-imported study:", new_id)
print("title:", doc['title'], "specimen:", doc['specimen'])
print("points:", len(doc['state']['points']), "assets:", len(doc['assets']))
print("tally quartz/undetermined/other:")
from collections import Counter
print(" ", Counter(p['mineral'] for p in doc['state']['points']))
print("reopen OK; catalog files:", os.listdir(fresh))
