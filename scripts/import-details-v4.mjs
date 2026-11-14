// New 4K close-ups (14 Nov 2026): generated in Jochem's materiality and graded to the MIIM grading standard
// (scripts/grade/details_v3/). Installed as miim-{i|ii}-{colour}-{base}-detail-{angle|frontal}-v4; the older
// close-ups stay in place. Canonical 1920 JPG + responsive 640–4096 webp/jpg.
import sharp from 'sharp'
sharp.cache(false)
import { readdir } from 'fs/promises'
import { join } from 'path'

const SRC = '/Users/headroom/Desktop/MIIM/website-images-full-res/3-details-new'
const IMG = 'public/images', RESP = 'public/images/responsive'
const save = (pipe, out) => (out.endsWith('.webp') ? pipe.webp({ quality: 92, smartSubsample: true }) : pipe.jpeg({ quality: 90, mozjpeg: true })).toFile(out)

for (const f of (await readdir(SRC)).filter(f => f.endsWith('.png'))) {
  const base = f.replace(/\.png$/, '') + '-v4'
  const png = join(SRC, f)
  await save(sharp(png).resize(1920), join(IMG, `${base}.jpg`))
  for (const w of [640, 1280, 1920, 2880, 4096])
    for (const fmt of ['webp', 'jpg']) await save(w === 4096 ? sharp(png) : sharp(png).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log(base)
}
