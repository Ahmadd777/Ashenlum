# The needle (Docs/regions/Swift.md): the hardest way up in the game inside of it, and on its top a bare round of stone over the clouds, with a moon as big as a town. Try-out, nothing leads here yet.
#   py -3 swift.py -> Places/Swift, place_Swift.json    then in Unity: Ashenlum/Places/The top of the needle      SWIFT_OUT=folder draws it there instead
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic
from street_foes import ROOT
D, WIDE, HIGH, TOP, L, R = 16, 56, 204, 182, 8, 48; O = os.environ.get('SWIFT_OUT'); OUT = O or f'{ROOT}/Assets/Sprites/Pixel/Places/Swift'; os.makedirs(OUT, exist_ok=True); art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[25., 6.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[dict(name='Nobody Lands Here', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])], thorns=[], perches=[], road=[0., 0.], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[float(x), float(y)], order=order, follow=0.))
def back(name, W, H, follow, fn): piece(name, W, H, fn); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))
def heads(p, y0, cs, sd, step=44, lo=14, hi=42):         # clouds: round heads in rows, each row darker and nearer; runs on at both sides
    g = np.random.default_rng(sd)
    for i, c in enumerate(cs):
        for x in range(0, w.W, step):
            r = g.integers(lo, hi); cx, cy = x + g.integers(-14, 14), y0 + i * 17 + g.integers(-5, 7)
            for o in (-w.W, 0, w.W): p.put(np.hypot(w.xx - cx - o, (w.yy - cy) * 1.15) < r, c)
        p.put(w.yy > y0 + i * 17 + 6, c)
def night(p):
    y = w.yy + 5 * np.sin(w.xx / w.W * 2 * np.pi * 2)
    for t, c in ((-99, '2b3564'), (70, '37447a'), (140, '475792'), (215, '6272a8'), (290, '8590bc'), (350, 'a9a8c4')): p.put(y >= t, c)
    g = np.random.default_rng(3)
    for _ in range(70): x, yy = g.integers(4, w.W - 4), g.integers(4, 200); p.put((np.abs(w.xx - x) + np.abs(w.yy - yy)) < 1.2, 'c8cfe8')
    mx, my = 330, 190; r = np.hypot(w.xx - mx, w.yy - my)
    for q, c in ((168, '56659c'), (150, '7482b2'), (132, 'ece4d4')): p.put(r < q, c)
    p.put((r < 132) & (np.hypot(w.xx - mx + 26, w.yy - my + 22) > 128), 'd2c6c0')
    for x, y, q in ((-50, -30, 24), (20, -70, 14), (46, 6, 32), (-20, 52, 19), (-84, 26, 11)): e = np.hypot(w.xx - mx - x, w.yy - my - y); p.put(e < q, 'd2c6c0'); p.put((e < q) & (np.hypot(w.xx - mx - x - 3, w.yy - my - y - 3) < q - 2), 'dcd2c8')
def needles(p):
    for x, top, wd in ((90, 210, 13), (210, 280, 9), (560, 170, 16), (700, 290, 10), (900, 235, 12), (1080, 300, 8)):
        half = wd * np.clip((w.yy - top) / 150., .12, 1.4); m = (np.abs(w.xx - x) < half) & (w.yy > top); p.put(m, '4a5688'); p.put(m & (w.xx < x - half * .35), '6f7cae')
    heads(p, 372, ('8c95be', '6c78a8'), 5)
def sea(p): heads(p, 330, ('5a669a', '465182', '353f6c'), 8, 50, 18, 50)
back('back_0', 640, 480, 1., night); back('back_1', 1280, 480, .85, needles); back('back_2', 1600, 480, .62, sea)
def stone(p):
    g = np.random.default_rng(2); x, y = w.xx, w.yy; edge = 5 * np.sin(y / 19.) + 3 * np.sin(y / 7.) + y * .10; m = (x > edge) & (x < w.W - 1 - edge)
    row = np.floor((y - 7) / 15.).astype(int); off = (row % 2) * 17; tone = g.random((40, 80))[np.clip(row, 0, 39), ((x + off) // 34).astype(int) % 80]
    p.put(m, '4c4a68'); p.put(m & (tone > .62), '56547a'); p.put(m & (tone < .2), '413f5c'); p.put(m & (((y - 7) % 15 < 1) | ((x + off) % 34 < 1)), '302d48'); p.put(m & (y > 78), '363350'); p.put(m & (y > 112), '262440')
    p.put(m & (y < 8), '8e8cae'); p.put(m & (y < 3), 'cfcbdc'); p.put(m & (y == 8), '302d48')
    for i in range(16): cx = g.integers(20, w.W - 20); p.line([(cx, 9), (cx + g.integers(-5, 6), 15 + g.integers(0, 12))], '302d48', 1)
def horn(p):                                             # what is left of the wall: two broken horns that keep him on the stone
    x, y = w.xx, w.yy; m = np.abs(x - w.W / 2) < 9 + y * .035 + 2 * np.sin(y / 11.); m &= y > 12 + 9 * np.abs(np.sin(x * .5)); p.put(m, '4c4a68'); p.put(m & (x < w.W / 2 - 4), '7674a0'); p.put(m & (x > w.W / 2 + 5), '363350'); p.put(m & (y % 26 < 1), '302d48')
def holed(p):                                            # the way out: a hole in the stone right over the shaft, with a dark rim
    stone(p); a, b = (22 - L + 2) * D, (34 - L + 2) * D; x = w.xx; p.put(p.m & (x >= a - 5) & (x < b + 5), '302d48'); p.put(p.m & (x == a - 5), '8e8cae'); p.m &= ~((x >= a) & (x < b))
piece('stone', (R - L + 4) * D, 8 * D, holed); put('stone', L - 2, TOP - 8, 1)
piece('horn', 44, 20 * D, horn); put('horn', L - 2.4, TOP - .3, 2); put('horn', R - .35, TOP - .3, 2)
# THE ROAD. A shaft in the needle, 12 wide. free: where the wall can be held (side, low, high); everything else on the walls is thorn.
SL, SR, FOOT = 22, 34, 6
free = [(1, 9, 14), (-1, 14, 18.5), (1, 19.5, 23.5), (-1, 25, 29), None, (1, 37, 41), (-1, 42.5, 46), (1, 48, 51), (-1, 53.5, 56.5), (1, 129, 133), (-1, 134.5, 138)]
rests = [(24, 30, 32.), (29, 34, 60.)]                                  # a perch in the middle of the way: left, right, height
def wall(side):
    def draw(p):
        g = np.random.default_rng(4 + side); y, x = w.yy, w.xx; face = w.W - 1 - x if side < 0 else x; row = np.floor(y / 15.).astype(int); off = (row % 2) * 17
        tone = g.random((120, 60))[np.clip(row, 0, 119), ((x + off) // 34).astype(int) % 60]; m = x >= 0
        p.put(m, '3d3b58'); p.put(m & (tone > .62), '464466'); p.put(m & (tone < .2), '34324e'); p.put(m & ((y % 15 < 1) | ((x + off) % 34 < 1)), '262440')
        p.put(m & (face > 70), '2c2a44'); p.put(m & (face > 150), '232138')
        h = (TOP - 8) * D
        for f in free:
            if f is None or f[0] != side: continue
            a, b = h - f[2] * D, h - f[1] * D; q = (face < 12) & (y >= a) & (y < b); p.put(q, '8e8cae'); p.put(q & (face < 3), 'e6e2ee'); p.put(q & (face >= 11), '302d48'); p.put(q & ((y - a) % 15 < 1), '6a6890')      # where he can hold on it is worn smooth and pale
    return draw
piece('wall_l', SL * D, (TOP - 8) * D, wall(-1)); put('wall_l', 0, 0, 1); piece('wall_r', (WIDE - SR) * D, (TOP - 8) * D, wall(1)); put('wall_r', SR, 0, 1)
piece('foot', (SR - SL) * D, FOOT * D, stone); put('foot', SL, 0, 1)
def thorns(n, side):                                     # black, with a red point: long ones and short ones, never level
    def draw(p):
        g = np.random.default_rng(n)
        for i in range(0, w.H, 6):
            k = g.integers(9, 19); y = i + 3 + g.integers(-1, 2); a, b = ((0, y - 4), (0, y + 4)) if side < 0 else ((w.W - 1, y - 4), (w.W - 1, y + 4)); t = (k, y + g.integers(-3, 4)) if side < 0 else (w.W - 1 - k, y + g.integers(-3, 4))
            p.poly([a, t, b], '14101e'); p.line([a, t], '5a5480', 1); p.put(np.hypot(w.xx - t[0], w.yy - t[1]) < 2.2, 'e02c34')
    return draw
def thorn(side, lo, hi):
    n = f'thorn_{len(book["thorns"])}'; piece(n, 20, (hi - lo) * D, thorns(len(book['thorns']) + 1, side)); x = SL if side < 0 else SR - 20 / D
    book['thorns'].append(dict(file=n, at=[x, float(lo)], box=[(SL if side < 0 else SR - .75), lo + .15, (SL + .75 if side < 0 else SR), hi - .15], to=[], round=0., ahead=0., pogo=False))
BALLS, WIND, END = 88., 124., 172.
for side in (-1, 1):
    y = 10. if side < 0 else FOOT + 1.
    for f in sorted([f for f in free if f and f[0] == side], key=lambda f: f[1]):
        if f[1] - y > .4: thorn(side, y, f[1])
        y = f[2]
    thorn(side, y, END)
def ledge(p): m = w.yy < 14 - 5 * np.abs(np.sin(w.xx * .21)) * (w.yy > 6); p.put(m, '4c4a68'); p.put(m & (w.yy < 4), 'cfcbdc'); p.put(m & (w.yy == 4), '302d48')
for i, (a, b, y) in enumerate(rests): piece(f'ledge_{i}', (b - a) * D, 16, ledge); put(f'ledge_{i}', a, y - 1, 1); book['solids'].append(dict(name=f'rest {i}', line=[float(a), float(y), float(b), float(y)], through=True, closed=False)); book['perches'].append(dict(x=(a + b) / 2., y=float(y), wide=float(b - a), first=False, top=False))
book['perches'].insert(0, dict(x=25., y=float(FOOT), wide=4., first=True, top=False))
def plume(p):                                            # his own: black, a hot edge, big enough to be counted from the ground
    for i in range(20): t = i / 19.; h = 3.6 * np.sin(np.pi * min(1, t * .88 + .14)); p.put((np.abs(w.xx - 2 - i) < .6) & (np.abs(w.yy - 6 + t * 2) < h + 1), 'ff8a3c')
    for i in range(20): t = i / 19.; h = 3.6 * np.sin(np.pi * min(1, t * .88 + .14)); p.put((np.abs(w.xx - 2 - i) < .6) & (np.abs(w.yy - 6 + t * 2) < h), '1c1626')
    p.line([(1, 6), (21, 4)], 'ffd08a', 1)
piece('feather', 24, 12, plume)
# STRETCH TWO. Balls of thorn that go to and fro. Struck from above they throw him up; touched they end it. Each is 4.1 higher than the last: one bounce just clears the next, a second jump throws him into the one after (played 2026-12-28: 2 falls, before that 44).
def ball(p):
    g = np.random.default_rng(9); c = 18.
    for i in range(22): a = i / 22. * 2 * np.pi; r = 13 + g.integers(0, 4); q = (c + np.cos(a) * r, c + np.sin(a) * r); b = [(c + np.cos(a + d) * 9, c + np.sin(a + d) * 9) for d in (-.17, .17)]; p.poly([b[0], q, b[1]], '14101e'); p.put(np.hypot(w.xx - q[0], w.yy - q[1]) < 1.9, 'e02c34')
    r = np.hypot(w.xx - c, w.yy - c); p.put(r < 10, '14101e'); p.put((r < 7.6) & (w.xx + w.yy < 2 * c - 3), '3a3458'); p.put((r < 3), 'ff8a3c'); p.put(r < 1.6, 'fff0c8')
piece('ball', 36, 36, ball)
def blade(x0, x1, y, round_, ahead): r = 36 / D / 2; book['thorns'].append(dict(file='ball', at=[x0 - r, y - r], box=[x0 - .62, y - .62, x0 + .62, y + .62], to=[float(x1), float(y)], round=round_, ahead=ahead, pogo=True))
blade(28, 28, 65.3, 0., 0.); blade(26, 31, 69.4, 2.6, 0.); blade(31, 25, 73.5, 2.3, .15); blade(25.5, 30.5, 77.6, 1.9, .4); blade(30, 26, 81.7, 1.6, .1)
# the last ledge and the way out onto the stone: a slit in the roof on the left
piece('ledge_top', 5 * D, 16, ledge)
def shelf(n, a, b, y): put('ledge_top', a, y - 1, 1) if n != 'slab' else None; book['solids'].append(dict(name=n, line=[float(a), float(y), float(b), float(y)], through=True, closed=False))
shelf('balls end', SR - 5, SR, BALLS); book['perches'].append(dict(x=SR - 2.5, y=BALLS, wide=4., first=False, top=False))
# STRETCH THREE. The wind turns (SwiftWind). Slabs just wide enough to stand on, left and right by turns, and nowhere to rest: with the wind he flies over, against it he hangs in the air and falls.
def slab(p): m = w.yy < 9 - 3 * np.abs(np.sin(w.xx * .3)); p.put(m, '4c4a68'); p.put(m & (w.yy < 3), 'ffe6c0'); p.put(m & (w.yy == 3), '302d48')
slabs = [(24.2, 26.8, 93.), (29.4, 31.8, 98.2), (24.2, 26.6, 103.4), (29.6, 31.8, 108.6), (24.2, 26.4, 113.8), (29.6, 31.8, 119.)]
for i, (a, b, y) in enumerate(slabs): piece(f'slab_{i}', round((b - a) * D), 12, slab); put(f'slab_{i}', a, y - .75, 1); shelf('slab', a, b, y)
book['wind'] = [BALLS + 1.5, WIND + .4, SL + .75, SR - .75]
shelf('wind end', SL, SL + 5, WIND); book['perches'].append(dict(x=SL + 2.5, y=WIND, wide=4., first=False, top=False))
# STRETCH FOUR. All of it, once, and the tower falls behind him (SwiftRuin): two walls, two balls, two slabs in the wind. The ledges between are no perches: whoever falls starts at 124 again.
shelf('walls end', SR - 5, SR, 141.5); blade(28, 28, 146.8, 0., 0.); blade(26, 31, 150.9, 2.4, 0.); shelf('balls end 2', SR - 5, SR, 157.2)
for i, (a, b, y) in enumerate([(24.2, 26.8, 162.2), (29.4, 31.8, 167.2)]): piece(f'slab_{i + 6}', round((b - a) * D), 12, slab); put(f'slab_{i + 6}', a, y - .75, 1); shelf('slab', a, b, y)
book['wind2'] = [158.7, END + .4, SL + .75, SR - .75]; book['ruin'] = [WIND, END]
def heap(p):                                             # what has broken: blocks on end, black below, a hot red line where they grind
    g = np.random.default_rng(12); p.put(w.yy > 40, '1c1a2e')
    for r in range(4):
        for i in range(11):
            cx, cy, s, t = i * 19 + g.integers(-6, 7), 14 + r * 13 + g.integers(-5, 6), g.integers(9, 14), g.random() * 1.6; c, n = np.cos(t), np.sin(t)
            q = [(cx + (u * c - v * n) * s, cy + (u * n + v * c) * s * .8) for u, v in ((-1, -.7), (1, -.7), (1, .7), (-1, .7))]; p.poly(q, ('56547a', '464466', '34324e', '232138')[r]); p.line([q[0], q[1]], 'e02c34' if r == 0 else '6a6890', 2 if r == 0 else 1)
piece('heap', 12 * D, 26 * D, heap)
def brick(p): p.put((w.xx > 0) & (w.xx < 13) & (w.yy > 0) & (w.yy < 8), '34324e'); p.put((w.xx > 0) & (w.xx < 13) & (w.yy == 1), '6a6890')
piece('brick', 14, 9, brick)
piece('lid', 12 * D, 16, ledge); put('lid', SL, TOP - 1, 1)
shelf('last', SL, SL + 5, END); book['perches'].append(dict(x=SL + 2.5, y=END, wide=4., first=False, top=True))
book['road'] = [0., END + 1.]
for n, q in (('left', [(SL, TOP), (SL, FOOT), (SR, FOOT), (SR, TOP)]), ('stone l', [(L, HIGH), (L, TOP), (SL, TOP)]), ('stone r', [(SR, TOP), (R, TOP), (R, HIGH)]), ('lid', [(SL, TOP), (SR, TOP)])):
    book['solids'].append(dict(name=n, line=[float(v) for a in q for v in a], through=n == 'lid', closed=False))
book['swift'] = [float(L), float(R), float(TOP)]
# In from the sky and out again. The arch is on the left: whoever runs to the first wall does not run out. The rope is only there once he has landed.
def arch(p): d = np.hypot((w.xx - 14) / 13., np.minimum(0, w.yy - 15) / 14.) < 1; p.put(d, '8e8cae'); q = np.hypot((w.xx - 14) / 10., np.minimum(0, w.yy - 15) / 11.) < 1; p.put(q, '0f0d1a'); p.put(q & (w.yy > 40), '241c34')
def rope(p):
    x = 12 + 2 * np.sin(w.yy / 14.); p.put(np.abs(w.xx - x) < 1.6, 'c8b48a'); p.put((np.abs(w.xx - x) < 1.6) & (w.yy % 5 < 2), '7a6448'); p.poly([(13, 6), (30, 11), (13, 18)], 'd62430'); p.poly([(13, 14), (24, 14), (13, 18)], '8a1626')
piece('arch', 28, 52, arch); put('arch', SL - .3, FOOT, 1); piece('rope', 32, 72, rope); book['rope'] = [R - 1.8, float(TOP)]
book['doors'] = [dict(name='Out', id='Swift_1', to='Sky', target='Spires_4', at=[25., FOOT + .9], offset=[-2.8, .3], size=[.4, 2.4]), dict(name='Down', id='Swift_2', to='Sky', target='Spires_4', at=[R - 4., TOP + .9], offset=[3., 1.], size=[.6, 4.])]
json.dump(book, open((O or f'{ROOT}/Tools/art/pixel') + '/place_Swift.json', 'w'))
o = Image.new('RGBA', (WIDE * D, HIGH * D), (55, 68, 122, 255))
for q in sorted(book['pieces'] + [dict(file=t['file'], at=t['at'], order=2) for t in book['thorns']], key=lambda q: q['order']): im = art[q['file']]; o.alpha_composite(im, (max(0, int(q['at'][0] * D)), max(0, HIGH * D - int(q['at'][1] * D) - im.height)))
os.makedirs(f'{ROOT}/Temp/places', exist_ok=True); o.convert('RGB').save(f'{ROOT}/Temp/places/Swift.png'); print(len(art), 'pictures')
