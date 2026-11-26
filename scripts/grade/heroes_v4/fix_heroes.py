# Fix the render flaws Jochem flagged on the wide heroes (26 Nov 2026):
#  A. a dark outline along the underside and end of the top (impossible from above: reads as a drawn line)
#  B. a bright rim plus a near-black line at each column foot (reads as a separate ring); becomes a soft contact shadow
#  C. the columns change lightness exactly at the floor/wall line (reflected horizon); smoothed out
# Masks: top = the yellow version's lacquer (the four colours are pixel-aligned); columns = where the brass and
# aluminium versions differ (also aligned). Works in Lab at full resolution; only the flagged pixels change.
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image
from common import rgb2lab, lab2rgb
Image.MAX_IMAGE_PIXELS = None
SRC = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
C = ['yellow', 'stone', 'cobalt', 'plum']
OBJ = {'i': {'aluminium': 'v2', 'brass': 'v2'}, 'ii': {'aluminium': 'v3', 'brass': 'v2'}}

def box(a, r, axis):
    c = np.cumsum(np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(a.ndim)], mode='edge'), axis=axis, dtype=np.float64)
    hi = np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis); lo = np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)
def blur(a, r):  # ~gaussian: two box passes per axis
    for ax in (0, 1):
        a = box(box(a, r, ax), r, ax)
    return a
def mblur(img, w, r):  # masked blur: average of pixels where w=1
    num = blur(img * w[..., None], r) if img.ndim == 3 else blur(img * w, r)
    den = blur(w.astype(np.float32), r)
    return num / np.maximum(den, 1e-4)[..., None] if img.ndim == 3 else num / np.maximum(den, 1e-4)
def load(n): return rgb2lab(np.asarray(Image.open(f'{SRC}/{n}-wide-v4.png').convert('RGB'), dtype=np.float32) / 255).astype(np.float32)
def name(o, c, m): return f'miim-{o}-{c}-{m}-{OBJ[o][m]}'

ONLY = sys.argv[3:]   # optional: object keys to run, e.g. i
for o in OBJ:
    if ONLY and o not in ONLY: continue
    sa, sb = load(name(o, 'stone', 'aluminium')), load(name(o, 'stone', 'brass'))
    H, W = sa.shape[:2]
    col = blur((np.abs(sa[..., 2] - sb[..., 2]) > 8).astype(np.float32), 3) > 0.5
    del sa, sb
    colin = blur(col.astype(np.float32), 6) > 0.98                       # column interior, away from its outline
    colx = col.any(0)
    for m in OBJ[o]:
        ylab = load(name(o, 'yellow', m))
        top = blur(((ylab[..., 2] > 45) & (ylab[..., 0] > 55)).astype(np.float32), 1) > 0.5
        del ylab
        ring = (blur(top.astype(np.float32), 5) > 0.02) & ~top                 # up to ~10 px outside the top
        outer = (blur(top.astype(np.float32), 12) > 0.002) & ~(blur(top.astype(np.float32), 6) > 0.02)  # just beyond the ring
        ys, xs = np.where(top); ty0, ty1 = ys.min() - 40, ys.max() + 40
        near_col = blur(col.astype(np.float32), 8) > 0.01
        for c in C:
            n = name(o, c, m); L = load(n)
            # A. outline around the top: ring pixels darker than the backdrop just beyond become backdrop
            sl = slice(max(0, ty0), min(H, ty1))
            bg = mblur(L[sl], outer[sl], 10)
            dark = ring[sl] & ~near_col[sl] & (L[sl][..., 0] < bg[..., 0] - 3)
            w = blur(dark.astype(np.float32), 1) * ring[sl]
            L[sl] = L[sl] * (1 - w[..., None]) + bg * w[..., None]
            # B. column feet: per x, the darkest row near the column's bottom is the black line
            for x in np.where(colx)[0]:
                yb = np.where(col[:, x])[0].max()
                y0, y1 = max(0, yb - 20), min(H, yb + 20)
                seg = L[y0:y1, x, 0]; yl = y0 + int(np.argmin(seg))
                if seg.min() > 35: continue
                ref_col = np.median(L[max(0, yl - 26):yl - 12, x, 0])                 # column just above the rim
                fl = L[min(H - 1, yl + 22):min(H, yl + 40), x]
                if len(fl) == 0: continue
                ref_fl = np.median(fl, 0)
                for y in range(max(0, yl - 9), yl - 1):                             # bright rim -> column tone
                    if L[y, x, 0] > ref_col: L[y, x, 0] = ref_col + 0.3 * (L[y, x, 0] - ref_col)
                for y in range(yl - 1, min(H, yl + 22)):                            # black line -> soft contact shadow
                    dy = max(0, y - yl + 1)
                    floor_tgt = ref_fl[0] - 18 * np.exp(-dy / 7.0)
                    if L[y, x, 0] < floor_tgt:
                        L[y, x, 0] = floor_tgt; L[y, x, 1:] = ref_fl[1:]
            # C. reflected horizon on the columns: replace the low-frequency step with a straight blend
            lowL = box(box(np.where(colin, L[..., 0], 0), 45, 0), 45, 0) / np.maximum(box(box(colin.astype(np.float32), 45, 0), 45, 0), 1e-4)
            prof = np.nanmean(np.where(colin, lowL, np.nan), 1)
            ok = ~np.isnan(prof)
            if ok.sum() > 200:
                rows = np.where(ok)[0]; r0, r1 = rows.min() + 120, rows.max() - 200
                g = np.gradient(np.interp(np.arange(H), rows, prof[rows]))
                g[:r0] = 0; g[r1:] = 0
                hz = int(np.argmax(np.abs(g))); D = 160
                a, b = hz - D, hz + D
                t = np.clip((np.arange(H) - a) / (b - a), 0, 1)[:, None]
                target = lowL[a:a + 1] * (1 - t) + lowL[b:b + 1] * t
                off = (target - lowL) * ((np.arange(H) >= a) & (np.arange(H) <= b))[:, None]
                off = blur(np.where(colin, off, 0).astype(np.float32), 6) * colin
                L[..., 0] += off
            Image.fromarray((np.clip(lab2rgb(L), 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{n}-wide-v4.png')
            print(n, 'hz', hz if ok.sum() > 200 else None, flush=True)
