# In-situ v4: shot list (Dec 2026)

Rejected by the user: these new scenes looked like stock photos and off-brand. The live approach is `edit_v4.py`: it edits the original in-situ photos, swapping in the new table and varying the chairs. The table spec below still applies.

Goal: every in-situ table matches Jochem's renders (materials and proportions), and the set no longer repeats one composition.
The repeated formula so far: a table centred at eye level, chairs on both sides, a pendant overhead, a window behind.
Each image is generated from the exact product render for its colour and base (the live staging URL), at 4:3 and 4K.

## The table, identical in every image (put this in every prompt)
- **MIIM-I:** top 2100 × 1000 × 38 mm with R55 corners. Two Ø400 columns, centres at 1/4 and 3/4 of the length.
- **MIIM-II:** square top 1000 × 1000 × 38 mm. One centred Ø400 column (measured on the render), 0.4 of the side.
- **Height:** 760 mm, a normal dining height. Never make it low like a coffee table (the first try did, and the user saw it at once).
  - Both columns are about 1.8× as tall as they are wide (722 / 400).
  - A 45 cm chair seat sits at about 60% of the table's height.
- **Contact:** the columns stand directly on the floor. No plinth, feet, ring, gap or visible space under the column. The top rests flush on the columns.
- **Finish:** matte lacquer with a soft satin sheen. Lightly brushed metal, with neutral aluminium and satin brass.
- **Styling:**
  - the tabletop is empty;
  - cool, neutral daylight;
  - no lettering and no artworks.
- **Check every image against the render:**
  - column width ÷ top length (MIIM-I 0.19);
  - column height ÷ column width;
  - the column foot sits on the floor.

## Shots (one camera, room and furniture each; no two alike)
| # | Object · colour · base | Camera | Room | Furniture |
|---|---|---|---|---|
| 1 | MIIM-I · Yellow · Alu | High, from a mezzanine stair, 35° down | Converted warehouse, whitewashed brick, steel windows | Eames Aluminium Group, far side only |
| 2 | MIIM-I · Stone · Brass | Low, close crop: corner of the top and one column | Lime-plaster wall, raking morning light | One Wishbone chair, half in frame |
| 3 | MIIM-I · Cobalt · Brass | Long lens through an open double door (enfilade) | Canal-house front room | Table in side view, Cassina Cab chairs |
| 4 | MIIM-I · Plum · Alu | Frontal, symmetrical, table small in frame | Gallery or white cube with a skylight, polished concrete | No chairs |
| 5 | MIIM-I · Stone · Alu | Oblique, from behind a kitchen counter | Open-plan kitchen and dining room | Prouvé Standard chairs |
| 6 | MIIM-I · Yellow · Brass | Side elevation, from outside through glass | Glass garden pavilion, overcast | Bruno Rey chairs |
| 7 | MIIM-II · Cobalt · Brass | High three-quarter view | Study corner, used as a desk | Cesca chair, one Anglepoise lamp beside it (not on the table) |
| 8 | MIIM-II · Stone · Brass | Seat height, longer lens, cropped left | Architect's studio, plan chest | One Prouvé Standard, pulled out |
| 9 | MIIM-II · Yellow · Alu | Steep, near top-down (60°) | Narrow city flat by a tall window, herringbone floor | Two Thonet 214 |
| 10 | MIIM-II · Plum · Alu | Eye level, deep perspective down a hall | Hotel or library reading room | Series 7 chairs |
| 11 | MIIM-II · Stone · Alu | Wide, table small, lots of architecture | Concrete hall, north light | Two Aalto stools |
| 12 | MIIM-II · Yellow · Brass | Close, low, column foot and floor | Terrace room with stone floor, bright overcast | One CH24, part in frame |

Placement on the site:
- the home strip gets 8 images, mixing the two objects and the camera types;
- each object page gets the most characterful of its object's images;
- Archive and Studio get a wide shot.
