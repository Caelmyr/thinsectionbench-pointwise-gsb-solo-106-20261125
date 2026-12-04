import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
from scipy import ndimage

d = '/workspace/data/quartz-inputs/'


def load_support(name, full_w, full_h):
    half = np.array(Image.open(d + name))
    supported_half = ~half  # dark/False in file => angle scan support
    full = np.repeat(np.repeat(supported_half, 2, axis=0), 2, axis=1)
    out = np.zeros((full_h, full_w), dtype=bool)
    h = min(full_h, full.shape[0])
    w = min(full_w, full.shape[1])
    out[:h, :w] = full[:h, :w]
    return out


def circle_stats(mask, label, um_per_px):
    ys, xs = np.nonzero(mask)
    padded = np.pad(mask, 1, mode='constant', constant_values=False)
    dist = ndimage.distance_transform_edt(padded)[1:-1, 1:-1]
    ri, ci = np.unravel_index(np.argmax(dist), dist.shape)
    r = dist[ri, ci]
    print(f"== {label} ==")
    print(f"full frame: {mask.shape[1]} x {mask.shape[0]}")
    print(f"supported px: {int(mask.sum())}  ({100*mask.sum()/mask.size:.1f}% of frame)")
    print(f"support bbox x: {xs.min()}..{xs.max()}  y: {ys.min()}..{ys.max()}")
    print(f"largest inscribed circle center (x,y): ({ci},{ri})  radius px: {r:.2f}  diameter px: {2*r:.2f}")
    print(f"diameter in um: {2*r*um_per_px:.1f}  (um/px={um_per_px})")
    print(f"circle bounds x: {ci-r:.1f}..{ci+r:.1f}  y: {ri-r:.1f}..{ri+r:.1f}")
    # centroid of support as cross-check of stage centre
    print(f"support centroid (x,y): ({xs.mean():.1f},{ys.mean():.1f})")
    return dict(cx=int(ci), cy=int(ri), r=float(r), um_per_px=um_per_px,
                diameter_um=float(2*r*um_per_px), shape=list(mask.shape),
                bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])


m5 = load_support('angle-domain-5x.png', 3192, 2674)
m10 = load_support('angle-domain-10x.png', 3302, 3301)
s5 = circle_stats(m5, "5x delivered crop", 0.97)
print()
s10 = circle_stats(m10, "10x full frame", 0.49)

np.save('/workspace/analysis/out/support5.npy', m5)
np.save('/workspace/analysis/out/support10.npy', m10)
import json
json.dump({'5x': s5, '10x': s10}, open('/workspace/analysis/out/support_circles.json', 'w'), indent=1)
