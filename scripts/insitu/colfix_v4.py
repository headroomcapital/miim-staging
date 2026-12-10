# Narrow the columns in in-situ photos whose base reads too wide (column height / width measured at ~1.6 against the
# render's 1.8). Changes ONLY the columns; the result is merged back into the source photo with merge_v4.py.
# usage: FAL_KEY=... [N=3] python3 colfix_v4.py <key> <source.jpg> <i|ii> <colour> <metal> <aspect>   -> ~/Desktop/MIIM/insitu-v4/colfix/{key}-{k}.png
import sys, os
key, src, o, c, m, ar = sys.argv[1:7]; sys.argv = ['x']
sys.path.insert(0, os.path.dirname(__file__))
from gen_v4 import uri, call, ref
from concurrent.futures import ThreadPoolExecutor

OUT = os.path.expanduser('~/Desktop/MIIM/insitu-v4/colfix'); os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('N', 3))
n = 'two columns' if o == 'i' else 'column'
P = (f"Edit the first image, a real interior photograph. Change ONLY the table's {n}: they are slightly too wide and squat. Make each column about 10% "
     f"narrower, so it is about 1.8 times as tall as it is wide, exactly like the columns in the second image (the product reference). Keep each column's "
     f"centre, height and position, its brushed {'brass' if m == 'brass' else 'aluminium'} material, lighting and reflections, and keep it standing "
     f"directly on the floor with a soft contact shadow, the tabletop resting flush on it. Fill the space revealed beside each column with what is behind "
     f"it (floor, wall, chair legs) so it looks natural. Change NOTHING else: same tabletop, same chairs in the same places, same room, light, colours, "
     f"camera and framing. It must remain the same real photograph.")


def go(k):
    return call('fal-ai/nano-banana-pro/edit', {'prompt': P, 'image_urls': [uri(src), uri(ref(o, c, m))], 'num_images': 1, 'output_format': 'png',
                                                'resolution': '4K', 'aspect_ratio': ar}, f'{OUT}/{key}-{k}.png')


with ThreadPoolExecutor(N) as ex:
    for r in ex.map(lambda k: (lambda: go(k))() if True else None, range(N)): print(r, flush=True)
