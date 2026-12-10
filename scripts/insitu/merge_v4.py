# Put the edited table and chairs back into the ORIGINAL in-situ photograph.
# The Nano Banana edit keeps the framing but re-renders the whole frame: it adds a lavender cast, lowers contrast and redraws
# details such as the canal facades. So only the region that really changed (table, moved chairs, their shadows) is taken from the edit:
#   1. resize the edit to the original's size and check the alignment (phase correlation, reported);
#   2. colour-match the edit to the original with a 3x3 + offset fit on the pixels that did not change (robust, iterated);
#   3. changed = |matched edit - original| above a threshold, cleaned up and feathered; composite into the original.
# usage: python3 merge_v4.py <original.jpg> <edit.png> <out.jpg> [mask preview.jpg]
import sys, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
src, edt, out = sys.argv[1:4]; prev = sys.argv[4] if len(sys.argv) > 4 else None

O = Image.open(src).convert('RGB'); W, H = O.size
E = Image.open(edt).convert('RGB').resize((W, H), Image.LANCZOS)
o = np.asarray(O, np.float32) / 255; e = np.asarray(E, np.float32) / 255

# alignment check on a small grey version
def g(a, s=4): return np.asarray(Image.fromarray((a.mean(2) * 255).astype(np.uint8)).resize((W // s, H // s)), np.float32)
A, B = g(o), g(e); F = np.fft.fft2(A - A.mean()) * np.conj(np.fft.fft2(B - B.mean()))
r = np.abs(np.fft.ifft2(F / (np.abs(F) + 1e-6))); dy, dx = np.unravel_index(r.argmax(), r.shape)
dy = dy - r.shape[0] if dy > r.shape[0] // 2 else dy; dx = dx - r.shape[1] if dx > r.shape[1] // 2 else dx
print(f'shift (px at full size): dx={dx*4} dy={dy*4}')

# colour match: fit o ~ [e, 1] @ M on unchanged pixels, iterating the inlier set
X = np.concatenate([e.reshape(-1, 3), np.ones((W * H, 1), np.float32)], 1); Y = o.reshape(-1, 3)
idx = np.random.default_rng(0).choice(W * H, 400000, replace=False); keep = np.ones(len(idx), bool)
for _ in range(4):
    M, *_ = np.linalg.lstsq(X[idx][keep], Y[idx][keep], rcond=None)
    res = np.abs(X[idx] @ M - Y[idx]).max(1); keep = res < max(0.03, np.percentile(res, 70))
em = np.clip((X @ M).reshape(H, W, 3), 0, 1)

# changed region: big connected changes only (table, moved chairs, their shadows); the speckle of re-rendered texture
# elsewhere (cars, brick, facades) stays original
from collections import deque
d = np.abs(em - o).max(2)
sm = 8; h, w = H // sm, W // sm
ds = np.asarray(Image.fromarray((np.clip(d * 4, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BOX), np.float32) / 255
def morph(a, s, op): return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(s) if op == 'max' else ImageFilter.MinFilter(s))) > 127
strong = morph(morph(ds > 0.3, 3, 'min'), 3, 'max')
lab = np.zeros((h, w), np.int32); keep = np.zeros((h, w), bool); n = 0
for y0, x0 in zip(*np.where(strong)):
    if lab[y0, x0]: continue
    n += 1; q = deque([(y0, x0)]); lab[y0, x0] = n; pts = []
    while q:
        y, x = q.popleft(); pts.append((y, x))
        for yy, xx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= yy < h and 0 <= xx < w and strong[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; q.append((yy, xx))
    if len(pts) > 0.0015 * h * w:
        ys, xs = zip(*pts); keep[list(ys), list(xs)] = True
grow = (ds > 0.12) & morph(keep, 15, 'max')                # take the whole object once part of it changed
m = morph(morph(keep | grow, 9, 'max'), 9, 'min')           # fill holes
m = morph(m, 5, 'max')                                      # margin for edges and soft shadows
a = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(sm * 1.5)), np.float32)[..., None] / 255
res = o * (1 - a) + em * a
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(out, quality=93)
print(f'changed area: {m.mean()*100:.1f}% of the frame, {int(keep.any())} kept')
if prev:
    p = (o * 0.45 + np.array([1, 0, 0], np.float32) * a * 0.55 + o * (1 - a) * 0.55)
    Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8)).resize((W // 3, H // 3)).save(prev, quality=85)
