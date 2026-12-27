# GREY TRY-OUT of the house of wax (Docs/regions/Wax.md): doorstep, first candle, pair, long table, burning stairs. Nothing leads here.
#   py -3 wax.py -> Places/Wax, place_Wax.json    then in Unity: Ashenlum/Places/The house of wax (grey)
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, noise
from street_foes import ROOT
D, WIDE, HIGH = 16, 200, 90; OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Wax'; os.makedirs(OUT, exist_ok=True); art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[6., 6.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[dict(name='The House of Wax', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[float(x), float(y)], order=order, follow=0.))
def stand(name, pts, through=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in q], through=through, closed=False))
WAX = ('6a3a2a', '9a6038', 'c89050', 'e8be78', 'f8e0a8', 'fff6d8')
def hall(p):
    g = w.yy / w.H; n = noise(90, 2, 3); p.put(g > -1, '5a3030'); [p.put(g + (n - .5) * .2 > a, c) for a, c in ((.3, '70402f'), (.6, '8a5434'), (.85, 'a06a3c'))]
piece('hall', WIDE * D, HIGH * D, hall); put('hall', 0, 0, -30)
def block(p): p.put(w.xx >= 0, WAX[1]); p.put(w.yy < 10, WAX[3]); p.put(w.yy < 4, WAX[5])
POOL = (14, 28)
def mass(name, x0, y0, x1, y1): piece(name, (x1 - x0) * D, (y1 - y0) * D, block); put(name, x0, y0, 1)
def board(name, x0, x1, y, through=True): piece(name, (x1 - x0) * D, 12, shelf); put(name, x0, y - 12 / D, 1); stand(name, [(x0, y), (x1, y)], through)
def shelf(p): p.put(w.yy < 20, WAX[2]); p.put(w.yy < 4, WAX[5])
def soft(p): p.put(w.xx >= 0, WAX[3]); p.put(w.yy < 3 + 1.4 * np.sin(w.xx / 9.), WAX[5]); p.put(w.yy > 26, WAX[2])
piece('bed', (POOL[1] - POOL[0]) * D, 4 * D, lambda p: p.put(w.xx >= 0, WAX[1])); put('bed', POOL[0], 0, 0); piece('soft', (POOL[1] - POOL[0]) * D, 2 * D + 2, soft)
# doorstep, first candle, pair
mass('floor_a', 0, 0, POOL[0], 6); mass('floor_b', POOL[1], 0, 121, 6); stand('floor a', [(0, 6), (POOL[0], 6), (POOL[0], 4)])
# the pocket under the first storey: cold and dark, the prize of whoever looks behind the pair
mass('storey', 70.5, 12, 96, 18); mass('pocket_end', 88, 6, 96, 12); stand('floor b', [(POOL[1], 4), (POOL[1], 6), (88, 6), (88, 12), (70.5, 12), (70.5, 18), (96, 18), (96, 6), (121, 6), (121, 36), (154, 36), (154, 64), (WIDE, 64)])
# the long table: three candles in a pit. Who falls gets out by the step on the left
board('plank', 96, 104.5, 18); board('step', 97, 101.5, 12)
# the stairs that burn already, and the hall of the small chair
mass('stairs_floor', 121, 0, 154, 36); mass('chair_floor', 154, 0, WIDE, 64)
stand('left', [(1, 0), (1, HIGH)]); stand('right', [(WIDE - 1, 0), (WIDE - 1, HIGH)])
def trunk(p): X = w.xx / w.W; [p.put(X >= a, c) for a, c in ((0, WAX[4]), (.2, WAX[3]), (.5, WAX[2]), (.8, WAX[1]))]
piece('strip_trunk', 3 * D, 4 * D, trunk)
def flame(p, f):
    X, Y = w.xx - 12 - (f % 2) * 1.5 * (1 - w.yy / 30.), w.yy
    for r, c in ((9, 'd8541e'), (6, 'ffb648'), (3, 'fff0c0')): p.put((np.abs(X) < r * np.sin(np.pi * np.clip((Y - 2 - (9 - r) * 1.6) / (28. - (9 - r) * 1.6), 0, 1)) ** .8) & (Y < 30), c)
for f in range(2): piece(f'flame_{f}', 24, 32, lambda p: flame(p, f))
# x, floor, how tall, which one gets its wax (-1: runs off), how low it can burn, how fast, 1 = one of the stairs
book['candles'] = [36., 6, 15., -1., 2., 1.2, 0,   63., 6, 15., 2., 2., 1.2, 0,   66.2, 6, 2., 1., 2., 1.2, 0,
                   107., 6, 22., -1, 2., 2.5, 0,   112., 6, 29., -1, 2., 2.5, 0,   117., 6, 35., -1, 2., 2.5, 0,
                   131., 36, 6., -1, 1., .8, 1,   136., 36, 11., -1, 1., .8, 1,   141., 36, 16., -1, 1., .8, 1,   146., 36, 21., -1, 1., .8, 1,   151., 36, 26., -1, 1., .8, 1]
book['stairs'] = [126., 36., 6.]                         # who crosses this line lights them all
book['pool'] = [float(POOL[0]), float(POOL[1]), 6.]
json.dump(book, open(f'{ROOT}/Tools/art/pixel/place_Wax.json', 'w'), indent=0); print(len(art), 'pictures')
