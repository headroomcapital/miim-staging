# In-situ v4b (Dec 2026): keep the ORIGINAL in-situ photographs (the user prefers their rooms and mood over new scenes) and change only:
#   1. the table -> exactly the new product render (materials, proportions, low and grounded, columns straight on the floor);
#   2. the chairs -> a different arrangement in every image, so the set stops repeating 'table centred, chairs symmetric on both sides'.
# Everything else must stay the same photograph. Needs FAL_KEY in the environment (never stored).
# usage: FAL_KEY=... [N=2] [K0=0] python3 edit_v4.py [keys...]      -> ~/Desktop/MIIM/insitu-v4/edit/{key}-{k}.png
import sys, os
ARGS = sys.argv[1:]; sys.argv = ['x']
sys.path.insert(0, os.path.dirname(__file__))
from gen_v4 import uri, call, ref, table
from concurrent.futures import ThreadPoolExecutor

SRC = os.path.expanduser('~/Desktop/MIIM/website-images-full-res/4-interiors') + '/'
OUT = os.path.expanduser('~/Desktop/MIIM/insitu-v4/edit'); os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('N', 2)); K0 = int(os.environ.get('K0', 0))

# key, source photo, object, colour, metal, aspect, chair instruction
S = [
    ('farmhouse', 'miim-i-cobalt-brass-insitu-farmhouse', 'i', 'cobalt', 'brass', '4:3',
     "Rearrange the chairs: keep only TWO of the Pierre Jeanneret cane chairs, both on the far side of the table, unevenly spaced, one pushed in and "
     "one pulled back and turned slightly outward. Nothing stands on the near side, so the full table and both columns are clearly visible."),
    ('cafe', 'miim-ii-yellow-brass-insitu-cafe', 'ii', 'yellow', 'brass', '4:3',
     "Rearrange the chairs: keep only ONE Mogensen J39 chair, pushed in at the far side of the table and seen from the front; the other chair is gone."),
    ('terracotta', 'miim-i-plum-brass-insitu-terracotta-cool', 'i', 'plum', 'brass', '4:3',
     "Rearrange the chairs: keep only THREE of the Jeanneret Chandigarh chairs: two side by side at the far side, and one standing alone at the right-hand "
     "end of the table, pulled out at an angle as if someone just stood up. The near side is empty."),
    ('terrazzo', 'miim-ii-plum-brass-insitu-terrazzo', 'ii', 'plum', 'brass', '4:3',
     "Rearrange the chairs: the two powder-blue aluminium chairs now stand side by side on the SAME side of the table (the right side), close together, "
     "instead of facing each other."),
    ('canal', 'miim-i-stone-aluminium-insitu-canal', 'i', 'stone', 'aluminium', '4:3',
     "Rearrange the chairs: REMOVE all the chairs around the table. Keep only TWO Wegner Wishbone chairs, standing together at the right-hand "
     "end of the table, angled towards each other as if for a conversation. The long sides of the table are completely free of chairs."),
    ('birch-cool', 'miim-ii-cobalt-aluminium-insitu-birch-cool', 'ii', 'cobalt', 'aluminium', '4:3',
     "Rearrange the chairs: keep only ONE Aalto chair, at the front-left corner of the table, turned at about 45 degrees towards the camera. The other chair is gone."),
    ('birch-mvs', 'miim-i-yellow-brass-insitu-birch-mvs', 'i', 'yellow', 'brass', '4:3',
     "Rearrange the chairs: REMOVE every chair from around the table, so the table stands free. Place the four aluminium chairs side by side "
     "in a neat row against the left wall, facing into the room."),
    ('walnut', 'miim-i-yellow-aluminium-insitu-walnut-v3', 'i', 'yellow', 'aluminium', '4:3',
     "Rearrange the chairs: keep only TWO of the rush-seat chairs, both at the far right end of the table, one at the end and one around the corner on the "
     "far side. The rest of the table is free of chairs."),
    ('kitchen', 'miim-ii-plum-brass-insitu-kitchen-v2', 'ii', 'plum', 'brass', '4:3',
     "Rearrange the chairs: keep ONE Thonet No. 14 chair, pulled out from the table and turned towards the window, and move the other one against the back "
     "wall on the right, away from the table."),
    ('paris', 'miim-i-plum-brass-insitu-paris-v2', 'i', 'plum', 'brass', '16:9',
     "Rearrange the chairs: REMOVE all the chairs. Then place only TWO of the cantilever chairs, both pushed in at the far side of the table, "
     "close together in the right half. The near side and both ends are free of chairs."),
    ('library', 'miim-i-cobalt-brass-library-v2', 'i', 'cobalt', 'brass', '1:1',
     "Keep the two chairs, but move them both to the far side of the table, close together near the right column."),
]

KEEP = ("Change NOTHING else: the same room, walls, floor, windows, lamp, light, shadows, colours, camera position, lens and framing. "
        "It must look like the same real photograph, not a render. The tabletop stays empty. No text.")


def go(a):
    (key, src, o, c, m, ar, chairs), k = a
    p = (f"Edit the first image, a real interior photograph. 1) Replace the table with the table shown in the second image, the product reference. Keep "
         f"the table in the same place in the room, at the same perspective and a realistic scale. {table(o, c, m)} 2) {chairs} {KEEP}")
    return call('fal-ai/nano-banana-pro/edit', {'prompt': p, 'image_urls': [uri(SRC + src + '.jpg'), uri(ref(o, c, m))], 'num_images': 1,
                                                'output_format': 'png', 'resolution': '4K', 'aspect_ratio': ar}, f'{OUT}/{key}-{k}.png')


if __name__ == '__main__':
    jobs = [(s, k) for s in S if not ARGS or s[0] in ARGS for k in range(K0, K0 + N)]
    def safe(a):
        try: return go(a)
        except BaseException as e: return f'ERR {a[0][0]}-{a[1]}: {e}'
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(safe, jobs): print(r, flush=True)
