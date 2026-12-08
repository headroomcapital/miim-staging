// Jochem's Blender renders for MIIM-I (Dec 2026, folder "MIIM Nieuwe renders"), already graded to the MIIM standard.
// Installs, without overwriting anything:
//   kleurbeelden  miim-i-{c}-{m}-v3.jpg (1920)     -> public/images + responsive 640/1280/1920
//   heroes        miim-i-{c}-{m}-v2-wide-v8.png    -> renamed to -v3-wide-v8, because the page derives the hero's file
//                 name from the colour image (now -v3); 2880 fallback + responsive up to 6336
//   details       miim-i-{c}-{m}-detail-{v}.png    -> -detail-{v}-v5; 1920 canonical + responsive up to 3840 (the source size)
// The full-size masters are also copied to ~/Desktop/MIIM/website-images-full-res (hero and detail folders).
// usage: node scripts/import-miim-i-v3.mjs
import sharp from 'sharp'
sharp.cache(false)
import { readdir, copyFile, mkdir } from 'fs/promises'
import { join } from 'path'

const SRC = 'MIIM Nieuwe renders'
const IMG = 'public/images', RESP = 'public/images/responsive'
const MASTERS = '/Users/headroom/Desktop/MIIM/website-images-full-res'
const save = (pipe, out) => (out.endsWith('.webp') ? pipe.webp({ quality: 92, smartSubsample: true }) : pipe.jpeg({ quality: 90, mozjpeg: true })).toFile(out)
const big = f => sharp(f, { limitInputPixels: false })

// colour images
for (const f of (await readdir(join(SRC, 'kleurbeelden'))).filter(f => /^miim-i-.*-v3\.jpg$/.test(f))) {
  const src = join(SRC, 'kleurbeelden', f), base = f.replace(/\.jpg$/, '')
  await copyFile(src, join(IMG, f))
  for (const w of [640, 1280, 1920])
    for (const fmt of ['webp', 'jpg']) await save(w === 1920 ? sharp(src) : sharp(src).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log('colour', base)
}

// heroes
await mkdir(join(MASTERS, '2-products-wide-hero-new'), { recursive: true })
for (const f of (await readdir(join(SRC, 'heroes'))).filter(f => /^miim-i-.*-v2-wide-v8\.png$/.test(f))) {
  const src = join(SRC, 'heroes', f), base = f.replace('-v2-wide-v8.png', '-v3-wide-v8')
  await copyFile(src, join(MASTERS, '2-products-wide-hero-new', `${base}.png`))
  await save(big(src).resize(2880), join(IMG, `${base}.jpg`))
  for (const w of [1280, 1920, 2880, 3840, 4800, 6336])
    for (const fmt of ['webp', 'jpg']) await save(w === 6336 ? big(src) : big(src).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log('hero', base)
}

// close-ups
await mkdir(join(MASTERS, '3-details-v5'), { recursive: true })
for (const f of (await readdir(join(SRC, 'details'))).filter(f => /^miim-i-.*-detail-(angle|frontal)\.png$/.test(f))) {
  const src = join(SRC, 'details', f), base = f.replace(/\.png$/, '') + '-v5'
  await copyFile(src, join(MASTERS, '3-details-v5', `${base}.png`))
  await save(big(src).resize(1920), join(IMG, `${base}.jpg`))
  for (const w of [640, 1280, 1920, 2880, 3840])
    for (const fmt of ['webp', 'jpg']) await save(w === 3840 ? big(src) : big(src).resize(w), join(RESP, `${base}-${w}.${fmt}`))
  console.log('detail', base)
}
