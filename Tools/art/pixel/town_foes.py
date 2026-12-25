# Who lives in the hanging town. The weaver bird: she hangs by her feet, wings shut like a coat, and the needle is her beak.
#   py -3 town_foes.py   -> Assets/Sprites/Pixel/Foes/Weaver.png, sheets/foes/Weaver.json, a look in Temp/small_foes/Weaver_look.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); CW, CH, PX, PY = 72, 72, 36, 10          # PX, PY: her feet, where the thread ends
D, M, L, B, S, K = '231521', '55304a', '9c6474', 'f0e4c8', 'b8a488', 'd8a84c'
def weaver(long=1., wide=1., neck=0., open_=0., side=0., eye='ff5a30', glint=False, wings=0):
    w.size(CW, CH); p = Pic(); x, y = PX, PY; end = y + 27 * long; X = lambda v: x + side * (v - y) / 40.             # side: how far she leans, long and wide: pulled thin or drawn up
    if wings:                                            # both wings out, beating: she has lost her balance
        for s in (-1, 1): q = p.poly(curve([(X(y + 10) + s * 5, y + 8), (X(y) + s * 20, y + 2 - 7 * wings), (X(y) + s * 31, y + 9 - 13 * wings), (X(y) + s * 22, y + 17 - 5 * wings), (X(y + 20) + s * 7, y + 21)]).tolist(), D if s > 0 else M); [p.line([(X(y + 12) + s * 8, y + 13), (X(y) + s * a, y + b - 9 * wings)], L if s < 0 else M) for a, b in ((27, 9), (22, 16))]; p.put(edge(q, 1), L)
    [p.line([(x, y - 2), (x + a, y + 6), (X(y + 12) + a * .6, y + 12)], K, 2) for a in (-4, 4)]
    p.poly([(X(y + 6) - 4, y + 9), (X(y + 6) + 4, y + 9), (x + 8, y - 6), (x + 3, y - 2), (x - 1, y - 8), (x - 6, y - 1)], D)
    W = 13 * wide; b = p.poly(curve([(X(y + 7) - 6, y + 7), (X(y + 7) + 6, y + 7), (X(y + 18) + W, y + 18 * long), (X(end) + 6, end), (X(end), end + 3), (X(end) - 6, end), (X(y + 18) - W, y + 18 * long), (X(y + 7) - 6, y + 7)]).tolist(), M); mid = x + side * (w.yy - y) / 40.
    p.put(b & (w.xx > mid + 4 * wide), D); [p.put(b & (np.abs((w.yy - y) + np.abs(w.xx - mid) * .7 - k * long) < .9), D) for k in (14, 21, 28)]; p.put(b & (np.abs(w.xx - mid) < .8 + open_), D); p.put(edge(b, 0, 1), L); p.put(edge(b, 0, 2) & b & (w.yy < y + 16), L)
    hy = end + 6 + neck; hx = X(hy); neck > 2 and p.line([(X(end), end), (hx, hy)], M, 6); h = np.hypot(w.xx - hx, w.yy - hy) < 6.4; p.put(h, B); p.put(h & (w.xx > hx + 2), S); p.put(h & (w.yy < hy - 4), M)
    bk = p.poly([(hx - 2.4, hy + 5), (hx + 2.4, hy + 5), (hx + side * .3, hy + 20)], K); p.put(bk & (w.xx > hx + .5), '8f6428'); p.put(bk & (w.yy > hy + 15), 'fff6dc'); p.put(np.hypot(w.xx - hx + 3, w.yy - hy) < 2.2, D); p.put((np.abs(w.xx - hx + 3) < 1) & (np.abs(w.yy - hy) < 1), eye)
    if glint: p.put((np.abs(w.xx - hx + 3) < 4) & (np.abs(w.yy - hy) < .6) | (np.abs(w.yy - hy) < 4) & (np.abs(w.xx - hx + 3) < .6), 'fff6dc')
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
MOVES = dict(hang=[dict(), dict(long=1.03, neck=1)], tell=[dict(long=.86, wide=1.18), dict(long=.80, wide=1.28, open_=1.5, eye='ffb347'), dict(long=.76, wide=1.34, open_=2.5, eye='fff6dc', glint=True), dict(long=.76, wide=1.30, open_=2.5, eye='fff6dc')],
    dive=[dict(long=1.18, wide=.66, neck=5, eye='fff6dc'), dict(long=1.22, wide=.60, neck=5, eye='ffb347')], stuck=[dict(wings=1., side=4), dict(wings=.2, side=1), dict(wings=-.5, side=-4), dict(wings=.3, side=-1)], climb=[dict(long=.9, wide=1.08), dict(long=1.04, wide=.94)])
F = [(f'{m}_{i}', weaver(**k)) for m, l in MOVES.items() for i, k in enumerate(l)]; C = 8; sheet = np.zeros((-(-len(F) // C) * CH, C * CW, 4), 'u1')
for i, (_, a) in enumerate(F): sheet[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/Weaver.png'); json.dump(dict(cw=CW, ch=CH, cols=C, px=PX, py=PY, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/Weaver.json', 'w'))
o = Image.new('RGB', im.size, (221, 138, 64)); o.paste(im, (0, 0), im); os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); o.resize((im.width * 3, im.height * 3), 0).save(f'{ROOT}/Temp/small_foes/Weaver_look.png'); print(len(F), im.size)
