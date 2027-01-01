# The spark of a blow that counts double: the same light as Hit, two cuts through one another instead of one.      python3 hit_double.py -> HitDouble.png, .json, the line for Times.txt
import json, os, sys, numpy as np; from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); W, CX, CY = 101, 50, 50; A, B, C = (251, 244, 214), (255, 229, 138), (230, 216, 178); TIMES = (45, 50, 60, 70)
def pic(): i = Image.new('L', (W, W)); return i, ImageDraw.Draw(i)
def ray(d, a, l0, l1, w, c): a = np.deg2rad(a); u = np.array([np.cos(a), -np.sin(a)]); n = np.array([u[1], -u[0]]); o = np.array([CX, CY]); d.polygon([tuple(np.round(p)) for p in (o + u * l0 + n * w, o + u * l1, o + u * l0 - n * w)], fill=c)       # from thick to a point
def bits(d, L): [d.rectangle((CX + x, CY - y, CX + x + w - 1, CY - y + h - 1), fill=c) for x, y, w, h, c in L]
def f0():
    i, d = pic()
    for k, g in ((2, 1.8), (1, 0)): [ray(d, a, 0, l + g, w + g * .8, k) for a, l, w in ((12, 32, 4.6), (192, 25, 4), (62, 23, 4.4), (242, 20, 4), (122, 11, 3), (302, 11, 3))]; d.regular_polygon((CX, CY, 6.6 + g), 8, fill=k)
    return i
def f1():                                                   # hollow already: what was hit can be seen through it
    i, d = pic()
    for a, r0, r1, w in ((12, 16, 36, 2.1), (192, 14, 29, 1.9), (62, 13, 26, 2.), (242, 12, 23, 1.9), (122, 11, 16, 1.3), (302, 11, 16, 1.3)): ray(d, a, r0, r1, w, 1); ray(d, a, r0, r0 - 5, w * .8, 2)
    bits(d, ((20, 20, 3, 3, 2), (-25, 14, 3, 3, 1), (-9, -20, 3, 3, 2), (27, -5, 3, 3, 1), (-22, -10, 2, 2, 2), (3, 26, 2, 2, 1))); return i
def f2():
    i, d = pic()
    for a, r0, r1 in ((12, 29, 38), (192, 25, 31), (62, 23, 28), (242, 21, 26)): ray(d, a, r0, r1, 1.3, 1)
    bits(d, ((26, 21, 3, 3, 2), (-31, 15, 3, 3, 1), (-12, -25, 3, 3, 2), (33, -9, 3, 2, 1), (-28, -14, 2, 2, 2), (4, 29, 2, 2, 1), (17, -22, 2, 2, 1))); return i
def f3():
    i, d = pic(); bits(d, ((31, 18, 2, 2, 2), (-35, 13, 2, 2, 1), (-14, -30, 2, 2, 2), (38, -14, 2, 2, 1), (19, -28, 2, 2, 1), (-31, -19, 1, 2, 2))); return i
o = []; x = 0; im = Image.new('RGBA', (512, 64))
for k, f in enumerate((f0, f1, f2, f3)):
    a = np.array(f()); ys, xs = np.nonzero(a); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; a = a[y0:y1, x0:x1]; g = np.zeros(a.shape + (4,), 'u1'); g[a == 1] = A + (255,); g[a == 2] = B + (255,)
    if k == 0: g[a == 2] = C + (255,); e = a == 1; r = e & ~(np.roll(e, 1, 0) & np.roll(e, -1, 0)); core = np.hypot(*(np.mgrid[y0:y1, x0:x1] - np.array([CY, CX])[:, None, None])) ; g[e & (core > 7) & ~r & (core < 16)] = B + (255,)
    h, w = a.shape; im.paste(Image.fromarray(g), (x, 0)); o.append(dict(name=f'hit_{k}', x=int(x), y=0, w=int(w), h=int(h), px=float((CX - x0) / w), py=float((y1 - CY) / h))); x += w + 1
im.save(f'{H}/HitDouble.png', optimize=True); json.dump(dict(w=512, h=64, items=o), open(f'{H}/HitDouble.json', 'w')); print(x, [(q['w'], q['h']) for q in o], 'HitDouble hit', *TIMES)
