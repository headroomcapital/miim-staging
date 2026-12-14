// In-situ set v5 (Dec 2026): the original photographs with the table rebuilt to the exact MIIM dimensions (see scripts/insitu/exact).
// Installs without overwriting anything: full-size jpg -> public/images, responsive 640/1280/1920/2880 webp + jpg, masters -> website-images-full-res.
// usage: node scripts/import-insitu-v5.mjs [source folder] [version]   e.g. ~/Desktop/MIIM/insitu-v6 v6 (paris + kitchen corrections, 14 Dec)
import sharp from 'sharp'
sharp.cache(false)
import { readdir, copyFile, access, constants } from 'fs/promises'
import { join } from 'path'

const SRC = process.argv[2] ?? '/Users/headroom/Desktop/MIIM/insitu-v5/final', V = process.argv[3] ?? 'v5'
const IMG = 'public/images', RESP = 'public/images/responsive'
const MASTERS = '/Users/headroom/Desktop/MIIM/website-images-full-res/4-interiors'
const exists = p => access(p).then(() => true, () => false)
const save = async (pipe, out) => {
  if (await exists(out)) throw new Error(`refusing to overwrite ${out}`)
  return (out.endsWith('.webp') ? pipe.webp({ quality: 90, smartSubsample: true }) : pipe.jpeg({ quality: 90, mozjpeg: true })).toFile(out)
}
for (const f of (await readdir(SRC)).filter(f => f.endsWith(`-${V}.png`))) {
  const src = join(SRC, f), base = f.replace(/\.png$/, '')
  await copyFile(src, join(MASTERS, f), constants.COPYFILE_EXCL)
  await save(sharp(src), join(IMG, `${base}.jpg`))
  for (const w of [640, 1280, 1920, 2880])
    for (const fmt of ['webp', 'jpg']) await save(sharp(src).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log(base)
}
