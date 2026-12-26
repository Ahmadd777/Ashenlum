# The one who walks under the ice. It is he, picture for picture (Assets/Resources/Pixel/Hero.png), but what is black on him is moonlight on it, and its fire is cold.
# Before a blow its fire grows: that is how it can be read, because everything else about it is as small as he is.
#   py -3 other_self.py   -> Assets/Sprites/Pixel/Foes/OtherSelf.png, sheets/foes/OtherSelf.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from scipy import ndimage as nd
import worlds as w; from worlds import Pic, edge, curve
from street_foes import out, spark, ROOT
CW, CH, BX, BY = 144, 124, 66, 88
SRC = np.asarray(Image.open(f'{ROOT}/Assets/Resources/Pixel/Hero.png').convert('RGBA')); ITEMS = {i['name']: i for i in json.load(open(f'{ROOT}/Tools/art/pixel/Hero.json'))['items']}
DARK, MID, LIT, RIM, LINE = '1c3f96', '3468cc', '7db6ff', 'c4e4ff', '0a1236'; BONE, BONED = 'eefaff', '9cc0ea'; FIRE = ('2f6cff', '58b4ff', 'b8f0ff', 'ffffff'); SWEEP = ('5aa8ff', 'b8ecff', 'ffffff'); WARM = ('e0601c', 'f7a02c', 'ffd86a', 'fff6d0')
def disc(x, y, r): return np.hypot(w.xx - x, w.yy - y) < r
def flame(p, x, y, h, lean, wd, c, k=0):                 # a tongue of cold fire: outside dark, inside white
    for f, col in ((1., c[0]), (.72, c[1]), (.46, c[2]), (.22, c[3])):
        L = h * f; q = curve([(x, y), (x + lean * L * .4 + 2 * np.sin(k), y - L * .5), (x + lean * L, y - L)]); n = len(q)
        for i, (a, b) in enumerate(q): t = i / (n - 1.); r = wd * f ** .6 * (np.sin(np.pi * min(1, .28 + t * .72)) ** .8) * (1 - t * .35); p.put(disc(a + 1.4 * np.sin(t * 7 + k * 2) * t, b, max(.7, r)), col)
def him(frame, fire=0., lean=-.3, wd=5., glint=None, warm=False, eye='ffffff', arc=None, lower=0, low=False, k=0):
    w.size(CW, CH); p = Pic(); xx, yy = w.xx, w.yy; i = ITEMS[frame]; a = SRC[i['y']:i['y'] + i['h'], i['x']:i['x'] + i['w']]; ox, oy = int(round(BX - i['px'] * i['w'])), int(round(BY - 14 - (1 - i['py']) * i['h'])) + 1 + lower
    q = np.zeros((CH, CW, 4), 'u1'); q[oy:oy + i['h'], ox:ox + i['w']] = a; R, G, B = (q[..., c].astype(int) for c in range(3)); on = q[..., 3] > 0; lum = R + G + B
    f = on & (R > 170) & (B < 130) & (R - B > 80); far = np.hypot(xx - BX, yy - BY + 14) > 17; sw = on & (lum > 480) & far & ~f; bone = on & (lum > 430) & ~sw & ~f; body = on & ~f & ~sw & ~bone; F = WARM if warm else FIRE
    ys, xs = np.where(bone if bone.any() else on); hx, hy = xs.min() + 2, ys.min() + 1
    if fire > 0: flame(p, hx + 1, hy + 4, fire, lean, wd, F, k)
    if arc:                                              # a sickle of frost, twice as far as his: from angle, to angle, radius
        a0, a1, r0, th = arc; an = np.rad2deg(np.arctan2(yy - BY + 15, xx - BX)); r = np.hypot(xx - BX, yy - BY + 15); u = np.clip((an - a0) / (a1 - a0), 0, 1); m = (an > min(a0, a1)) & (an < max(a0, a1)) & (r < r0) & (r > r0 - th * np.sin(np.pi * np.clip(u, .02, .98)) ** .7); p.put(m, SWEEP[0]); p.put(m & (r > r0 - th * .62 * np.sin(np.pi * u)), SWEEP[1]); p.put(m & (r > r0 - th * .28 * np.sin(np.pi * u)), SWEEP[2])
    p.put(sw, SWEEP[1]); p.put(sw & (lum > 690), SWEEP[2]); p.put(body, MID); p.put(body & (lum < 75), DARK); p.put(body & (lum > 215), LIT)
    e = nd.binary_dilation(body | bone) & ~(p.m | on); p.put(e, LINE); solid = body & ~nd.binary_erosion(body | bone | f, structure=np.array([[0, 0, 0], [0, 1, 1], [0, 1, 0]], bool)); top = body & edge(body | bone | f, 1); p.put(top, RIM)
    if not low: p.put(f, F[0]); p.put(f & (R + G > 330), F[1]); p.put(f & (R + G > 420), F[2])
    p.put(bone, BONED if low else BONE); p.put(bone & (lum < 600), '7ea6d8'); d = np.abs(xx - hx - 6) + np.abs(yy - hy - 5); hole = on & (lum < 150) & (np.abs(xx - hx - 8) < 6) & (np.abs(yy - hy - 4) < 5) & nd.binary_dilation(bone, iterations=2); p.put(hole, LINE)
    if hole.any(): a, b = np.where(hole); p.put((np.abs(xx - int(np.median(b))) < 1) & (np.abs(yy - int(np.median(a))) < 1), 'ffb04a' if warm else eye)
    glint and spark(p, hx + glint[0], hy + glint[1], glint[2]); return out(p)
N = lambda n, r, **k: [dict(frame=f'{n}_{i}', k=i, **k) for i in r]
OTHER = dict(idle=N('idle', range(6), fire=13), run=N('run', range(8), fire=10, lean=-1.2, wd=4.4),
    tell=[dict(frame='strike_0', fire=20), dict(frame='strike_1', fire=30, wd=6, k=1), dict(frame='strike_1', fire=40, wd=7, k=2, glint=(-14, 8, 9))],
    cut=[dict(frame='strike_2', fire=16, lean=-.9, arc=(-150, 24, 40, 11)), dict(frame='strike_3', fire=13, lean=-1, arc=(-70, 40, 42, 8), k=1), dict(frame='strike_5', fire=8, k=2), dict(frame='strike_6', fire=8, k=3)],
    tell2=[dict(frame='strike2_0', fire=26, wd=6), dict(frame='strike2_1', fire=34, wd=7, k=1, glint=(-22, 14, 8))],
    cut2=[dict(frame='strike2_2', fire=14, lean=-.9, arc=(60, -62, 42, 11)), dict(frame='strike2_3', fire=12, lean=-.9, arc=(12, -100, 42, 8), k=1), dict(frame='strike2_5', fire=8, k=2), dict(frame='strike2_6', fire=8, k=3)],
    low=[dict(frame='jump_7', fire=18, lean=-.8), dict(frame='jump_7', fire=28, lean=-1.2, wd=6, k=1), dict(frame='jump_7', fire=32, lean=-1.1, wd=7, k=2, glint=(12, -7, 9))],
    dash=[dict(frame='dash_1', fire=20, lean=-1.9, wd=5), dict(frame='dash_2', fire=22, lean=-1.9, wd=5, k=2)], brake=[dict(frame='dash_3', fire=10, lean=-.8), dict(frame='jump_8', fire=9)],
    leap=[dict(frame='jump_1', fire=16, lean=-.2), dict(frame='jump_2', fire=16, lean=-.4, k=1)], hang=[dict(frame='down_0', fire=28, wd=6), dict(frame='down_1', fire=36, wd=7, k=1, glint=(20, -8, 9))], dive=[dict(frame='down_3', fire=30, lean=.1, wd=6), dict(frame='down_4', fire=32, lean=.05, wd=6, k=2)],
    burst=[dict(frame='up_2', fire=14, arc=(-10, -150, 42, 12)), dict(frame='up_3', fire=13, arc=(-60, -172, 44, 9), k=1), dict(frame='up_4', fire=12, k=2)], fall=[dict(frame='jump_5', fire=22, lean=0), dict(frame='jump_6', fire=22, lean=.05, k=2)], land=[dict(frame='jump_7', fire=14), dict(frame='jump_8', fire=11)],
    spent=[dict(frame='kneel_1', fire=5), dict(frame='kneel_2', fire=6, k=2), dict(frame='kneel_1', fire=4, k=3)], stagger=[dict(frame='hurt_1', fire=8, lower=-2), dict(frame='hurt_2', fire=6), dict(frame='kneel_1', fire=5)],
    knock=[dict(frame='up_1', fire=14, k=1), dict(frame='up_5', fire=22, k=2, wd=6), dict(frame='up_2', fire=12, arc=(-60, -120, 38, 8))], cry=[dict(frame='strike_1', fire=34, wd=8), dict(frame='up_5', fire=46, wd=9, k=1, glint=(6, 4, 8))],
    kneel=[dict(frame='dead_1', low=False, fire=5), dict(frame='dead_2', low=True), dict(frame='dead_2', low=True, k=1)], warm=[dict(frame='kneel_2', warm=True, fire=6, wd=3.6), dict(frame='kneel_3', warm=True, fire=12), dict(frame='kneel_4', warm=True, fire=20, wd=6), dict(frame='idle_0', warm=True, fire=16)], whole=N('idle', range(6), fire=13, warm=True), dead=[dict(frame='dead_2', low=True)])
if __name__ == '__main__':
    F = [(f'{m}_{i}', him(**k)) for m, l in OTHER.items() for i, k in enumerate(l)]; C = 12; sheet = np.zeros((-(-len(F) // C) * CH, C * CW, 4), 'u1')
    for n, a in F: e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', n)
    for i, (_, a) in enumerate(F): sheet[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/OtherSelf.png'); json.dump(dict(cw=CW, ch=CH, cols=C, px=BX, py=BY, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/OtherSelf.json', 'w'))
    o = Image.new('RGB', im.size, (22, 39, 90)); o.paste((206, 212, 220), (0, CH * 2, im.width, CH * 4)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/small_foes/OtherSelf_look.png'); print(len(F), im.size)
