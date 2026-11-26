# Clean the edge of the table top on the wide heroes (26 Nov 2026). The renders have a ~5 px muddy transition
# between the shaded front face of the top and the wall/column behind it; on screen it reads as a dark outline.
# Rebuild those pixels as a mix of the top's edge colour (sampled just inside) and the backdrop (sampled just
# outside), blended in linear light like a real edge, with the transition tightened to ~2 px.
# Masks: the top = the yellow version's lacquer; columns = where the brass and aluminium versions differ (all versions
# of an object are pixel-aligned). Wall and column are sampled separately so the backdrop under the top never mixes them.
# usage: python3 edge_fix.py <in dir> <out dir> [suffix]   (files: <name><suffix>.png, e.g. -wide-v5)
import sys, os, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
SRC, OUT = sys.argv[1], sys.argv[2]; SUF = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(OUT, exist_ok=True)
C = ['yellow', 'stone', 'cobalt', 'plum']
G = [('i', 'aluminium', 'v2'), ('i', 'brass', 'v2'), ('ii', 'aluminium', 'v3'), ('ii', 'brass', 'v2')]
def lin(s): return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
def morph(mask, size, op):  # dilate (max) / erode (min) a bool mask with a square of side `size`
    im = Image.fromarray((mask * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.MaxFilter(size) if op == 'max' else ImageFilter.MinFilter(size))) > 127
def box(a, r, axis):
    c = np.cumsum(np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(a.ndim)], mode='edge'), axis=axis, dtype=np.float64)
    n = c.shape[axis]
    return ((np.take(c, range(2 * r + 1, n), axis=axis) - np.take(c, range(0, n - 2 * r - 1), axis=axis)) / (2 * r + 1)).astype(np.float32)
def mblur(img, w, r):  # average of img over pixels where w (masked blur), two box passes per axis
    num = img * w[..., None]; den = w.astype(np.float32)
    for ax in (0, 1):
        num = box(box(num, r, ax), r, ax); den = box(box(den, r, ax), r, ax)
    return num / np.maximum(den, 1e-6)[..., None], den
COLM = {}
def colmask(o):
    if o not in COLM:
        va = 'v2' if o == 'i' else 'v3'
        A = np.asarray(Image.open(f'{SRC}/miim-{o}-stone-aluminium-{va}{SUF}.png').convert('RGB'), dtype=np.float32)
        B = np.asarray(Image.open(f'{SRC}/miim-{o}-stone-brass-v2{SUF}.png').convert('RGB'), dtype=np.float32)
        # brass is warmer: blue channel drops relative to red
        dm = np.abs((A[..., 0] - A[..., 2]) - (B[..., 0] - B[..., 2])) > 18
        COLM[o] = morph(morph(dm, 7, 'max'), 7, 'min')
    return COLM[o]
for o, m, v in G:
    names = [f'miim-{o}-{c}-{m}-{v}' for c in C]
    y = np.asarray(Image.open(f'{SRC}/{names[0]}{SUF}.png').convert('RGB'), dtype=np.float32) / 255
    yl = lin(y) @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]], np.float32)
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    Ly = 116 * f(yl[..., 1]) - 16; by = 200 * (f(yl[..., 1]) - f(yl[..., 2] / 1.08883))
    top = (by > 40) & (Ly > 57)          # yellow lacquer incl. its shaded faces (L* 63-65); the dark/muddy outline (L* < 57 or b* < 40) excluded
    del yl
    top = morph(morph(top, 3, 'max'), 3, 'min')                            # close pinholes
    del y
    ys, xs = np.where(top); y0, y1 = max(0, ys.min() - 40), min(top.shape[0], ys.max() + 40)
    T = top[y0:y1]
    inside = morph(T, 5, 'min') & ~morph(T, 17, 'min')                    # 2..8 px inside the edge
    outside = morph(T, 33, 'max') & ~morph(T, 19, 'max')                  # 9..16 px outside (past the muddy band)
    band = morph(T, 19, 'max') & ~morph(T, 5, 'min')                      # where pixels get rebuilt
    K = colmask(o)[y0:y1] & ~T
    for n in names:
        im = np.asarray(Image.open(f'{SRC}/{n}{SUF}.png').convert('RGB'), dtype=np.float32) / 255
        P = lin(im[y0:y1])
        E, de = mblur(P, inside, 6)                                        # top edge colour field
        Ow, dw = mblur(P, outside & ~K, 8)                                 # wall field
        Oc, dc = mblur(P, outside & K, 8)                                  # column field
        wK, _ = mblur(K[..., None].astype(np.float32), np.ones_like(K), 2)
        wK = (wK[..., 0] * (dc > 0.05))[..., None]                        # soft wall/column switch, only with enough column samples
        O = wK * Oc + (1 - wK) * np.where((dw > 0.05)[..., None], Ow, Oc)
        ok = (de > 0.05) & ((dw > 0.05) | (dc > 0.05))                     # enough samples on both sides
        d = E - O; dd = (d * d).sum(-1)
        c = ((P - O) * d).sum(-1) / np.maximum(dd, 1e-6)                   # coverage by the top, 0..1
        c = np.clip((c - 0.5) * 2.2 + 0.5, 0, 1)                           # tighten the transition to ~2 px
        c = np.where(dd < 4e-4, (T > 0).astype(np.float32), c)             # no contrast: keep the mask edge
        new = c[..., None] * E + (1 - c[..., None]) * O
        # leave wide dark areas alone (a shaded end face is geometry); only thin dark lines (outlines) and the muddy band
        def Lum(X): return X @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        dark = band & (Lum(P) < np.minimum(Lum(E), Lum(O)) * 0.85)
        thick = morph(morph(dark, 9, 'min'), 9, 'max')
        tw, _ = mblur(morph(thick, 5, 'max')[..., None].astype(np.float32), np.ones_like(thick), 3)
        w = ((band & ok).astype(np.float32) * (1 - np.clip(tw[..., 0] * 1.5, 0, 1)))[..., None]   # soft edge next to kept faces
        P = P * (1 - w) + new * w
        im[y0:y1] = srgb(P)
        Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{n}{SUF}.png')
        print(n, flush=True)
