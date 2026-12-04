import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
sys.path.insert(0, "/workspace")
import json
from thinbench.storage import StudyStore
from thinbench.workbench import Bench
from thinbench.archives import create_archive, verify_package

OUT = '/workspace/analysis/thinbench-data'
ref = json.load(open('/workspace/analysis/out/study_ref.json'))
store = StudyStore(OUT)
bench = Bench(store)
study = store.study(ref['study_id'])

csv_bytes = open('/workspace/analysis/deliver/tenx-circle-projections.csv', 'rb').read()

def extras():
    yield "readouts/tenx-circle-projections.csv", csv_bytes

spool = create_archive(study, store.asset_path, extras)
zip_bytes = spool.read()
zp = '/workspace/analysis/deliver/384D22-10x-observation.zip'
open(zp, 'wb').write(zip_bytes)
print("observation package bytes:", len(zip_bytes), "->", zp)

# round-trip verify through the app's own validator
import io
record, blobs = verify_package(io.BytesIO(zip_bytes))
print("verified package: title=", record.metadata['title'])
print("dimensions:", record.dimensions, "points:", len(record.state['points']),
      "grains:", len(record.state['grains']), "assets:", len(record.assets))
print("asset kinds:", [a.kind for a in record.assets])
from collections import Counter
print("point classes:", Counter(p['mineral'] for p in record.state['points']))
print("field:", record.state['field'])
print("scale:", record.state['scale'])
