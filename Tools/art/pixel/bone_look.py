# How the bird of bones looks: one picture, 640x360, before anything is built. Bone is nearly white, the night is crimson, orange is only marrow and fire.
#   py -3 bone_look.py     -> Temp/worlds/bones.png
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import worlds as w
from worlds import Pic, noise, curve
NEAR = ('3a2438', '6b4a58', 'a08088', 'cdb4a6', 'ecdcc4', 'fff6e0'); MID = ('2c1430', '43203e', '5e2f4c', '7a4258', '945a66', 'a86e72'); FAR = ('30112c', '3b1632', '481c39', '54233f', '5f2a45', '6a324b')
def spline(p, n=260):
    p = np.array(p, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; from scipy.interpolate import CubicSpline as C; s = np.linspace(0, t[-1], n); return np.c_[C(t, p[:, 0])(s), C(t, p[:, 1])(s)]
def bone(p, pts, r, tones=NEAR, seed=1, light=(-.55, -.84), crack=True, dark=1.):
    """a round bone along a curve; r = how thick, at even places along it"""
    q = spline(pts); R = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(r)), r); d, i = cKDTree(q).query(np.c_[w.xx.ravel(), w.yy.ravel()]); d = d.reshape(w.H, w.W); i = i.reshape(w.H, w.W); k = R[i]
    m = d < k; nx = (w.xx - q[i, 0]) / np.maximum(k, .1); ny = (w.yy - q[i, 1]) / np.maximum(k, .1); nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1)); l = nx * light[0] + ny * light[1] + nz * .42
    n = noise(14, 2, seed); v = np.clip(2.6 + l * 2.6 + (n - .5) * .7, 0, 5) * dark; v = np.round(v).astype(int); [p.put(m & (v == c), tones[c]) for c in range(6)]
    if crack:                                                       # long cracks run with the bone
        g = np.random.default_rng(seed)
        for _ in range(max(1, len(pts) // 2)):
            a = int(g.integers(20, 200)); L = int(g.integers(18, 50)); o = g.uniform(-.4, .5); z = q[a:a + L]; nrm = np.gradient(q, axis=0)[a:a + L]; nrm = np.c_[-nrm[:, 1], nrm[:, 0]] / np.hypot(*nrm.T)[:, None]; z = z + nrm * (o * R[a:a + L, None] + np.cumsum(g.normal(0, .25, len(z)))[:, None]); [p.put(m & (w.xx == int(x)) & (w.yy == int(y)), tones[1]) for x, y in z]
    return m
def vertebra(p, x, y, s, tones, seed, lit=False):                    # seen from the front: a body with a waist, two wings, the hole in the middle where the marrow is
    for f in (-1, 1): bone(p, [(x + f * 16 * s, y - 3 * s), (x + f * 32 * s, y - 9 * s), (x + f * 46 * s, y - 5 * s)], [8 * s, 5 * s, 6.5 * s], tones, seed + f, crack=False)
    X, Y = (w.xx - x) / s, (w.yy - y) / s; W = 21 + 4 * (np.abs(Y) / 15.) ** 2.; m = (np.abs(X) < W) & (np.abs(Y) < 15) & ~((np.abs(X) > W - 3) & (np.abs(Y) > 13)); n = noise(12, 2, seed); v = np.round(np.clip(3.1 - X / 13. - Y / 14. + (n - .5) * 1.2, 0, 5)).astype(int); [p.put(m & (v == c), tones[c]) for c in range(6)]
    p.put(m & (Y < -12.4), tones[5]); p.put(m & (Y > 12.6), tones[0]); h = (X / 9) ** 2 + (Y / 7.5) ** 2; p.put(h < 1, tones[0])
    if lit: p.put(h < .8, '7a2418'); p.put(h < .5, 'd8541e'); p.put((h < .22), 'ffb648')
def flames(p, y0, seed, cols, big=1.):
    x = w.xx[0]; g = np.random.default_rng(seed); top = np.full(w.W, float(y0))
    for _ in range(int(w.W / 13 / big)):
        c = g.uniform(-10, w.W + 10); a = g.uniform(8, 17) * big; hh = g.uniform(8, 34) * big; b = g.uniform(-.5, .5) * a; u = (x - c) / a; top = np.minimum(top, y0 - hh * np.clip(1 - np.abs(u - .35 * np.sign(b) * (1 - np.abs(u))), 0, 1) ** 1.7)
    p.put(w.yy > top[None], cols)
def draw():
    w.size(640, 360); p = Pic('240c28'); Y = w.yy; X = w.xx; n = noise(90, 3, 3); n2 = noise(46, 2, 9)
    for a, c in ((0, '2a0e2c'), (.2, '360f30'), (.4, '461334'), (.58, '5a1936'), (.74, '742238'), (.88, '94303a')): p.put(Y / 360. + (n - .5) * .30 > a, c)
    for _, (sx, sy) in enumerate(np.random.default_rng(5).integers(0, (640, 130), (34, 2))): p.put((X == sx) & (Y == sy), 'c98a9a')
    # far away: the neck goes up in a bow and ends in the skull, against the night
    nk = spline([(60, 420), (40, 300), (96, 190), (190, 120), (290, 84), (392, 66)], 34)
    for i, (x, y) in enumerate(nk): s = .95 - i * .012; bone(p, [(x - 13 * s, y + 9 * s), (x, y), (x + 9 * s, y - 14 * s)], [5 * s, 11 * s, 4 * s], FAR, i, crack=False)
    bone(p, [(392, 60), (424, 54), (452, 62)], [22, 27, 17], FAR, 4, crack=False); bone(p, [(446, 62), (492, 74), (520, 98)], [15, 9, 1.5], FAR, 5, crack=False); bone(p, [(436, 80), (470, 90), (494, 106)], [6, 4, 1], FAR, 6, crack=False)
    e = np.hypot((X - 436) / 1.15, Y - 56); p.put(e < 8, '240c28'); p.put(e < 3.2, 'f07a30'); [bone(p, [(396 - 6 * k, 42 - 3 * k), (376 - 13 * k, 24 - 7 * k), (350 - 20 * k, 20 - 8 * k)], [4, 3, .8], FAR, 7 + k, crack=False) for k in range(3)]
    # middle: his spine, and ribs that close to both sides
    for k in range(6):
        y = -26 + k * 74
        for f in (-1, 1): bone(p, [(330 + f * 20, y), (330 + f * 120, y - 20), (330 + f * 214, y + 22), (330 + f * 256, y + 96), (330 + f * 246, y + 150)], [8, 8, 7.5, 6, 3], MID, 20 + k, crack=False)
    for k in range(11): vertebra(p, 330 + 3 * np.sin(k), -10 + k * 37, 1.0, MID, 40 + k, lit=k in (3, 8))
    # near: what he stands on. The upper side is flat enough to land on, and always the lightest thing in the picture
    bone(p, [(-20, 262), (60, 254), (150, 256), (226, 262), (262, 276)], [15, 13, 12, 10, 7], NEAR, 60)
    bone(p, [(400, 206), (440, 198), (540, 196), (660, 188)], [7, 10, 13, 16], NEAR, 61)
    bone(p, [(172, 134), (216, 122), (300, 120), (352, 126)], [6, 9, 9, 6], NEAR, 62)
    bone(p, [(-14, 400), (4, 300), (16, 180), (10, 60), (-12, -30)], [17, 19, 18, 17, 15], NEAR, 63, dark=.72); bone(p, [(654, 420), (632, 300), (622, 120), (646, -30)], [19, 19, 18, 17], NEAR, 64, dark=.72)
    # the knot of marrow at the end of his rib: the bone is broken open there
    kx, ky = 236, 252; r = np.hypot(X - kx, Y - ky) + 3 * noise(6, 1, 2); p.put(r < 15, NEAR[1]); p.put(r < 12.5, '8a2a1c'); p.put(r < 10, 'd8541e'); p.put(r < 7, 'f8922e'); p.put(r < 4.5, 'ffe08a')
    for k, (a, L) in enumerate(((-2.6, 20), (-1.2, 17), (-.3, 22), (2.7, 24))): p.line([(kx + 11 * np.cos(a), ky + 8 * np.sin(a)), (kx + L * np.cos(a + .2), ky + L * .8 * np.sin(a + .2))], 'd8541e')
    glow = np.hypot(X - kx, Y - ky); p.shade((glow < 46) & (glow >= 15) & ((X + Y) % 2 == 0), (1.12, 1., .92))
    # the fire, three layers
    flames(p, 338, 1, 'a8301e', 1.5); flames(p, 346, 2, 'e8641e', 1.1); flames(p, 354, 3, 'ffb03a', .8); flames(p, 361, 4, 'ffe89a', .5)
    g = np.random.default_rng(8)
    for _ in range(70): x, y = int(g.integers(0, 640)), int(360 - 330 * g.random() ** 1.6); s = 2 if g.random() < .3 else 1; p.put((X >= x) & (X < x + s) & (Y >= y) & (Y < y + s), g.choice(('f8922e', 'ffd070', 'd8541e')))
    im = Image.fromarray(p.a).convert('RGBA'); import json; j = json.load(open('Hero.json')); it = {q['name']: q for q in j['items']}; q = it['idle_0']; sh = Image.open(os.path.join(w.sm.ROOT, 'Assets', 'Resources', 'Pixel', 'Hero.png')).convert('RGBA'); hr = sh.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h']))
    im.alpha_composite(hr, (176, 245 - q['h'] + 1)); im.convert('RGB').save(os.path.join(w.OUT, 'bones.png')); im.convert('RGB').resize((1280, 720), 0).save(os.path.join(w.OUT, 'bones_2x.png'))
if __name__ == "__main__": draw()
