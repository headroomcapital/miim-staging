from ai import *; from grid import SRC; from concurrent.futures import ThreadPoolExecutor
PL="Edit this interior photograph: remove ONLY the table (its tabletop and its metal column or columns), including its shadow. Every chair, lamp, wall, window and floor stays exactly where it is, pixel for pixel; where the table was, continue the floor, wall and the chairs that stood behind it. Same camera, framing and light."
MT="Edit this interior photograph: repaint every chair as a completely flat, uniform pure green (#00FF00) silhouette, including legs, stretchers, seats and backs, with no shading. Keep the exact outline and position of every chair. Change nothing else at all: table, columns, room, camera and framing stay identical."
J=[(k,'plate',PL) for k in SRC]+[(k,'matte',MT) for k in('farmhouse','canal','walnut','library')]
def go(j):
    k,t,p=j; o=f'{t}-{k}.png'
    if os.path.exists(o): return o
    try: return edit(k,p,[uri(SRC[k])],o,'2K' if t=='plate' else '4K')
    except BaseException as e: return f'ERR {j[:2]} {str(e)[:200]}'
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(go,J): print(r,flush=True)
