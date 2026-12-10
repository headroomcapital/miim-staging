# Background plate for exact column resizing: the same photo with the table's columns removed (the floor, wall and chair legs behind them
# filled in). colscale_v4.py then pastes the ORIGINAL columns back, scaled to the exact measured width. Needs FAL_KEY.
# usage: FAL_KEY=... [N=2] python3 plate_v4.py <key> <source.jpg> <aspect>   -> ~/Desktop/MIIM/insitu-v4/plate/{key}-{k}.png
import sys, os
key, src, ar = sys.argv[1:4]; sys.argv = ['x']
sys.path.insert(0, os.path.dirname(__file__))
from gen_v4 import uri, call
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.expanduser('~/Desktop/MIIM/insitu-v4/plate'); os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('N', 2))
P = ("Edit this real interior photograph: remove the table's metal column base completely, leaving the tabletop exactly where it is, as if floating. "
     "Fill the area where the column was with exactly what is behind it: the floor, the wall, the skirting and any chair legs, continuing naturally, "
     "with the same perspective, texture and light. Change NOTHING else: same tabletop, same chairs, same room, light, colours, camera and framing.")
def go(k): return call('fal-ai/nano-banana-pro/edit', {'prompt': P, 'image_urls': [uri(src)], 'num_images': 1, 'output_format': 'png',
                                                       'resolution': '4K', 'aspect_ratio': ar}, f'{OUT}/{key}-{k}.png')
with ThreadPoolExecutor(N) as ex:
    for r in ex.map(go, range(N)): print(r, flush=True)
