import sys
sys.path.insert(0, "/opt/pointwise-env/site-packages")
import numpy as np
from PIL import Image
from scipy import ndimage
import json

d = '/workspace/data/quartz-inputs/'


def half_to_full(half):
    return np.repeat(np.repeat(~half, 2, axis=0), 2, axis=1)


def circle_fit(mask):
    """Largest inscribed circle + boundary radius statistics around bbox centre."""
    padded = np.pad(mask, 1, mode='constant', constant_values=False)
    dist = ndimage.distance_transform_edt(padded)[1:-1, 1:-1]
    ri, ci = np.unravel_index(np.argmax(dist), dist.shape)
    rmax = float(dist[ri, ci])
    ys, xs = np.nonzero(mask)
    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    # radii to boundary along 360 rays from bbox centre and from max-circle centre
    def radial_profile(cx, cy):
        ang = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        rs = []
        h, w = mask.shape
        for a in ang:
            dx, dy = np.cos(a), np.sin(a)
            # march
            r = 0.0
            step = 4.0
            x, y = cx, cy
            while 0 <= int(round(x)) < w and 0 <= int(round(y)) < h and mask[int(round(y)), int(round(x))]:
                r += step
                x, y = cx + dx * r, cy + dy * r
            rs.append(r)
        rs = np.array(rs)
        return ang, rs
    a1, r1 = radial_profile(bcx, bcy)
    a2, r2 = radial_profile(ci, ri)
    return dict(
        max_circle=[int(ci), int(ri), rmax],
        bbox=[int(bx0), int(by0), int(bx1), int(by1)],
        bbox_center=[float(bcx), float(bcy)],
        bbox_center_radius_median=float(np.median(r1)),
        bbox_center_radius_p05=float(np.percentile(r1, 5)),
        bbox_center_radius_min=float(r1.min()),
        maxcenter_radius_median=float(np.median(r2)),
        maxcenter_radius_p05=float(np.percentile(r2, 5)),
    )


# ---- 5x: expand back to published TIFF 4377x3862 ----
half5 = np.array(Image.open(d + 'angle-domain-5x.png'))
full5 = half_to_full(half5)
full5 = full5[:, :4377]  # half-res 2189*2 = 4378 -> published width 4377
print("5x mask scaled size (full published TIFF scale):", full5.shape)
# The half-res background mask covers the published TIFF; delivered crop (592,594,3192,2674)
# is a sub-window. Inspect support bbox on the full scale first.
ys5, xs5 = np.nonzero(full5)
print("5x support bbox on full TIFF scale: x", xs5.min(), xs5.max(), " y", ys5.min(), ys5.max())
pad5 = full5
fit5 = circle_fit(pad5)
print("5x full-TIFF circle fit:")
for k, v in fit5.items():
    print("  ", k, v)

# circle in delivered crop coords (subtract crop origin); clipping by crop frame
cx, cy, r = fit5['max_circle']
print(f"5x stage circle (TIFF coords): center=({cx},{cy}) r={r:.2f} diameter_um={2*r*0.97:.1f}")
print(f"  in delivered-crop coords: center=({cx-592},{cy-594})")
print(f"  circle bounds TIFF x:{cx-r:.1f}..{cx+r:.1f} y:{cy-r:.1f}..{cy+r:.1f}")
print(f"  crop frame TIFF x:592..3784 y:594..3268")

# ---- 10x: full frame 3302x3301 ----
half10 = np.array(Image.open(d + 'angle-domain-10x.png'))
full10 = half_to_full(half10)
out10 = np.zeros((3301, 3302), dtype=bool)
h = min(3301, full10.shape[0]); w = min(3302, full10.shape[1])
out10[:h, :w] = full10[:h, :w]
fit10 = circle_fit(out10)
print()
print("10x full-frame circle fit:")
for k, v in fit10.items():
    print("  ", k, v)
cx10, cy10, r10 = fit10['max_circle']
print(f"10x stage circle: center=({cx10},{cy10}) r={r10:.2f} diameter_um={2*r10*0.49:.1f}")

json.dump({'fit5_tiff': fit5, 'fit10': fit10}, open('/workspace/analysis/out/circle_fits.json', 'w'), indent=1)
np.save('/workspace/analysis/out/support5_tiff.npy', pad5)
np.save('/workspace/analysis/out/support10_full.npy', out10)
