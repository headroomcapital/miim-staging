# MIIM website
MIIM is the furniture brand of Studio Mellegers van Dam, Amsterdam.
- Product decisions are shared between the two designers: flag them, don't settle them.
- This repo is public. Keep names of people, prices and supplier details out of it.

## Product
MIIM-I is a dining table: a surface on two 400 mm columns. Say "column", not drum or leg.
Tops: Blue, Yellow, Plum, White (codes B, Y, P, W). Full names in descriptions: Cobalt Blue, Sulphur Yellow, Plum Red, Stone White. Image file names still say cobalt, yellow, plum, stone. Columns: brushed aluminium or brushed brass. No steel.
The site also shows MIIM-II, a square table on one column.

## Build
- Vite and React, plain JSX, React Router, framer-motion. No TypeScript, no Tailwind.
- Minimal dependencies, pragmatic code.
- Run: `npm install`, then `npm run dev`. Build: `npm run build`.
- Product data: `src/data/objects.js`. Colour and metal picker: `src/pages/ObjectPage.jsx`.
- Live copy: github.com/headroomcapital/miim-staging. A push to `main` there updates miim-staging.vercel.app through Vercel.
- The local folder sits inside a larger Desktop repo with a different GitHub address. Never push that one for MIIM.

## CURRENT STATE (19 Dec 2026)
- Done: MIIM-I designed; colour and metal picker built into the site.
- Not on record: prototype status, pricing, launch date, photography.
- Next action: the owner fills those in.
