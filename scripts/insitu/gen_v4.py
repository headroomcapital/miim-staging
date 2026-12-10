# In-situ v4 (Dec 2026): 12 varied scenes, each made from the exact product render for its colour and base.
# See shotlist.md. Needs FAL_KEY in the environment (never stored in a file).
# usage: FAL_KEY=... python3 gen_v4.py [shot numbers...]      -> ~/Desktop/MIIM/insitu-v4/raw/{n}-{k}.png
import sys, os
ARGS = sys.argv[1:]; sys.argv = ['x']
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grade'))
from fal_gen import uri, call
from concurrent.futures import ThreadPoolExecutor

PI = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'images') + '/'
OUT = os.path.expanduser('~/Desktop/MIIM/insitu-v4/raw'); os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('N', 2))   # candidates per shot

COL = {'yellow': 'Signal Yellow (RAL 1016, a cool lemon yellow)', 'stone': 'Stone (RAL 1015, a pale warm ivory-grey)',
       'cobalt': 'Cobalt Blue (RAL 5002, a deep dark ultramarine, not bright royal blue)', 'plum': 'Plum (RAL 4007, a deep wine-purple)'}
MET = {'aluminium': 'lightly brushed, neutral silver aluminium', 'brass': 'lightly brushed satin brass, a soft pale gold, not shiny, not copper'}


def ref(o, c, m):
    v = 'v3' if o == 'i' or m == 'aluminium' else 'v2'
    return PI + f'miim-{o}-{c}-{m}-{v}.jpg'


def table(o, c, m):
    # proportions measured on Jochem's renders: both objects use a 400 mm column, about 1.8 x as tall as it is wide (722 / 400)
    top = f'matte {COL[c]} lacquer with only a soft satin sheen'
    if o == 'i':
        t = (f"The table is MIIM-I, EXACTLY as in the product reference photograph: same object, same proportions, same materials. A rectangular top "
             f"210 x 100 cm, 3.8 cm thick with 5.5 cm rounded corners, in {top}. Two rolled hollow columns in {MET[m]}, each 40 cm in diameter: a column is "
             f"less than half as wide as the table is deep and about one fifth of its length. Their centres sit at one quarter and three quarters of the "
             f"length, so there is a wide open space between them and the top overhangs each end by about a third of a metre.")
    else:
        t = (f"The table is MIIM-II, EXACTLY as in the product reference photograph: same object, same proportions, same materials. A square top "
             f"100 x 100 cm, 3.8 cm thick with small rounded corners, in {top}. One rolled hollow column in {MET[m]}, 40 cm in diameter, centred under the "
             f"top: the column is clearly narrower than half the top's width (four tenths of it), so the top overhangs 30 cm all round.")
    return t + (" It is a normal dining-table height, 76 cm: the tabletop sits well above the chair seats (a 45 cm seat is at about 60% of the table's "
                "height), and each column is about 1.8 times as tall as it is wide, as in the reference. Do not make the table low like a coffee table. "
                "The columns stand directly on the floor: no visible space or gap under the base, no plinth, no foot plate, no ring, just a soft "
                "contact shadow. The top rests flush on the columns. The tabletop is completely empty.")


PHOTO = ("It must be a real architectural interior photograph taken with a full-frame camera, not a 3D render: natural daylight from one side, real falloff "
         "into softer areas, honest surfaces with slight wear, fine grain. Cool, neutral daylight: no warm, golden or amber cast. "
         "No people, no lettering, no logos, no artworks, no books with readable spines, no objects on the table.")

# (n, object, colour, metal, scene)
S = [
    (1, 'i', 'yellow', 'aluminium',
     "Camera high up on a steel mezzanine stair, looking down at the table at about 35 degrees, slightly off-axis. A double-height converted warehouse in "
     "Amsterdam: whitewashed brick walls, tall steel factory windows on the left, a polished grey concrete floor. Three black leather Eames Aluminium Group "
     "side chairs on the far side only. The table fills about 40% of the frame width, right of centre, with plenty of floor around it."),
    (2, 'i', 'stone', 'brass',
     "A close, low view at 90 cm height: only one end of the table is in frame, the rounded corner of the top and the full nearest column down to the floor, "
     "the rest of the table running out of the frame to the right. Behind it a rough lime-plaster wall with raking early-morning light making long soft "
     "shadows, a wide-plank pale oak floor. One Hans Wegner CH24 Wishbone chair, half in frame. A quiet, intimate, editorial crop."),
    (3, 'i', 'cobalt', 'brass',
     "A long-lens view (85 mm) from one room through a pair of open double doors into the front room of an Amsterdam canal house: the door frames, painted "
     "a soft grey, frame the shot in the foreground. The table stands in the far room in side view, its full length parallel to the camera, tall sash "
     "windows behind it with the trees and brick facades of the canal outside, a wide-plank floor. Only two Cassina Cab leather chairs in dark brown, both on "
     "the FAR long side, so nothing stands in front of the table and both columns are fully visible from top to floor."),
    (4, 'i', 'plum', 'aluminium',
     "A frontal, symmetrical view of the table in an empty white-cube gallery with a long skylight: white walls, a polished grey concrete floor, soft even "
     "overhead daylight. No chairs at all. The table is small in the frame (about 30% of the width), centred, with a large expanse of wall above it. "
     "Calm and monumental, like an exhibition photograph."),
    (5, 'i', 'stone', 'aluminium',
     "Seen obliquely from behind a kitchen island in the foreground (its edge, in dark grey stone, runs out of focus across the bottom of the frame), looking "
     "into the dining part of an open-plan apartment: the table at a diagonal, four Jean Prouvé Standard chairs in black and oak, a large window on the "
     "right, pale terrazzo floor, a simple white wall with one open oak shelf holding two ceramic jugs."),
    (6, 'i', 'yellow', 'brass',
     "Photographed from outside, through the glass wall of a minimal steel-and-glass garden pavilion, in exact side elevation: the table's full length "
     "parallel to the glass, both columns clearly visible, faint reflections of the garden on the glass. Inside, four Bruno Rey chairs in natural beech. "
     "Bright overcast sky, wet stone paving outside, green planting framing the pavilion."),
    (7, 'ii', 'cobalt', 'brass',
     "A high three-quarter view from standing height, slightly above, of a study corner in a quiet apartment, the table used as a writing desk against a "
     "pale grey wall: one chrome-and-cane Marcel Breuer Cesca chair, and a black Anglepoise lamp standing on the floor beside the table (not on it). "
     "Soft side light from a window on the left, an old oak parquet floor."),
    (8, 'ii', 'stone', 'brass',
     "A low camera at seat height (about 60 cm), close and slightly from the side, with a longer lens, in the corner of an architect's studio in a 1930s "
     "building: a pale lime-plaster wall, a tall steel-framed window on the right with soft side light, a natural oak floor, a birch plywood plan chest "
     "against the back wall. One Jean Prouvé Standard chair pulled out at an angle. The table is cropped slightly by the left edge of the frame."),
    (9, 'ii', 'yellow', 'aluminium',
     "A steep high-angle view looking down at about 60 degrees, so the square top reads as a strong graphic shape while the column is still visible below "
     "it. A narrow city apartment beside a tall window, a light oak herringbone floor with a long shaft of soft daylight across it. Two black bentwood "
     "Thonet 214 chairs on opposite sides of the table."),
    (10, 'ii', 'plum', 'aluminium',
     "Eye-level view with deep one-point perspective down a long, calm reading room with tall windows along the left side and white panelled walls; the "
     "table stands in the foreground third of the frame, slightly left of centre, with two black Arne Jacobsen Series 7 chairs, and the room recedes "
     "behind it to a distant doorway. A pale grey stone floor."),
    (11, 'ii', 'stone', 'aluminium',
     "A wide view in which the table is small (about 20% of the frame width): a tall raw concrete hall with a large north-facing window wall, board-marked "
     "concrete, a pale concrete floor, soft cool light. The table stands near the window with two Alvar Aalto Stool 60 in natural birch beside it. "
     "Lots of architecture and space, minimal and quiet."),
    (12, 'ii', 'yellow', 'brass',
     "A close, low view at 40 cm height of the lower half of the table: the brass column meeting a pale limestone floor in the foreground, the underside "
     "and edge of the yellow top at the top of the frame, one Hans Wegner CH24 chair leg and seat partly in frame. Behind, out of focus, a garden room with "
     "large windows and bright overcast daylight."),
]


def go(a):
    (n, o, c, m, scene), k = a
    p = f"Create a new photograph. {table(o, c, m)} Scene: {scene} {PHOTO}"
    return call('fal-ai/nano-banana-pro/edit', {'prompt': p, 'image_urls': [uri(ref(o, c, m))], 'num_images': 1, 'output_format': 'png',
                                                'resolution': '4K', 'aspect_ratio': '4:3'}, f'{OUT}/{n:02d}-miim-{o}-{c}-{m}-{k}.png')


if __name__ == '__main__':
    jobs = [(s, k) for s in S if not ARGS or str(s[0]) in ARGS for k in range(int(os.environ.get('K0', 0)), int(os.environ.get('K0', 0)) + N)]
    def safe(a):
        try: return go(a)
        except BaseException as e: return f'ERR {a[0][0]}-{a[1]}: {e}'
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(safe, jobs): print(r, flush=True)
