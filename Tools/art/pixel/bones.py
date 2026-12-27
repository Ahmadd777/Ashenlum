# GREY TRY-OUT of the bird of bones (Docs/regions/Bones.md). Only blocks: is the climb away from the fire any good? Drawn later, or thrown away.
#   py -3 bones.py      (in this folder)  -> Places/Bones, place_Bones.json, Temp/places/Bones.png, Temp/route/bones.txt      then in Unity: PlaceBuilder.Bones()
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Bones'); os.makedirs(OUT, exist_ok=True)
D = 16; WIDE, HIGH = 44, 140; art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[8., 10.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[x, y], order=order, follow=0.))
def stand(name, pts, through=False, closed=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in q], through=through, closed=closed))

def cage(p):                                                    # a red night, and darker ribs far away so that he sees himself rise
    X, Y = w.xx, w.yy; p.put(X >= 0, '2a1420'); p.put(np.abs(X - 352) < 40, '3a1c28')
    for k in range(-40, 2400, 160): p.put((np.abs(Y - k - (X - 352) ** 2 / 1500.) < 14), '3a1c28')
piece('cage', WIDE * D, HIGH * D, cage); put('cage', 0, 0, -20)
def rib(p):
    X, Y = w.xx, w.yy; p.put(Y >= 0, '8c8076'); p.put(Y < 3, 'd8ccb8'); p.put(Y > w.H - 3, '5c524e')
piece('rib', 11 * D, 14, rib)
piece('floor', WIDE * D, 10 * D, rib); put('floor', 0, 0, 0)
piece('wall', 2 * D, HIGH * D, lambda p: p.put(w.xx >= 0, '5c524e')); put('wall', -1, 0, 3); put('wall', WIDE - 1, 0, 3)
def knot(p): r = np.hypot(w.xx - 12, w.yy - 12); p.put(r < 11, '7a3418'); p.put(r < 8, 'f08a2c'); p.put(r < 4, 'ffe6a0')
piece('knot', 24, 24, knot)
def fire(p):
    X, Y = w.xx, w.yy; e = 14 + 7 * np.sin(X * 2 * np.pi / 88) + 5 * np.sin(X * 2 * np.pi / 44 + 1)
    p.put(Y > e, 'ffd878'); p.put(Y > e + 5, 'f08a2c'); p.put(Y > e + 22, 'c4481e'); p.put(Y > e + 60, '8a2a1c')
piece('fire', WIDE * D * 2, 26 * D, fire)

stand('floor', [(-2, 10), (WIDE + 2, 10)]); stand('left', [(1, 0), (1, HIGH)]); stand('right', [(WIDE - 1, 0), (WIDE - 1, HIGH)])
ribs, knots, way = [], [], []
def knot_at(x, y, stop=0., rib_=-1): knots.extend([float(x), y + 1.2, float(stop), float(rib_)])
def step(l, r, y):                                                               # something to stand on, from l to r
    n = f'step_{int((r - l) * D)}'
    if n not in art: piece(n, (r - l) * D, 14, rib)
    put(n, l, y - 14 / D, 0); stand(f'step {y}', [(l, y), (r, y)], True)
def folded(y, right): ribs.extend([float(WIDE - 1 if right else 1), float(y), 1. if right else 0.]); return len(ribs) // 3 - 1
def pillar(l, y):                                                                # bone he can climb between it and the wall
    if 'pillar' not in art: piece('pillar', 2 * D, 13 * D, rib)
    put('pillar', l, y, 0); stand(f'pillar {y}', [(l, y), (l, y + 13), (l + 2, y + 13), (l + 2, y)], False, True)
def hit(x, right): way.extend([f'run {x - 1.4 if right else x + 1.4}', 'strike 1'])
# RACE ONE: steps, a rib that falls, a shaft, a long gap, a rib that falls
knot_at(22, 10, 56); hit(22, True)
step(1, 12, 15); step(17, 24, 20); knot_at(23.4, 20, 0, folded(25, True)); way += ['leap 8', 'leap 20']; hit(23.4, True)
pillar(34, 30); way += ['leap 38', 'climb 44', 'leap 35']
step(14, 21, 46); knot_at(14.8, 46, 0, folded(51, False)); way += ['leap 18.5']; hit(14.8, False)
step(17, 27, 56); step(5, 39, 61); way += ['leap 8', 'leap 20', 'leap 24', 'look 3']
# RACE TWO: only the knot opens the way on. Small steps, a gap to both sides, a shaft on the other side, a rib that falls
knot_at(17, 61, 110, folded(66, False)); hit(17, False)
step(17, 24, 71); step(34, 38, 74); step(24, 28, 78); step(11, 15, 81); pillar(8, 90); way += ['leap 9', 'leap 19', 'leap 36', 'leap 26', 'leap 13', 'hold -1 .5', 'climb 104', 'leap 9']
step(18, 25, 105); knot_at(24.4, 105, 0, folded(110, True)); way += ['leap 21']; hit(24.4, True)
step(5, 39, 115); way += ['leap 36', 'leap 30']
book['bones'] = dict(knots=knots, ribs=ribs, fire=[0., 5.])                         # knot: x, y, how high the fire goes (0 = not at all), which rib falls
book['deep'] = [-4, -40, WIDE + 4, -30]; book['edge'] = [0, 0, WIDE, HIGH]
book['doors'] = [dict(name='DoorOut', id='Bones_1', to='Emberfall', target='', at=[8., 10.9], offset=[-20., 1.5], size=[.6, 4.])]
book['rooms'] = [dict(name='The Rib Cage', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])]
import props; props.add(piece)

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Bones.json'), 'w'), indent=0)
    im = Image.new('RGBA', (WIDE * D, HIGH * D))
    def lay(n, x, y): q = art[n]; x0 = int(x * D); im.alpha_composite(q.crop((max(0, -x0), 0, q.width, q.height)), (max(0, x0), int((HIGH - y) * D) - q.height))
    [lay(q['file'], *q['at']) for q in book['pieces']]; [lay('knot', knots[i] - .75, knots[i + 1] - .75) for i in range(0, len(knots), 4)]; im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Bones.png'))
    open(os.path.join(ROOT, 'Temp', 'route', 'bones.txt'), 'w').write('\n'.join(['look 1', 'card', 'scene Bones Bones_1', 'wait 2', 'full', 'film Temp/film/great/b7.mp4', 'wait 1'] + way + ['wait 3', 'look 1', 'cut', 'wait .4']) + '\n')
    print(len(knots) // 4, 'knots', len(ribs) // 3, 'folding ribs', len(way), 'steps for the test')
