// New wide heroes (14 Nov 2026): one continuous 4K photograph per colour and base, with the table larger
// (generated at 6336x2688, graded by scripts/grade/heroes_v4/grade_heroes.py, cropped to 2.4:1).
// Installed as <base>-<TAG>-<w>; older heroes stay in place. TAG: wide-v4 (14 Nov), wide-v5 (26 Nov: Jochem's
// fixes, i.e. no outline under the top, clean column feet, no lightness step on the columns), wide-v6 (26 Nov: top edges, edge_fix.py), wide-v7 (26 Nov: clean geometric top edge, edge_fix2.py). Usage: node scripts/import-heroes-v4.mjs [tag]
import sharp from 'sharp'
sharp.cache(false)
import { readdir } from 'fs/promises'
import { join } from 'path'

const TAG = process.argv[2] ?? 'wide-v7'
const SRC = '/Users/headroom/Desktop/MIIM/website-images-full-res/2-products-wide-hero-new'
const IMG = 'public/images', RESP = 'public/images/responsive'
const save = (pipe, out) => (out.endsWith('.webp') ? pipe.webp({ quality: 92, smartSubsample: true }) : pipe.jpeg({ quality: 90, mozjpeg: true })).toFile(out)

for (const f of (await readdir(SRC)).filter(f => f.endsWith(`-${TAG}.png`))) {
  const base = f.replace(/\.png$/, '')
  const png = join(SRC, f)
  await save(sharp(png, { limitInputPixels: false }).resize(2880), join(IMG, `${base}.jpg`))
  for (const w of [1280, 1920, 2880, 3840, 4800, 6336])
    for (const fmt of ['webp', 'jpg']) await save(w === 6336 ? sharp(png, { limitInputPixels: false }) : sharp(png, { limitInputPixels: false }).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log(base)
}
