# Exact column width for an in-situ photo, without any generated pixels: a local horizontal warp that narrows each column about its
# centre to the measured target (column height / width = RATIO, 1.8 as on Jochem's render) and stretches the background in a band of
# D px beside it to close the gap (about 10% stretch, invisible on walls, floors and chair legs). The warp fades out over FADE px below
# the foot; the tabletop keeps its original pixels. Replaces colscale_v4.py (AI background plates left visible seams).
# usage: python3 colwarp_v4.py <photo> <out.jpg> xl,xr,ytop,ybot[,Dl,Dr,fl,yend] [...]        (env RATIO=1.8, D=150, FADE=90)
#   xl,xr = column edges (photo px, measured with edges.py), ytop = underside of the top at the column, ybot = lowest point of the foot
#   optional: Dl/Dr = band width left/right (when two columns stand close, so the bands do not overlap), fl = share of the narrowing
#   taken from the left edge (0.5 = symmetric), yend = keep the full warp down to here (below the feet of a chair standing in front,
#   so its legs shift straight instead of bending in the fade)
import sys, os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; cols = [tuple(float(v) for v in s.split(',')) for s in sys.argv[3:]]
RATIO = float(os.environ.get('RATIO', 1.8)); D = int(os.environ.get('D', 150)); FADE = int(os.environ.get('FADE', 90))
o = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255; H, W, _ = o.shape
xs = np.arange(W, dtype=np.float32); disp = np.zeros((H, W), np.float32)   # summed over columns (bands must not overlap)

def full(c): return tuple(c) + (D, D, 0.5, c[3])[len(c) - 4:]
cols = [full(c) for c in cols]
for xl, xr, yt, yb, Dl, Dr, fl, ye in cols:
    w, h = xr - xl, yb - yt; nw = h / RATIO; s = w - nw; sl, sr = s * fl, s * (1 - fl)
    print(f'column {xl:.0f}-{xr:.0f}: h/w {h/w:.2f} -> width {w:.0f} -> {nw:.0f} ({nw/w*100-100:+.1f}%), h/w {h/nw:.2f}; '
          f'left {sl:.0f}px over {Dl:.0f}, right {sr:.0f}px over {Dr:.0f}')
    if s <= 0: continue
    # output x -> source x, piecewise linear (identity outside the band)
    px = [0, xl - Dl, xl + sl, xr - sr, xr + Dr, W - 1]; sx = [0, xl - Dl, xl, xr, xr + Dr, W - 1]   # identity at the ends
    m = np.interp(xs, px, sx) - xs                                # displacement at full strength
    y0, y1 = int(yt) - 60, min(H, int(ye) + FADE)               # from above the underside: the lacquer is restored below
    for y in range(y0, y1):
        wv = 1.0 if y <= ye else 0.5 * (1 + np.cos(np.pi * (y - ye) / FADE))   # smooth fade below the foot
        disp[y] += wv * m
res = o.copy()
for y in np.where(np.abs(disp).max(1) > 0)[0]:
    xsrc = np.clip(xs + disp[y], 0, W - 1.001); i = xsrc.astype(np.int32); f = (xsrc - i)[:, None]
    res[y] = o[y, i] * (1 - f) + o[y, i + 1] * f

# the tabletop keeps its original pixels: in every pixel column of a band, everything down to the lowest lacquer pixel
# (plum: R - G > 0.08 and B > G; cobalt, also its dark navy edge: B - max(R, G) > 0.06; brass and aluminium are neither) plus 1 px of its anti-aliased edge.
# A colour mask alone left the edge pixels warped, which made the sloping front and back edges of the top look ragged.
from PIL import ImageFilter
lac = ((o[..., 0] - o[..., 1] > 0.08) & (o[..., 2] > o[..., 1])) | (o[..., 2] - np.maximum(o[..., 0], o[..., 1]) > 0.06)
lac = np.asarray(Image.fromarray((lac * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))) > 127
keep = np.zeros((H, W), bool)
for xl, xr, yt, yb, Dl, Dr, *_ in cols:
    ya, yz = max(0, int(yt) - 400), min(H, int(yt) + 400)
    for x in range(max(0, int(xl - Dl)), min(W, int(xr + Dr) + 1)):
        c = lac[ya:yz, x]; ys = np.where(c[:int(yt) + 60 - ya])[0]
        if not len(ys): continue
        e = ys[-1]                     # lowest top pixel down to just under the column top, then follow its run further down
        while e + 1 < len(c) and c[e + 1:e + 4].any(): e += 1
        keep[:ya + e + 2, x] = True
# optional: dark chair wood standing in FRONT of a column keeps its original position (env KEEP_DARK=1); not near the foot shadow
if os.environ.get('KEEP_DARK'):
    lum = o @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    dk = np.zeros((H, W), bool)
    for xl, xr, yt, yb, Dl, Dr, *_ in cols: dk[int(yt):int(yb) - 60, max(0, int(xl - Dl)):int(xr + Dr)] = True
    keep |= dk & (lum < 0.22) & (o[..., 0] >= o[..., 2])
k = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255
res = res * (1 - k) + o * k
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out, quality=94)
print('wrote', out)
