# Clean edge for the table top on the wide heroes (v7, 26 Nov 2026). Replaces edge_fix.py, whose per-pixel rebuild
# left notches and a hard line where the top meets the column.
# The top is a simple slab, so draw its outline once as a smooth geometric edge and composite across it:
#   alpha    = the group's yellow version's lacquer coverage (Lab b*), thresholded, smoothed (no jaggies or notches), anti-aliased;
#   top fill = the top's own colour extended outward from >= 5 px inside the edge (removes any dark rim or outline);
#   backdrop = wall or column extended inward from >= 7 px outside the edge (wall and column sampled separately).
# Only a thin band around the edge changes (8 px inside, 7 px outside, plus a dark rim up to 14 px in). The four colour versions share the geometry.
# usage: python3 edge_fix2.py <in dir> <out dir> <in suffix> <out suffix>      (env ONLY=i or ii to limit)
import sys, os, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
SRC, OUT, SIN, SOUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
C = ['yellow', 'stone', 'cobalt', 'plum']
G = [('i', 'aluminium', 'v2'), ('i', 'brass', 'v2'), ('ii', 'aluminium', 'v3'), ('ii', 'brass', 'v2')]
ONLY = os.environ.get('ONLY')


def lin(s): return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def morph(mask, size, op):
    im = Image.fromarray((mask * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.MaxFilter(size) if op == 'max' else ImageFilter.MinFilter(size))) > 127


def gblur(a, s):  # gaussian blur of a 0..1 map via PIL
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))
    return np.asarray(im, dtype=np.float32) / 255


def gblur16(a, s):  # float gaussian (separable, numpy) for the outline field: 8-bit would put steps back in
    R = int(np.ceil(3 * s)); k = np.exp(-0.5 * (np.arange(-R, R + 1) / s) ** 2); k /= k.sum()
    a = np.pad(a.astype(np.float32), R, mode='edge')
    a = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, a).astype(np.float32)


def box(a, r, axis):
    c = np.cumsum(np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(a.ndim)], mode='edge'), axis=axis, dtype=np.float64)
    n = c.shape[axis]
    return ((np.take(c, range(2 * r + 1, n), axis=axis) - np.take(c, range(0, n - 2 * r - 1), axis=axis)) / (2 * r + 1)).astype(np.float32)


def fill(img, w, r):  # extend img from the pixels where w into the surroundings (normalised masked blur)
    num = img * w[..., None]; den = w.astype(np.float32)
    for ax in (0, 1):
        num = box(box(num, r, ax), r, ax); den = box(box(den, r, ax), r, ax)
    return num / np.maximum(den, 1e-6)[..., None], den


def lab_ab(rgb):
    xyz = lin(rgb) @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]], np.float32)
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    fy = f(xyz[..., 1])
    return 116 * fy - 16, 500 * (f(xyz[..., 0] / 0.95047) - fy), 200 * (fy - f(xyz[..., 2] / 1.08883))


COLM = {}
def colmask(o):
    if o not in COLM:
        va = 'v2' if o == 'i' else 'v3'
        A = np.asarray(Image.open(f'{SRC}/miim-{o}-stone-aluminium-{va}{SIN}.png').convert('RGB'), dtype=np.float32)
        B = np.asarray(Image.open(f'{SRC}/miim-{o}-stone-brass-v2{SIN}.png').convert('RGB'), dtype=np.float32)
        dm = np.abs((A[..., 0] - A[..., 2]) - (B[..., 0] - B[..., 2])) > 18      # brass is warmer than aluminium
        COLM[o] = morph(morph(dm, 31, 'max'), 31, 'min')                         # closed: highlights are column too
    return COLM[o]


for o, m, v in G:
    if ONLY and o not in ONLY.split(','):
        continue
    names = [f'miim-{o}-{c}-{m}-{v}' for c in C]
    # outline from this group's yellow version (its colour versions are aligned with it)
    y = np.asarray(Image.open(f'{SRC}/{names[0]}{SIN}.png').convert('RGB'), dtype=np.float32) / 255
    L, a, b = lab_ab(y); del y
    core = (b > 30) & (a < -8)     # yellow lacquer is saturated and greenish; brass (even its highlights) is warm, wall neutral
    ys, xs = np.where(core); y0, y1 = max(0, ys.min() - 60), min(core.shape[0], ys.max() + 60)
    core, L, a, b = core[y0:y1], L[y0:y1], a[y0:y1], b[y0:y1]
    K = colmask(o)[y0:y1]
    # the dark olive rim on the top's edges/ends (b* 12-40, L* ~44) is part of the top, not wall: include it when it
    # touches the lacquer and is not column, so the outline keeps the top's full length
    rel = (b > 12) & (a < -1.5) & morph(core, 31, 'max') & ~K
    raw = morph(morph(core | rel, 5, 'max'), 5, 'min')             # close pinholes
    clean = morph(core & (b > 40) & (a < -10) & (L > 60), 3, 'min')   # clean lacquer only (not the darker rim): the colour source
    Sm = gblur16(raw.astype(np.float32), 3.0)                      # smooth outline field: no jaggies, ticks or notches
    geo = Sm > 0.5
    alpha = np.clip((Sm - 0.5) * 5.0 + 0.5, 0, 1)                  # sub-pixel anti-aliased edge, ~1.5 px, from the smooth field
    inner = morph(geo, 11, 'min') & clean                          # >= 5 px inside, clean lacquer
    outer = ~morph(geo, 15, 'max')                                 # >= 7 px outside
    band = morph(geo, 15, 'max') & ~morph(geo, 17, 'min')          # 7 px out .. 8 px in
    deep = geo & ~morph(geo, 29, 'min')                            # up to 14 px in: where a dark rim may sit
    for n in names:
        im = np.asarray(Image.open(f'{SRC}/{n}{SIN}.png').convert('RGB'), dtype=np.float32) / 255
        P = lin(im[y0:y1])
        T, dt = fill(P, inner, 10)                                 # the top's clean colour, extended outward
        Wl, dw = fill(P, outer & ~K, 7)                            # wall
        Cl, dc = fill(P, outer & K, 7)                             # column
        wK = gblur(K.astype(np.float32), 1.5) * (dc > 0.02)
        Bg = wK[..., None] * Cl + (1 - wK[..., None]) * np.where((dw > 0.02)[..., None], Wl, Cl)
        new = alpha[..., None] * T + (1 - alpha[..., None]) * Bg
        lum = lambda X: X @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        rim = deep & (lum(P) < lum(T) * 0.9)                       # dark rim inside the edge: refill with the clean colour
        new = np.where((alpha > 0.98)[..., None], T, new)           # fully inside: the top's colour only
        ok = (band | rim) & (dt > 0.02) & ((alpha > 0.98) | (dw > 0.02) | (dc > 0.02))   # backdrop samples only needed outside
        w = (gblur(ok.astype(np.float32), 1.0) * ok)[..., None]
        P = P * (1 - w) + new * w
        im[y0:y1] = srgb(P)
        Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{n}{SOUT}.png')
        print(n, flush=True)
