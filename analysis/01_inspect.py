import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image

d = '/workspace/data/quartz-inputs/'
for f in ['angle-domain-5x.png', 'angle-domain-10x.png']:
    a = np.array(Image.open(d + f))
    vals, counts = np.unique(a, return_counts=True)
    print(f, a.shape, list(zip(vals.tolist(), counts.tolist())))
