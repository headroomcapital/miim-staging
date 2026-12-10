# Exact column width for an in-situ photo: the ORIGINAL column pixels, scaled horizontally about their centre to a measured target width
# (column height / width = RATIO, as on Jochem's render), pasted onto a background plate (the same photo with the columns removed,
# plate_v4.py) that fills the strip the narrower column reveals. The plate is colour-matched to the photo first.
# usage: python3 colscale_v4.py <photo.jpg> <plate.png> <out.jpg> xl,xr,ytop,ybot [xl,xr,ytop,ybot ...]     (env RATIO, default 1.8)
#   xl,xr = column edges (photo px, measure with edges.py), ytop = underside of the top at the column, ybot = lowest point of the foot
import sys, os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, plt, out = sys.argv[1:4]; cols = [tuple(int(v) for v in s.split(',')) for s in sys.argv[4:]]
RATIO = float(os.environ.get('RATIO', 1.8))
O = Image.open(src).convert('RGB'); W, H = O.size
o = np.asarray(O, np.float32) / 255
p = np.asarray(Image.open(plt).convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255

# alignment check
def g(a, s=4): return np.asarray(Image.fromarray((a.mean(2) * 255).astype(np.uint8)).resize((W // s, H // s)), np.float32)
A, B = g(o), g(p); F = np.fft.fft2(A - A.mean()) * np.conj(np.fft.fft2(B - B.mean()))
r = np.abs(np.fft.ifft2(F / (np.abs(F) + 1e-6))); dy, dx = np.unravel_index(r.argmax(), r.shape)
dy = dy - r.shape[0] if dy > r.shape[0] // 2 else dy; dx = dx - r.shape[1] if dx > r.shape[1] // 2 else dx
print(f'plate shift: dx={dx*4} dy={dy*4}')

# colour-match the plate locally: fit on a ring around the columns (not the columns themselves)
ring = np.zeros((H, W), bool); core = np.zeros((H, W), bool)
for xl, xr, yt, yb in cols:
    m = int((xr - xl) * 0.6); ring[max(0, yt - m):min(H, yb + m), max(0, xl - m):min(W, xr + m)] = True
    core[yt - 4:yb + 12, xl - 6:xr + 6] = True
fit = ring & ~core
X = np.concatenate([p[fit], np.ones((fit.sum(), 1), np.float32)], 1); Y = o[fit]
M, *_ = np.linalg.lstsq(X, Y, rcond=None)
pm = np.clip(np.concatenate([p, np.ones((H, W, 1), np.float32)], 2) @ M, 0, 1)

res = o.copy()
def ramp(n, f):  # 0..1 feather of f px at both ends of a run of n px
    t = np.arange(n, dtype=np.float32); return np.clip(np.minimum(t + 0.5, n - t - 0.5) / f, 0, 1)
for xl, xr, yt, yb in cols:
    w, h = xr - xl, yb - yt; nw = int(round(h / RATIO)); xc = (xl + xr) / 2
    print(f'column {xl}-{xr}: h/w {h/w:.2f} -> width {w} -> {nw} ({nw/w*100-100:+.1f}%), h/w {h/nw:.2f}')
    if nw >= w: continue
    y0, y1 = yt - 30, min(H, yb + int(0.02 * h))     # from just above the top's underside to the contact shadow under the foot
    mg = int(os.environ.get("MARGIN", 8)); x0, x1 = xl - mg, xr + mg   # zone that switches to the plate
    # 1. the zone the original column occupied becomes plate (feathered into the photo at the zone's sides and bottom)
    zh, zw = y1 - y0, x1 - x0
    a = ramp(zw, min(6, mg + 1))[None, :] * np.minimum(1, (np.arange(zh)[::-1, None] + 0.5) / 6)
    res[y0:y1, x0:x1] = res[y0:y1, x0:x1] * (1 - a[..., None]) + pm[y0:y1, x0:x1] * a[..., None]
    # 2. paste the original column scaled to the new width, centred
    patch = Image.fromarray((o[y0:y1, xl:xr] * 255 + 0.5).astype(np.uint8)).resize((nw, zh), Image.LANCZOS)
    patch = np.asarray(patch, np.float32) / 255
    nx0 = int(round(xc - nw / 2))
    b = ramp(nw, 1.5)[None, :, None] * np.ones((zh, 1, 1), np.float32)
    top_p = (patch[..., 0:1] - patch[..., 1:2] > 0.08) & (patch[..., 2:3] > patch[..., 1:2])
    b = b * ~top_p                                         # no tabletop pixels from the patch, only metal
    res[y0:y1, nx0:nx0 + nw] = res[y0:y1, nx0:nx0 + nw] * (1 - b) + patch * b
# 3. the tabletop keeps its original pixels (lacquer: R - G > 0.08 and B > G; brass has B < G), near the top's underside only
keep = np.zeros((H, W), bool)
for xl, xr, yt, yb in cols: keep[yt - 30:yt + 40, xl - 10:xr + 10] = True
keep &= (o[..., 0] - o[..., 1] > 0.08) & (o[..., 2] > o[..., 1])
k = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(0.8)), np.float32)[..., None] / 255
res = res * (1 - k) + o * k
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(out, quality=93)
print('wrote', out)
