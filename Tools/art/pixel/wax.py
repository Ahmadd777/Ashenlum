# The house of wax (Docs/regions/Wax.md): doorstep, first candle, pair, long table, burning stairs. Nothing leads here.
#   py -3 wax.py -> Places/Wax, place_Wax.json    then in Unity: Ashenlum/Places/The house of wax
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w, wax_look as look; from worlds import Pic
from street_foes import ROOT
D, WIDE, HIGH = 16, 200, 90; OUT = os.environ.get('WAX_OUT') or f'{ROOT}/Assets/Sprites/Pixel/Places/Wax'; os.makedirs(OUT, exist_ok=True); art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[6., 6.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[dict(name='The House of Wax', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[float(x), float(y)], order=order, follow=0.))
def stand(name, pts, through=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in q], through=through, closed=False))
def back(name, W, H, follow, fn): piece(name, W, H, fn); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))
back('back_0', 640, 480, 1., look.amber); back('back_1', 1280, 640, .8, look.crowd); back('back_2', 1792, 900, .58, look.pillars)
piece('roof', WIDE * D, 8 * D, look.roof); put('roof', 0, HIGH - 8, 5)
POOL = (14, 28)
def mass(name, x0, y0, x1, y1, **k): piece(name, (x1 - x0) * D, (y1 - y0) * D, look.body(len(art), **k)); put(name, x0, y0, 1)
def board(name, x0, x1, y, through=True): piece(name, (x1 - x0) * D, 26, look.shelf); put(name, x0, y - 26 / D, 1); stand(name, [(x0, y), (x1, y)], through)
piece('bed', (POOL[1] - POOL[0]) * D, 4 * D, lambda p: (p.put(w.xx >= 0, '96492a'), p.put(w.yy > 34, '6b3420'))); put('bed', POOL[0], 0, 0); piece('soft', (POOL[1] - POOL[0]) * D, 2 * D + 2, look.molten)
# doorstep, first candle, pair
mass('floor_a', 0, 0, POOL[0], 6, left=False); mass('floor_b', POOL[1], 0, 121, 6, right=False); stand('floor a', [(0, 6), (POOL[0], 6), (POOL[0], 4)])
# the pocket under the first storey: cold and dark, the prize of whoever looks behind the pair
mass('storey', 70.5, 12, 96, 18, under=True); mass('pocket_end', 88, 6, 96, 12.5); stand('floor b', [(POOL[1], 4), (POOL[1], 6), (88, 6), (88, 12), (70.5, 12), (70.5, 18), (96, 18), (96, 6), (121, 6), (121, 36), (154, 36), (154, 64), (162, 64), (162, 20)])
# the long table: three candles in a pit. Who falls gets out by the step on the left
board('plank', 96, 104.5, 18); board('step', 97, 101.5, 12)
# the stairs that burn already, and the hall of the small chair
mass('stairs_floor', 121, 0, 154, 36, right=False); mass('chair_floor', 154, 0, 162, 64)
# the hall of the small chair: its floor is a slab, and behind it goes a well far down
piece('well', 36 * D, 60 * D, look.well); put('well', 162, 4, -8); piece('slab', 36 * D, 36 * D, look.body(77)); mass('far_wall', 198, 0, WIDE, HIGH, right=False)
book['hall'] = [162., 198., 64.]
stand('left', [(1, 0), (1, HIGH)]); stand('right', [(198, 20), (198, HIGH)])
piece('chair', 160, 164, look.chair); 
piece('strip_trunk', 3 * D, 4 * D, look.trunk); piece('cap', 56, 48, look.cap)
def flame(p, f):
    X, Y = w.xx - 12 - (f % 2) * 1.5 * (1 - w.yy / 30.), w.yy
    for r, c in ((9, 'd8541e'), (6, 'ffb648'), (3, 'fff0c0')): p.put((np.abs(X) < r * np.sin(np.pi * np.clip((Y - 2 - (9 - r) * 1.6) / (28. - (9 - r) * 1.6), 0, 1)) ** .8) & (Y < 30), c)
for f in range(2): piece(f'flame_{f}', 24, 32, lambda p: flame(p, f))
# x, floor, how tall, which one gets its wax (-1: runs off), how low it can burn, how fast, 1 = one of the stairs
book['candles'] = [36., 6, 15., -1., 2., 1.2, 0,   63., 6, 15., 2., 2., 1.2, 0,   66.2, 6, 2., 1., 2., 1.2, 0,
                   107., 6, 22., -1, 2., 2.5, 0,   112., 6, 29., -1, 2., 2.5, 0,   117., 6, 35., -1, 2., 2.5, 0,
                   131., 36, 6., -1, 1., .8, 1,   136., 36, 11., -1, 1., .8, 1,   141., 36, 16., -1, 1., .8, 1,   146., 36, 21., -1, 1., .8, 1,   151., 36, 26., -1, 1., .8, 1]
book['folk'] = ['Snuffer', 'Candle Bearer', 'Snuffer']; book['folk_at'] = [51., 6., 84., 18., 99., 6.]
book['stairs'] = [126., 36., 6.]                         # who crosses this line lights them all
book['things'] = [dict(kind='rest', id='wax_stairs', what='', x=123.6, y=36.)]
book['pool'] = [float(POOL[0]), float(POOL[1]), 6.]
json.dump(book, open((os.environ.get('WAX_OUT') or f'{ROOT}/Tools/art/pixel') + '/place_Wax.json', 'w'), indent=0); print(len(art), 'pictures')

if __name__ == '__main__':                               # what the camera will see, without Unity: Temp/places/Wax_<n>.png
    def view(cx, cy, n):
        o = Image.new('RGBA', (640, 360)); L, B = cx - 20, cy - 11.25; k = (cy - 11.25) / (HIGH - 22.5)
        for b in book['back']:
            im = art[b['name']]; y = -round((1 - k) * (b['h'] - 360)); sx = int(cx * D * (1 - b['follow'])) % b['w']; [o.alpha_composite(im, (max(0, dx), 0), (max(0, -dx), -y, min(b['w'], 640 - dx), min(b['h'], 360 - y))) for dx in (-sx, b['w'] - sx) if dx < 640]
        def lay(im, x, top, w_=None): dx, dy = round((x - L) * D), round((B + 22.5 - top) * D); a = Image.new('RGBA', o.size); a.paste(im, (dx, dy)); o.alpha_composite(a)
        C = book['candles']
        for i in range(0, len(C), 7):
            for t in range(0, int(C[i + 2]) + 4, 4): lay(art['strip_trunk'], C[i] - 1.5, C[i + 1] + C[i + 2] - t)
            lay(art['cap'], C[i] - 1.75, C[i + 1] + C[i + 2])
        for q in sorted(book['pieces'], key=lambda q: q['order']): lay(art[q['file']], q['at'][0], q['at'][1] + art[q['file']].height / D)
        o.convert('RGB').resize((1280, 720), 0).save(f'{ROOT}/Temp/places/Wax_{n}.png')
    for n, (x, y) in enumerate(((20, 11.25), (68, 17), (108, 24), (142, 44), (178, 70))): view(x, y, n)
