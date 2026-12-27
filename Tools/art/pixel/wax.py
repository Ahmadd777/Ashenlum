# GREY TRY-OUT of the house of wax (Docs/regions/Wax.md): one candle in the way, one pair, one soft floor. Nothing leads here.
#   py -3 wax.py -> Places/Wax, place_Wax.json    then in Unity: Ashenlum/Places/The house of wax (grey)
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, noise
from street_foes import ROOT
D, WIDE, HIGH = 16, 124, 34; OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Wax'; os.makedirs(OUT, exist_ok=True); art = {}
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
piece('floor_a', POOL[0] * D, 6 * D, block); put('floor_a', 0, 0, 1); piece('floor_b', (WIDE - POOL[1]) * D, 6 * D, block); put('floor_b', POOL[1], 0, 1)
piece('bed', (POOL[1] - POOL[0]) * D, 4 * D, lambda p: p.put(w.xx >= 0, WAX[1])); put('bed', POOL[0], 0, 0)
def soft(p): p.put(w.xx >= 0, WAX[3]); p.put(w.yy < 3 + 1.4 * np.sin(w.xx / 9.), WAX[5]); p.put(w.yy > 26, WAX[2])
piece('soft', (POOL[1] - POOL[0]) * D, 2 * D + 2, soft)
stand('floor a', [(0, 6), (POOL[0], 6), (POOL[0], 4)]); stand('floor b', [(POOL[1], 4), (POOL[1], 6), (WIDE, 6)]); stand('left', [(1, 0), (1, HIGH)]); stand('right', [(WIDE - 1, 0), (WIDE - 1, HIGH)])
def shelf(p): p.put(w.yy < 20, WAX[2]); p.put(w.yy < 4, WAX[5])
piece('shelf', 18 * D, 20, shelf); put('shelf', 70.5, 18 - 20 / D, 1); stand('shelf', [(70.5, 18), (88.5, 18)]); stand('shelf side', [(70.5, 18), (70.5, 16.8), (88.5, 16.8), (88.5, 18)])
def trunk(p): X = w.xx / w.W; [p.put(X >= a, c) for a, c in ((0, WAX[4]), (.2, WAX[3]), (.5, WAX[2]), (.8, WAX[1]))]
piece('trunk', 3 * D, 16 * D, trunk)
def flame(p, f):
    X, Y = w.xx - 12 - (f % 2) * 1.5 * (1 - w.yy / 30.), w.yy
    for r, c in ((9, 'd8541e'), (6, 'ffb648'), (3, 'fff0c0')): p.put((np.abs(X) < r * np.sin(np.pi * np.clip((Y - 2 - (9 - r) * 1.6) / (28. - (9 - r) * 1.6), 0, 1)) ** .8) & (Y < 30), c)
for f in range(2): piece(f'flame_{f}', 24, 32, lambda p: flame(p, f))
# x, how high it stands, which one gets its wax (-1: runs off), how low it can burn
book['candles'] = [36., 15., -1., 2.,   63., 15., 2., 2.,   66.2, 2., 1., 2.,   104., 15., -1., 2.]
book['pool'] = [float(POOL[0]), float(POOL[1]), 6.]
json.dump(book, open(f'{ROOT}/Tools/art/pixel/place_Wax.json', 'w'), indent=0); print(len(art), 'pictures')
