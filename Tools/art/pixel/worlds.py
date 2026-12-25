# One picture of every region, as WORLDS.md decides it: 640x360 dots, with the hero and somebody who lives there. Not the game yet: this is where a place is found.
#   py -3 worlds.py book street ...      -> Temp/worlds/<name>.png and all of them side by side in Temp/worlds/all.png
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
import small as sm
W, H = 640, 360; OUT = os.path.join(sm.ROOT, 'Temp', 'worlds'); os.makedirs(OUT, exist_ok=True)
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)); yy, xx = np.mgrid[0:H, 0:W]
def size(w, h): global W, H, yy, xx; W, H = w, h; yy, xx = np.mgrid[0:H, 0:W]
def noise(k, o=2, seed=0, w=None, h=None):
    w, h = w or W, h or H; r = np.random.default_rng(seed + k * 7); a = np.zeros((h, w)); t = 0; g = 1.
    for _ in range(o): z = r.random((h // k + 3, w // k + 3)); a += g * nd.zoom(z, k, order=1)[:h, :w]; t += g; g *= .5; k = max(2, k // 2)
    a /= t; return (a - a.min()) / np.ptp(a)
class Pic:                                               # a picture painted straight in colours
    def __init__(s, c=None): s.a = np.zeros((H, W, 3), 'u1'); s.m = np.zeros((H, W), bool); s.a[:] = hx(c or '000000')
    def mask(s, f): im = Image.new('1', (W, H)); f(ImageDraw.Draw(im)); return np.asarray(im).copy()
    def put(s, m, c): m = np.broadcast_to(m, (H, W)); s.a[m] = hx(c) if isinstance(c, str) else c; s.m |= m
    def line(s, p, c, w=1): m = s.mask(lambda d: d.line([tuple(q) for q in p], fill=1, width=w)); s.put(m, c); return m
    def poly(s, p, c=None): m = s.mask(lambda d: d.polygon([tuple(q) for q in p], fill=1)); c and s.put(m, c); return m
    def fig(s, grid, who, x, y, flip=False, foot=None):   # x: middle, y: the row he stands on
        q = np.asarray(sm.rgba(grid, who)); q = q[:, ::-1] if flip else q; rows = np.where(q[..., 3].any(1))[0]; h = rows[-1] + 1; X, Y = int(x - q.shape[1] // 2), int(y - h + 1); m = q[:h, :, 3] > 0; s.a[Y:Y + h, X:X + q.shape[1]][m] = q[:h, :, :3][m]
    def shade(s, m, k): s.a[m] = np.clip(s.a[m] * np.array(k), 0, 255).astype('u1')
def font(n, px): return ImageFont.truetype(os.path.join(sm.ROOT, 'Assets', 'Fonts', n), px)
def words(t, f): im = Image.new('L', (1400, 120)); d = ImageDraw.Draw(im); d.text((4, 10), t, font=f, fill=255); a = np.asarray(im) > 120; ys, xs = np.where(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

# ---------- INSIDE THE BOOK: paper, ink, one hole where the night was torn out
def book():
    p = Pic('e3d5b4'); r = np.random.default_rng(3); n = noise(60, 3, 1); p.put(n > .62, 'dccba6'); p.put(n > .80, 'd2bf97'); p.put(noise(90, 2, 8) < .24, 'ebdfc2'); f = noise(3, 1, 5); p.put(f > .965, 'cdb88e')
    INK, MID, PALE = '15110f', '6d573f', 'b7a078'
    # the page he is on has been written on: rows of small writing, a red margin, holes of the thread
    for row, y in enumerate(range(26, 330, 13)):
        x = 92 + (24 if row % 7 == 0 else 0)
        while x < 600:
            L = int(r.integers(8, 34)); q = [(x + i * 2, y + r.integers(-3, 3) * (r.random() < .8)) for i in range(L // 2)]
            if len(q) > 1: p.line(q, 'c9b58c')
            x += L + 7
    p.put(xx == 78, 'b8553f'); p.put(xx == 81, 'd09a7c')
    # the torn place: behind the paper there is night
    ed = 470 + 26 * noise(26, 3, 4)[:, :1] + 44 * np.abs((yy - 150) / 150.) ** 2.2; ed2 = ed + 5 + 7 * noise(7, 2, 9)[:, :1]; hole = (xx > ed2) & (yy < 292 + 9 * noise(17, 2, 3)[:1])
    p.put((xx > ed) & (yy < 296 + 10 * noise(17, 2, 3)[:1]), 'f6eed8'); g = np.clip((yy - 20) / 270, 0, 1); [p.put(hole & (g >= a), c) for a, c in ((0, '0b0d1a'), (.35, '101528'), (.62, '172038'), (.82, '223050'))]
    for _ in range(46): X, Y = int(r.integers(490, 638)), int(r.integers(4, 270)); hole[Y, X] and p.put((xx == X) & (yy == Y), r.choice(('5c6a8c', '8f9cb8', 'd6dbe4')))
    s = (np.abs(xx - 584) + np.abs(yy - 92)); p.put(hole & (s < 7) & ((xx == 584) | (yy == 92)), 'f6a83c'); p.put(hole & (s < 3), 'ffe9a8')
    # drawn in ink: an arcade like in the old engravings, only lines and hatching
    def hatch(m, k, c, a=1): p.put(m & ((xx + a * yy) % k == 0), c)
    def col(x, y0, y1, w=13): m = (xx >= x) & (xx < x + w) & (yy >= y0) & (yy < y1); p.put(m, 'e8dcbe'); hatch(m & (xx > x + w * .55), 3, MID); hatch(m & (xx > x + w * .75), 2, INK, -1); [p.put(m & (xx == q), INK) for q in (x, x + w - 1)]; [p.put((xx >= x - 3) & (xx < x + w + 3) & (yy == q), INK) for q in (y0 - 5, y0 - 1, y1 - 4, y1 - 1)]; b = (xx >= x - 3) & (xx < x + w + 3) & (yy > y0 - 5) & (yy < y0 - 1); p.put(b, 'e8dcbe')
    FL = 262
    for a, b, y in ((104, 192, 150), (205, 293, 150), (306, 394, 150)):
        c, w = (a + b) / 2, (b - a) / 2; R = w * 1.32; A = np.hypot(xx - (c + R - w), yy - y); B = np.hypot(xx - (c - R + w), yy - y); in_ = (A < R) & (B < R) & (yy <= y) | (xx > a) & (xx < b) & (yy > y) & (yy < FL - 4); out = (A < R + 9) & (B < R + 9) & (yy <= y)
        p.put(out & ~in_, 'e8dcbe'); d = np.where(xx < c, B * 0 + A, B) - R; an = np.arctan2(yy - y, np.where(xx < c, xx - (c + R - w), xx - (c - R + w))); st = np.floor(an * 11); p.put(out & ~in_ & ((np.abs(d) < .8) | (np.abs(d - 8) < .8) | (np.roll(st, 1, 1) != st)), INK)
        hatch(in_ & (yy < y + 40), 5, PALE); hatch(in_ & (yy < y - 6), 3, MID, -1); hatch(in_ & (xx < a + 16) & (yy > y - 20), 3, MID); m = in_ & (np.abs(xx - c) < 9) & (yy > FL - 44); hatch(m, 2, PALE, -1)
    for x in (92, 192, 293, 394): col(x, 152, FL - 2)
    top = (xx > 86) & (xx < 414) & (yy >= 78) & (yy < 90); p.put(top, 'e8dcbe'); hatch(top, 4, MID); [p.put((xx > 84) & (xx < 416 - (q % 3) * 4) & (yy == q), INK) for q in (77, 80, 90)]
    # ink that runs: it comes down from the binding and follows him
    dr = 20 + 26 * noise(21, 2, 2)[0] + np.where(noise(9, 1, 6)[0] > .74, 34 * noise(5, 1, 7)[0], 0); spill = (yy < dr * np.clip(1.25 - xx / 300., 0, 1.3)) | (xx < 34 + 20 * noise(24, 2, 12)[:, :1] - 14 * np.sin(yy / 50.)); p.put(spill, INK); p.put(spill & ~np.roll(spill, 1, 1) & (yy > 40), '3c3b46'); p.put(spill & (xx < 22) & (noise(14, 2, 3) > .7), '262430')
    for x, y, k in ((58, 210, 5), (68, 180, 2), (64, 236, 3), (216, 60, 3), (248, 66, 2), (150, 98, 2)): p.put(np.hypot(xx - x, (yy - y)) < k, INK)
    # what he walks on: a sentence. Every letter is a stone, the rest of the line is not written yet
    big = font('Cinzel-VariableFont_wght.ttf', 46); big.set_variation_by_axes([800]); t = words('AND AFTER THE LAST FIRE CAME', big); h, w = t.shape; x0 = 56; y0 = FL; w = min(w, W - x0); m = np.zeros((H, W), bool); m[y0:y0 + h, x0:x0 + w] = t[:, :w]; m &= xx < 598; p.put(np.roll(m, (2, 2), (0, 1)), 'c4ae84'); p.put(m, INK); p.put(m & ~np.roll(m, 1, 0), '4a4038'); p.put((yy >= y0 - 3) & (yy < y0) & (xx > 50) & (xx < 566 + 6 * noise(5, 1, 3)[:1]), INK); p.put((yy == y0 - 3) & (xx > 50) & (xx < 566), '55483c')
    low = words('and no one wrote down what the dark was like, only that it', font('Cinzel-VariableFont_wght.ttf', 17)); q = np.zeros((H, W), bool); q[y0 + h + 14:y0 + h + 14 + low.shape[0], 96:96 + min(low.shape[1], 500)] = low[:, :500]; p.put(q, 'a8916a')
    for x, y, a in ((560, 280, 0), (586, 268, 1), (604, 300, 2)): g2 = words('NIG'[a], big)[::1]; hh, ww = g2.shape; k = g2[::2, ::2]; X, Y = x, y; mm = np.zeros((H, W), bool); mm[Y:Y + k.shape[0], X:min(W, X + k.shape[1])] = k[:, :W - X]; p.put(mm & (xx > 566), '6d573f')
    # the big first letter, painted, with a vine that has grown out of it
    p.put((np.hypot(xx - 440, (yy - 214) * 1.) < 2), INK)
    heron(p, 404, FL - 3); p.fig(hero(), 'Hero', 252, FL - 3); return p.a
def hero(run=False): return sm.hero(sm.RUN, 19, 3) if run else sm.hero(sm.IDLE, 9, 6)
def heron(p, x, y):                                      # drawn, not born: legs of one stroke, a body of hatching, and the beak is the pen
    I = '15110f'
    p.line([(x - 5, y), (x - 3, y - 17), (x - 6, y - 30)], I); p.line([(x + 6, y), (x + 3, y - 16), (x + 2, y - 30)], I); p.line([(x - 9, y), (x - 2, y)], I); p.line([(x + 2, y), (x + 10, y)], I)
    b = p.poly([(x - 14, y - 36), (x - 6, y - 46), (x + 8, y - 46), (x + 22, y - 34), (x + 30, y - 24), (x + 12, y - 28), (x - 6, y - 28)], I); p.put(b & ((xx - yy) % 4 == 0) & (yy < y - 33), 'e3d5b4')
    p.line([(x - 9, y - 42), (x - 20, y - 52), (x - 16, y - 63), (x - 24, y - 70)], I, 3); p.poly([(x - 29, y - 73), (x - 20, y - 75), (x - 19, y - 68), (x - 27, y - 67)], I); p.line([(x - 27, y - 70), (x - 52, y - 58)], I, 2); p.line([(x - 20, y - 74), (x - 8, y - 80)], I); p.put((xx == x - 25) & (yy == y - 71), 'ff4a2e'); p.put((xx == x - 24) & (yy == y - 71), 'ff4a2e'); p.line([(x - 52, y - 57), (x - 53, y - 50)], I)
# ---------- THE DROWNED STREET: he walks on the roofs, the town is under him and its lamps still burn
def street():
    p = Pic('0c1620'); r = np.random.default_rng(5); WL = 268
    n = noise(80, 3, 2); g = np.clip(yy / WL, 0, 1) + (n - .5) * .22; [p.put(g > a, c) for a, c in ((.0, '10202b'), (.30, '152a34'), (.52, '1c363d'), (.70, '26464a'), (.86, '335a58'))]
    moon = np.hypot(xx - 452, yy - 70); p.put(moon < 30, '6f8f7f'); p.put(moon < 27, 'a9bf9d'); p.put((moon < 27) & (noise(9, 2, 4) > .66), '8fa88b'); c = (np.abs(yy - 78 - 6 * np.sin(xx / 40.)) < 5) & (np.abs(xx - 440) < 60) | (np.abs(yy - 54 - 4 * np.sin(xx / 31.)) < 3) & (np.abs(xx - 480) < 44); p.put(c, '26464a')
    def house(x, y, w, h, lean, cols, rh, win, seed, lit=()):      # x: middle of the ridge, y: ridge, lean: dots the ridge leans over
        q = np.random.default_rng(seed); wall, beam, roof, edge, tile = cols; L, R = x - w / 2, x + w / 2; ex = 9; yb = y + rh
        P = lambda u, v: (L + u * w + lean * (1 - (v - y) / (h + rh)), v)
        p.poly([P(.06, yb - 4), P(.94, yb - 4), P(.94, y + rh + h), P(.06, y + rh + h)], wall)
        for v in np.arange(yb + 16, yb + h, 26): p.line([P(.06, v), P(.94, v + 2)], beam, 3)
        for u in (.08, .36, .64, .92): p.line([P(u, yb), P(u, yb + h)], beam, 3)
        for u0, u1, v0, v1 in ((.08, .36, 0, 26), (.92, .64, 0, 26), (.36, .64, 42, 68)): p.line([P(u0, yb + v0 + 16), P(u1, yb + v1 + 16)], beam, 2)
        for u, v in win:
            a, b = P(u - .075, yb + v), P(u + .075, yb + v + 17); m = (xx >= a[0]) & (xx < b[0]) & (yy >= a[1]) & (yy < b[1]); on = (u, v) in lit; p.put((xx >= a[0] - 2) & (xx < b[0] + 2) & (yy >= a[1] - 2) & (yy < b[1] + 2), beam); p.put(m, 'e8a844' if on else '0a1016'); on and p.put(m & (yy > a[1] + 9), 'c9782c'); p.put(m & ((np.abs(xx - (a[0] + b[0]) / 2) < .8) | (yy == int(a[1]) + 7)), beam)
        rf = p.poly([(x + lean - 2, y), (x + lean + 3, y), (R + ex + lean * .55, yb + 2), (R + ex - 3 + lean * .5, yb + 7), (L - ex + 3 + lean * .5, yb + 7), (L - ex + lean * .55, yb + 2)], roof)
        k = np.floor((yy - y) / 6.); p.put(rf & ((yy - y) % 6 == 5), edge[0]); p.put(rf & ((xx + 4 * (k % 2)) % 9 == 0) & ((yy - y) % 6 < 5), edge[0]); idn = np.random.default_rng(seed + 2).random((90, 200))[np.clip(k, 0, 89).astype(int), ((xx + 4 * (k % 2)) // 9).astype(int)]; p.put(rf & (idn > .80) & ((yy - y) % 6 < 5) & ((xx + 4 * (k % 2)) % 9 > 0), tile); p.put(rf & (idn < .05), '070b10')
        up = rf & ~np.roll(rf, 1, 0) & (xx < x + lean + 4); p.put(up | np.roll(up, 1, 0) & rf, edge[1]); u2 = rf & ~np.roll(rf, 1, 0) & (xx >= x + lean + 4); p.put(u2, edge[2]); return rf
    far = ('1d3a40', '18323a', '18323a', ('152c34', '2d5253', '234449'), '1b373d'); mid = ('16262e', '0e1920', '12212a', ('0c171e', '46686a', '2a464b'), '1a2c35')
    for x, y, w, h, ln, rh, sd in ((70, 150, 70, 90, 6, 34, 1), (150, 170, 64, 80, -8, 30, 2), (340, 158, 76, 90, 7, 36, 3), (424, 176, 60, 70, -5, 28, 4), (590, 150, 80, 90, 9, 38, 5)): house(x, y, w, h, ln, far, rh, ((.5, 12),), sd, ((.5, 12),) if sd in (3,) else ())
    # the bell tower, tipped over, the biggest thing in the region
    T = lambda u, v: (238 + u * 52 + v * .20, 262 - v)
    p.poly([T(0, -10), T(1, -10), T(1, 168), T(0, 168)], '1a2f36'); [p.line([T(0, v), T(1, v)], '122229') for v in range(0, 168, 9)]; p.poly([T(.78, -10), T(1, -10), T(1, 168), T(.78, 168)], '132329'); p.line([T(0, -10), T(0, 168)], '4d7371', 2)
    p.poly([T(-.12, 168), T(1.12, 168), T(1.12, 176), T(-.12, 176)], '24414a'); p.line([T(-.12, 176), T(1.12, 176)], '5e8580'); p.poly([T(.10, 176), T(.90, 176), T(.90, 216), T(.10, 216)], '15272e'); p.poly([T(.22, 178), T(.78, 178), T(.78, 208), T(.22, 208)], '2b4d50'); b = T(.5, 206); B = p.poly([(b[0] - 5, b[1] + 2), (b[0] + 5, b[1] + 2), (b[0] + 9, b[1] + 17), (b[0] + 13, b[1] + 23), (b[0] - 13, b[1] + 23), (b[0] - 9, b[1] + 17)], '7a5a2c'); p.put(B & (xx < b[0] - 3), 'c08f45'); p.put(B & (xx > b[0] + 5), '49351d'); p.line([(b[0], b[1] + 22), (b[0] - 2, b[1] + 28)], '2a2016', 3)
    s = p.poly([T(-.05, 216), T(1.05, 216), T(.55, 278), T(.45, 278)], '14242c'); p.put(s & ((yy + xx // 5) % 6 == 0), '0d1a21'); p.line([T(-.05, 216), T(.45, 278)], '4d7371', 2)
    # the street in front: the roofs he uses
    A = ('2a3033', '14191c', '2c2632', ('19151e', '9a8fa0', '51465a'), '3a3242'); C2 = ('262d30', '12171a', '263238', ('141c21', '86a0a0', '43565c'), '32424a')
    house(96, 176, 170, 100, -14, A, 66, ((.2, 14), (.5, 14), (.8, 14)), 11, ((.5, 14),)); house(400, 186, 190, 100, 16, C2, 62, ((.22, 12), (.5, 12), (.78, 12)), 12, ((.78, 12),)); house(590, 160, 130, 130, -10, A, 78, ((.3, 14), (.7, 14)), 13, ())
    for x, y0, y1, ln in ((58, 172, 214, -3), (452, 178, 226, 5), (560, 146, 196, -4)):      # chimneys lean the other way
        m = p.poly([(x + ln, y0), (x + 15 + ln, y0), (x + 15, y1), (x, y1)], '2b3438'); p.put(m & ((yy - y0) % 6 == 0), '192023'); p.put(m & (xx < x + ln * .5 + 3), '6d8584'); p.poly([(x - 3 + ln, y0 - 4), (x + 18 + ln, y0 - 4), (x + 18 + ln, y0 + 1), (x - 3 + ln, y0 + 1)], '3e4c50'); p.line([(x - 3 + ln, y0 - 4), (x + 18 + ln, y0 - 4)], '93abA6'.lower())
    # planks from roof to roof, a line of washing nobody took in
    rope = [(118 + i * 6, 196 + 15 * np.sin(np.pi * i / 41.)) for i in range(42)]; p.line(rope, '0a1014'); [p.poly([(x, y), (x + w, y + 1), (x + w - 1 + r.integers(-2, 3), y + h), (x + 5, y + h - 4), (x + 1, y + h)], c) for x, y, w, h, c in ((150, 203, 14, 22, '5d6b62'), (176, 208, 10, 15, '7a3a34'), (216, 212, 16, 26, '4c5c5b'), (254, 211, 9, 13, '6c6a56'))]
    # black water: everything under it goes on, green, broken, and lit from inside
    u = np.clip(2 * WL - yy + np.round(1.6 * np.sin(yy * 1.1 + 6 * noise(40, 1, 3))).astype(int), 0, H - 1); sh = np.clip(xx + np.round(2.2 * np.sin(yy * .9)).astype(int), 0, W - 1); w = yy >= WL; old = p.a.copy(); lum = old[u, sh].astype('f4') @ np.array([.3, .5, .2]); under = np.stack([lum * .30 + 5, lum * .62 + 18, lum * .56 + 20], -1)
    for (lx, ly, lr) in ((66, 326, 74), (206, 340, 60), (330, 318, 86), (508, 332, 78)): d = np.clip(1 - np.hypot(xx - lx, (yy - ly) * 1.15) / lr, 0, 1); d = np.round((d + .10 * (noise(12, 2, 6) - .5)) * 5) / 5; under += np.clip(d, 0, 1)[..., None] ** 1.3 * np.array([120, 168, 92.])
    q = np.round(under / 14) * 14; p.a[w] = np.clip(q, 0, 255).astype('u1')[w]
    for (lx, ly) in ((66, 326), (206, 340), (330, 318), (508, 332)): p.put((np.abs(xx - lx) < 2) & (yy > ly + 6), '06100f'); p.put((np.abs(xx - lx) < 6) & (np.abs(yy - ly) < 7), '081412'); p.put((np.abs(xx - lx) < 4) & (np.abs(yy - ly) < 5), 'fff0b0'); p.put((np.abs(xx - lx) < 7) & (yy == ly - 8), '0a1614')
    fish = [(150, 316), (420, 338), (600, 306)]; [p.poly([(x - 13, y), (x - 4, y - 4), (x + 8, y - 1), (x + 15, y - 5), (x + 14, y + 5), (x + 8, y + 2), (x - 4, y + 4)], '05100f') for x, y in fish]
    p.put((yy == WL) & (noise(13, 1, 7) > .30), '7fb09c'); p.put((yy == WL + 1) & (noise(17, 1, 8) > .55), '4a7a70'); [p.put((yy == WL + k) & (noise(23, 1, 30 + k) > .72), '2f5a55') for k in (5, 9, 14, 21)]
    [p.put((np.hypot(xx - x, (yy - WL - 1) * 4) < q) & (np.hypot(xx - x, (yy - WL - 1) * 4) > q - 2) & (yy >= WL), '9fcbb4') for x, q in ((282, 13), (282, 22))]; [p.put((np.abs(xx - x) < 2) & (yy == WL - 2), 'ffd75e') for x in (277, 287)]; p.put((np.hypot(xx - 282, (yy - WL) * 1.3) < 13) & (yy < WL) & (yy > WL - 7), '0a1614'); [p.put((np.abs(xx - x) < 2) & (np.abs(yy - WL + 3) < 1.1), 'ffd75e') for x in (277, 287)]
    p.poly([(0, 0), (150, 0), (118, 12), (74, 17), (40, 34), (22, 70), (10, 110), (0, 128)], '04070a'); [p.line([(x, y), (x + dx, y + L)], '04070a') for x, y, dx, L in ((30, 40, 4, 44), (52, 24, -3, 60), (92, 12, 5, 36), (120, 8, 0, 28))]; p.poly([(500, 360), (520, 340), (560, 334), (640, 316), (640, 360)], '03060a')
    p.fig(hero(True), 'Hero', 372, 200, True); return p.a
# ---------- THE ENGINE: he is inside it. Circles in circles, the light comes up through the grates
def edge(m, dy, dx=0): return m & ~np.roll(m, (dy, dx), (0, 1))
def gear(p, cx, cy, R, n, d, spokes, rot, c, hub=.2, rim=.8, lit=1):       # c: body, dark side, line, light from below, light from above
    r = np.hypot(xx - cx, yy - cy); a = np.arctan2(yy - cy, xx - cx) + rot; t = (a * n / (2 * np.pi)) % 1; tooth = (np.abs(t - .5) < .27 - .07 * np.clip((r - R) / d, 0, 1)); m = (r < R) | (r < R + d) & tooth
    s = (a * spokes / (2 * np.pi)) % 1; hole = (r > R * (hub + .08)) & (r < R * rim) & (np.abs(s - .5) * 2 * np.pi / spokes * r < (np.pi / spokes * r - R * .055)); m &= ~hole; p.put(m, c[0]); p.put(m & (r > R * rim) & (r < R * rim + 3), c[2]); p.put(m & (np.abs(r - R * .95) < 1), c[2]); p.put(m & (r < R * hub) & (r > R * hub - 3), c[2]); p.put(m & (r < R * .07), c[2])
    p.put(m & (yy - cy < -R * .1) & (r > R * .86) & (r < R * .93), c[1]); q = (a * n / (2 * np.pi) * 2) % 1; p.put(m & (np.abs(r - R * .90) < 1.6) & (np.abs(q - .5) * 2 * np.pi / n / 2 * r < 1.4), c[4])
    lit and p.put(edge(m, -1) | edge(np.roll(m, 1, 0) & m, -2) & (yy > cy), c[3]); p.put(edge(m, 1) & (yy < cy), c[4]); return m
def engine():
    p = Pic('140b10'); n = noise(70, 3, 4); g = yy / H + (n - .5) * .3 - .10 * np.abs(xx - 330) / 330; [p.put(g > a, c) for a, c in ((.34, '1c0e13'), (.52, '2a1216'), (.68, '3f1717'), (.82, '5e1f17'), (.93, '8a2f18'))]
    F = ('241116', '1b0d12', '180b10', '6a2418', '301820'); gear(p, 130, 96, 104, 26, 9, 6, .2, F); gear(p, 566, 226, 118, 30, 9, 7, .1, F); gear(p, 318, 20, 78, 20, 8, 5, .4, F)
    # the hot eye of the furnace, behind him: he is always seen against it
    r = np.hypot(xx - 392, yy - 92); p.put(r < 66, '1a0c10'); p.put(r < 61, '3b1a18'); p.put((np.abs(r - 63) < 1.4) & (yy > 92), 'c4502a'); q = r < 53; h = np.clip((yy - 40) / 104 + (noise(20, 2, 7) - .5) * .5, 0, 1); [p.put(q & (h >= a), c) for a, c in ((0, '7a2416'), (.22, 'a83a18'), (.45, 'd8601e'), (.68, 'f08a2c'), (.88, 'ffc45a'))]; p.put(q & ((xx - 392) % 21 < 5), '1f0e11'); p.put(q & ((xx - 392) % 21 == 4), 'b0431f'); p.put(q & (np.abs(yy - 92) < 3), '1f0e11'); [p.put(np.hypot(xx - 392 - 58 * np.cos(k), yy - 92 - 58 * np.sin(k)) < 2, '6b3a30') for k in np.arange(0, 6.28, .524)]
    # the big wheel he runs on, half of it under the picture
    B = ('4a2b2c', '33191d', '241116', 'e8772c', '8d6258'); gear(p, 350, 336, 172, 22, 15, 8, .143 + .0, B, rim=.76)
    gear(p, 156, 262, 62, 10, 12, 5, .32, ('5a3a2e', '3d2320', '2a1516', 'f08a34', 'a57a58'), hub=.3)
    # belt from the small wheel up into the dark
    for o in (-1, 1):
        b = p.poly([(514 + o * 23 - 4, 0), (514 + o * 23 + 5, 0), (548 + o * 23 + 5, 186), (548 + o * 23 - 4, 186)], '2e1a1a'); p.put(b & ((yy + (8 if o > 0 else 0)) % 16 < 2), '160b0f'); p.put(edge(b, 0, 1), '6d4238')
    gear(p, 548, 196, 24, 12, 4, 4, .2, ('6a4a3c', '452a26', '2a1516', 'ffa84c', 'b88d68'), hub=.4)
    # pistons: steel, the only cold thing in here
    for x, y, w in ((14, 150, 30), (54, 208, 30)):
        m = (xx >= x) & (xx < x + w) & (yy > 292); p.put(m, '3a2226'); p.put(edge(m, 0, 1), '7a5148'); rod = (xx >= x + 9) & (xx < x + w - 9) & (yy >= y) & (yy < 296); p.put(rod, '6f7684'); p.put(rod & (xx < x + 12), 'c3cad2'); p.put(rod & (xx > x + w - 13), '3f4350'); hd = (xx >= x - 4) & (xx < x + w + 4) & (yy >= y - 13) & (yy < y); p.put(hd, '4f4a55'); p.put(hd & (yy < y - 11), 'a9afba'); p.put(hd & (yy > y - 3), 'f08a34'); [p.put(np.hypot(xx - u, yy - y + 6) < 1.6, '1f1a22') for u in (x + 2, x + w - 3)]
        c = (xx >= x - 3) & (xx < x + w + 3) & (yy >= 288) & (yy < 296); p.put(c, '6b4a40'); p.put(c & (yy == 288), 'a57a58')
    # pipes along the roof, flanges, a wheel to turn, steam
    for y, w, c in ((0, 24, ('2b1a1e', '4d3130', '190d11')), (28, 13, ('38211f', '6d4438', '1f1013'))):
        m = (yy >= y) & (yy < y + w); p.put(m, c[0]); p.put((yy >= y + 2) & (yy < y + 4), c[1]); p.put((yy >= y + w - 4) & m, c[2]); p.put(yy == y + w - 1, '9a3c20'); [(p.put((xx >= u) & (xx < u + 7) & (yy >= y - 2) & (yy < y + w + 3), c[1]), p.put((xx == u + 6) & (yy >= y - 2) & (yy < y + w + 3), c[2])) for u in range(40 + w * 3, 640, 128)]
    v = np.hypot(xx - 236, yy - 58); p.put((v < 14) & (v > 10), 'a8402c'); p.put((v < 14) & (v > 12.4) & (yy < 56), 'e0785a'); p.put((v < 11) & ((np.abs(xx - 236) < 1.2) | (np.abs(yy - 58) < 1.2)), '8a3324'); p.put((np.abs(xx - 236) < 3) & (yy < 58) & (yy > 40), '4d3130')
    st = np.zeros((H, W)); [np.maximum(st, np.clip(1 - np.hypot(xx - x, yy - y) / k, 0, 1), out=st) for x, y, k in ((478, 54, 15), (492, 66, 20), (508, 84, 27), (532, 104, 34), (566, 122, 40), (606, 134, 44))]; st = st + (noise(11, 2, 9) - .5) * .5 * (st > 0); p.shade(st > .30, (1.45, 1.35, 1.35)); p.put(st > .46, '7d5a58'); p.put((st > .62), 'a68580')
    # the grate under everything
    f = yy > 344; p.put(f, 'ffb347'); p.put(f & (yy > 351), 'ffdf8a'); p.put(f & ((xx + (yy - 344) // 2) % 14 < 6), '1a0c0e'); p.put((yy >= 341) & (yy < 345), '1a0c0e'); p.put(yy == 341, '6d3426')
    for x in (30, 250, 330, 470, 540): m = (np.abs(xx - x - (344 - yy) * .10) < 4 + (344 - yy) * .05) & (yy < 344) & (yy > 214); p.shade(m, (1.22, 1.12, 1.05))
    stoker(p, 556, 172); p.fig(hero(True), 'Hero', 372, 150); return p.a
def stoker(p, x, y):                                     # a bird that swallowed its oven
    D, L, O = '2a2028', '6b5a60', 'ff9a34'
    p.poly([(x - 9, y), (x - 8, y - 10), (x - 3, y - 10), (x - 2, y)], '7a4a30'); p.poly([(x + 5, y), (x + 5, y - 10), (x + 10, y - 10), (x + 12, y)], '5a3424')
    b = np.hypot((xx - x) / 1.08, yy - y + 24) < 17; p.put(b, '3d3038'); p.put(b & (np.hypot((xx - x + 4) / 1.08, yy - y + 28) < 14), '54434a'); p.put(edge(b, 1), L); o = np.hypot(xx - x + 5, yy - y + 21) < 8; p.put(np.hypot(xx - x + 5, yy - y + 21) < 10, '1c1216'); p.put(o, O); p.put(o & (yy > y - 19), 'ffd070'); p.put(o & ((xx - x) % 4 == 0), '1c1216')
    p.poly([(x - 10, y - 36), (x + 8, y - 38), (x + 10, y - 46), (x + 2, y - 52), (x - 8, y - 50)], D); p.poly([(x - 9, y - 47), (x - 24, y - 41), (x - 9, y - 39)], 'b8a888'); p.put((np.abs(xx - x + 4) < 1.2) & (np.abs(yy - y + 46) < 1.2), O); p.poly([(x + 4, y - 50), (x + 6, y - 62), (x + 12, y - 62), (x + 11, y - 46)], '4a3a40'); p.put((yy == y - 62) & (xx >= x + 5) & (xx <= x + 13), L)
    p.line([(x - 8, y - 30), (x - 22, y - 22), (x - 30, y - 28)], D, 5); p.line([(x - 40, y - 48), (x - 26, y - 14)], '8a6a4a', 2); p.poly([(x - 30, y - 14), (x - 21, y - 17), (x - 18, y - 2), (x - 27, y)], '8f96a2'); p.put((yy == y) & (xx > x - 28) & (xx < x - 17), 'd8dde2')

# ---------- THE LAKE WITH TWO SIDES: above it is empty and white, under it hangs the other world
def curve(pts, k=16):                                    # a soft line through points
    from scipy.interpolate import splprep, splev
    q = np.array(pts, float); t, _ = splprep(q.T, s=0, k=min(3, len(pts) - 1)); return np.stack(splev(np.linspace(0, 1, len(pts) * k), t), 1)
def lake():
    p = Pic('c4cfda'); L = 176; r = np.random.default_rng(9); n = noise(90, 3, 5)
    g = yy / L + (n - .5) * .22; [p.put((g > a) & (yy < L), c) for a, c in ((.18, 'cfd6dd'), (.40, 'dbdcdd'), (.60, 'e9ded6'), (.78, 'f3e2d2'))]; p.put((np.hypot(xx - 150, yy - 128) < 15), 'fbf3e0')
    for x, h, w in ((40, 26, 60), (108, 15, 50), (214, 20, 70), (300, 11, 60)): m = (yy > L - h * np.clip(1 - np.abs(xx - x) / w, 0, 1) - 3 * noise(9, 2, 8)[:1]) & (yy < L) & (np.abs(xx - x) < w); p.put(m, 'b9c5d2'); p.put(m & (xx < x) & ((xx + yy) % 9 < 6), 'd5dce2')
    # the wave that stopped, and the ship that stopped with it
    lip = curve([(640, 40), (590, 14), (530, 6), (474, 18), (432, 50), (416, 92)]); inn = curve([(416, 92), (440, 74), (470, 68), (494, 84), (498, 112), (478, 142), (440, 164), (376, 176)]); W1 = p.poly(list(lip) + list(inn) + [(640, 176)], '8fb4c8')
    d = nd.distance_transform_edt(~p.mask(lambda q: q.line([tuple(v) for v in np.concatenate([lip[-40:], inn])], fill=1))); d = d + 5 * (noise(24, 2, 11) - .5); [p.put(W1 & (d > a), c) for a, c in ((7, 'a9cad8'), (15, '7fa6be'), (24, '96bccd'), (36, '6b93b0'), (52, '7da5bd'), (74, '587f9f'), (100, '6890ab'))]
    hull = p.poly([(520, 128), (640, 92), (640, 160), (566, 172), (538, 158)]); p.put(hull & W1, '3a4a62'); [p.put(hull & (np.abs((yy - 128) + (xx - 520) * .28 - k) < 1), '2a364c') for k in (10, 21, 32, 43)]; p.put(edge(hull, 1), '6f86a0'); p.line([(590, 106), (560, 0)], '2c3246', 4); p.line([(591, 106), (561, 0)], '5b6478'); p.line([(538, 34), (600, 18)], '2c3246', 3); sail = p.poly([(541, 36), (598, 21), (603, 58), (584, 50), (574, 66), (558, 54), (549, 62)], '707e96'); p.put(sail & ((xx + yy // 3) % 13 < 2), '55637c'); p.put(edge(sail, 1), 'c8d6e2')
    p.put(edge(W1, 1) | edge(np.roll(W1, 0, 0), 0, 1) & (d < 8), 'ffffff'); p.put(W1 & (d < 3.2), 'eef7fa')
    for x, y, k in ((419, 94, 30), (428, 86, 20), (438, 78, 36), (450, 73, 16), (461, 71, 27), (474, 72, 14), (484, 78, 22)): m = p.poly([(x - 3, y - 2), (x + 3, y - 2), (x, y + k)], 'b9d8e4'); p.put(m & (xx < x), 'ffffff')
    # the ice: clear, thick, cracked
    ice = (yy >= L) & (yy < L + 16); p.put(ice, '9cc3d6'); p.put((yy >= L + 5) & ice, '6d9dbd'); p.put((yy >= L + 11) & ice, '44719c'); p.put((yy == L) | (yy == L + 1), 'ffffff'); p.put((yy == L + 2) & (noise(12, 1, 3) > .4), 'd8ecf2')
    for x in range(-10, 640, 47): x += int(r.integers(0, 22)); p.line([(x, L + 2), (x + 5, L + 7), (x + 3, L + 15)], 'cfe6ee'); p.line([(x + 5, L + 7), (x + 15, L + 10)], 'b2d5e2')
    # under it: night, and colours that hang down like cloth
    U = yy >= L + 16; g = (yy - L - 16) / (H - L - 16) + (noise(80, 2, 6) - .5) * .2; [p.put(U & (g > a), c) for a, c in ((-1, '2b4a86'), (.12, '213a72'), (.34, '182b5c'), (.60, '111f48'), (.84, '0b1535'))]
    for x0, amp, top, ln, cs in ((120, 34, 196, 92, ('2f8f8a', '4fc4a0', 'a6f0c4')), (330, 46, 200, 120, ('5a3f9a', '8f5fc0', 'e09ad8')), (520, 30, 194, 76, ('2f8f8a', '4fc4a0', 'a6f0c4'))):
        for k in range(130):
            x = x0 + k - 65 + int(9 * np.sin(k / 9.)); e = int(amp * .3 * np.sin(k / 17.) + 10); q = ln * (.55 + .45 * np.sin(k / 6.) ** 2) * np.clip(1.15 - abs(k - 65) / 62, 0, 1); [p.put((xx == x) & (yy >= top + e) & (yy < top + e + q * f), c) for f, c in ((1, cs[0]), (.55, cs[1]), (.2, cs[2])) if k % 3 or f < 1]
    # the town of the other side grows down from the ice
    for x, w, h, sd in ((30, 44, 96, 1), (92, 26, 54, 2), (206, 34, 80, 3), (252, 20, 128, 4), (404, 30, 66, 5), (452, 44, 118, 6), (570, 36, 60, 7), (616, 40, 108, 8)):
        y = L + 14; m = p.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 2, y + h * .62), (x, y + h), (x - w / 2 + 2, y + h * .62)], '0d1838'); p.put(edge(m, 0, 1), '4a78b8'); p.put(m & (np.abs(yy - y - h * .62) < 1.2), '2a4a86'); q = np.random.default_rng(sd); [p.put(m & (np.abs(xx - x - a) < 1.6) & (np.abs(yy - y - b) < 3.4), 'ffe2a0' if q.random() > .45 else '2a4a86') for a in ((-w / 5, w / 5) if w > 24 else (0,)) for b in range(14, int(h * .58), 14)]
    # the hole
    hm = (np.abs(xx - 300 - 3 * noise(5, 1, 4)[:, :1] + 2) < 30) & (yy >= L - 1) & (yy < L + 17); p.put(hm, '213a72'); p.put(hm & (yy < L + 4), '2b4a86'); p.put(hm & (xx < 275), 'd8ecf2'); p.put(hm & (xx > 326), '9cc3d6'); [p.poly([(x, y), (x + a, y - b), (x + a + 6, y + 1), (x + 4, y + 3)], 'eaf5f8') for x, y, a, b in ((286, 188, 5, 4), (306, 182, 4, 3), (312, 192, 6, 5))]
    p.fig(hero(True), 'Hero', 226, L - 1); q = np.asarray(sm.rgba(hero(), 'Hero'))[::-1]; rows = np.where(q[..., 3].any(1))[0]; q = q[rows[0]:]; m = q[..., 3] > 0; lum = q[..., :3] @ np.array([.3, .5, .2]); Y, X = L + 17, 352 - q.shape[1] // 2; a = p.a[Y:Y + q.shape[0], X:X + q.shape[1]]; pal = np.array([hx('b8d4f0'), hx('e6f2fb'), hx('5f86c0'), hx('2a3f74')]); a[m] = pal[np.digitize(lum, [55, 110, 190])][m]
    p.line([(0, L + 15), (640, L + 15)], '274f80'); return p.a
# ---------- THE HANGING TOWN: nothing stands, everything hangs from one branch
def basket(p, x, y, rx, ry, c, top, door=None, lit=False, roof=True, sw=0):      # c: dark weave, weave, light weave, line; top: where its rope begins
    k = np.clip(1 - ((yy - y) / ry) ** 2, 0, 1); hw = rx * k ** .42; m = (np.abs(xx - x) < hw) & (np.abs(yy - y) < ry); nx = np.clip((xx - x) / np.maximum(hw, 1), -1, 1); col = np.floor(np.arcsin(nx) * rx / 5.2); row = np.floor((yy - y) / 4); w = (col + row) % 2 == 0
    p.line([(x - sw, top), (x, y - ry)], c[3], 3); p.line([(x - sw - 1, top), (x - 1, y - ry)], c[1]); p.put(m, c[1]); p.put(m & w, c[0]); p.put(m & w & (nx < -.25), c[1]); p.put(m & ~w & (nx < -.25), c[2]); p.put(m & ((yy - y) % 4 < 1) & (nx > -.6), c[3]); p.put(m & (nx > .55), c[0]); p.put(m & (nx > .55) & w, c[3]); p.put(m & (np.abs(yy - y - ry * .45) < 2.5), c[2]); p.put(m & (np.abs(yy - y - ry * .45) < 2.5) & (((xx + yy) % 5) < 2), c[0])
    if roof:
        b = y - ry * .45; r = p.poly([(x, y - ry - rx * .55), (x + rx * .5, y - ry * .95), (x + rx * 1.28, b + 3), (x - rx * 1.28, b + 3), (x - rx * .5, y - ry * .95)], c[1]); a = np.arctan2(xx - x, yy - (y - ry - rx * .7)); q = np.floor(a * 17); p.put(r & (q % 2 == 0), c[0]); p.put(r & (a < -.2) & (q % 2 == 0), c[2]); fr = (yy >= b + 2) & (yy < b + 3 + 5 * np.random.default_rng(int(x)).random(W)[None]) & (np.abs(xx - x) < rx * 1.26); p.put(fr, c[0]); p.put(r & (np.abs(yy - (y - ry * .95)) < 1), c[3])
    if door: dx, dy, dr = door; d = np.hypot(xx - x - dx, yy - y - dy); p.put(d < dr + 2.5, c[2]); p.put(d < dr + .8, c[3]); p.put(d < dr, 'ffc861' if lit else '170d16'); lit and p.put((d < dr) & (yy > y + dy + dr * .2), 'e8923a')
    return m
def town():
    p = Pic('e39a45'); n = noise(100, 3, 3); g = yy / H + (n - .5) * .20; [p.put(g > a, c) for a, c in ((-1, '8a3f3a'), (.14, 'a9503a'), (.30, 'c66a3a'), (.48, 'dd8a40'), (.68, 'eda851'), (.86, 'f6c573'))]
    FARC, MIDC, C = ('b5623c', 'bd6c3f', 'c87a45', 'a3543a'), ('7a3a35', '8d4738', 'a65a3d', '5d2a30'), ('5a3325', '8a5530', 'c08748', '2a1518')
    r = np.random.default_rng(12)
    for i in range(17): x = int(18 + i * 38 + r.integers(-9, 9)); y = int(r.integers(110, 330)); s = r.integers(8, 14); basket(p, x, y, s, s * 1.25, FARC, 0, (0, 2, 2.5))
    for x, y, s in ((60, 236, 21), (206, 118, 18), (330, 288, 22), (452, 128, 19), (606, 250, 23), (150, 316, 16)): basket(p, x, y, s, s * 1.2, MIDC, 0, (0, 3, 5), lit=(x == 452))
    for a, b, y0, y1, sg in ((60, 330, 246, 262, 34), (330, 606, 268, 240, 30)): q = [(a + (b - a) * t, y0 + (y1 - y0) * t + sg * 4 * t * (1 - t)) for t in np.linspace(0, 1, 30)]; p.line(q, '7a3a35', 2); p.line([(u, v - 9) for u, v in q], '7a3a35')
    # the branch: as thick as a street, and the only thing that is not hung on something
    und = 50 + 11 * np.sin(xx / 71. + 1) + 9 * noise(33, 2, 5)[:1] + 26 * np.clip(1 - xx / 150., 0, 1) ** 1.6; br = yy < und; p.put(br, '1d1017'); k = (yy - und * .5) / und; f = noise(26, 2, 6); p.put(br & (((yy * 1.0 + 9 * np.sin(xx / 38.) + 5 * f) % 11) < 2.2), '35202a'); p.put(br & (((yy + 9 * np.sin(xx / 38.) + 5 * f) % 11) < 1) & (yy > und - 26), '6b3b35'); p.put(edge(br, -1) | br & (yy > und - 3), 'b5623c'); p.put(br & (np.hypot((xx - 356) / 1.6, yy - 24) < 13), '0e070b'); p.put(br & (np.abs(np.hypot((xx - 356) / 1.6, yy - 24) - 15) < 1.4), '4d2c30')
    top = lambda x: int(und[0, int(x)]) - 5
    for x in (96, 268, 402, 560): [p.poly([(x - 7 + o, 0), (x - 2 + o, 0), (x + 1 + o, top(x) + 9), (x - 4 + o, top(x) + 9)], '8a5530') for o in (0, 7)]; [p.line([(x - 7 + o, 0), (x - 4 + o, top(x) + 8)], 'c08748') for o in (0, 7)]
    basket(p, 98, 214, 45, 58, C, top(96), (6, 14, 15)); basket(p, 562, 190, 50, 62, C, top(560), (-8, 14, 16), lit=True)
    # planks for a doorstep, and the bridge between the two doors, bent under his weight
    A, B = (134, 246), (518, 222); t = np.linspace(0, 1, 60); by = lambda u: A[1] + (B[1] - A[1]) * u + 62 * (4 * u * (1 - u)) ** .9; q = [(A[0] + (B[0] - A[0]) * u, by(u)) for u in t]
    for i in range(0, 60): x, y = q[i]; p.poly([(x - 2.6, y), (x + 2.6, y), (x + 2.4, y + 4), (x - 2.4, y + 4)], '9a6236' if i % 5 else '6e4229'); p.line([(x - 2, y), (x + 2, y)], 'e0a860'); i % 4 == 0 and p.line([(x, y), (x, y - 19)], '4a281f')
    p.line([(u, v - 19) for u, v in q], '2a1518', 2); p.line([(u, v + 4) for u, v in q], '2a1518')
    p.poly([(500, 219), (532, 219), (532, 224), (500, 224)], '8a5530'); p.line([(500, 219), (532, 219)], 'e0a860'); p.poly([(116, 243), (150, 243), (150, 248), (116, 248)], '8a5530'); p.line([(116, 243), (150, 243)], 'e0a860')
    # the lift: two open baskets on one rope over a wheel. Step into one and the other goes up
    wx, wy = 402, top(402) + 18; p.put(np.hypot(xx - wx, yy - wy) < 17, '2a1518'); p.put(np.hypot(xx - wx, yy - wy) < 15, '8a5530'); p.put((np.hypot(xx - wx, yy - wy) < 11) & (np.hypot(xx - wx, yy - wy) > 4), '4a281f'); p.put(np.abs(np.hypot(xx - wx, yy - wy) - 13) < 1, 'c08748'); [p.line([(wx, wy), (wx + 11 * np.cos(a), wy + 11 * np.sin(a))], 'c08748', 2) for a in (.4, 1.45, 2.5)]
    for x, y in ((wx - 17, 156), (wx + 17, 318)):
        p.line([(x, wy), (x, y - 26)], '2a1518', 2); [p.line([(x, y - 26), (x + o, y)], '2a1518') for o in (-16, 16)]; m = p.poly([(x - 18, y), (x + 18, y), (x + 13, y + 16), (x - 13, y + 16)], '8a5530'); w = ((xx - x) // 4 + (yy - y) // 3) % 2 == 0; p.put(m & w, '5a3325'); p.put(m & ~w & (xx < x - 4), 'c08748'); rim = (np.abs(xx - x) < 20) & (yy >= y - 2) & (yy < y + 2); p.put(rim, 'c08748'); p.put(rim & ((xx + yy) % 5 < 2), '5a3325')
    # washing and bells
    ln = [(146 + i * 7, 172 + 20 * np.sin(np.pi * i / 34.) - i * .35) for i in range(35)]; p.line(ln, '2a1518'); [p.poly([(x, y), (x + w, y), (x + w + sk, y + h), (x + w * .6 + sk, y + h - 4), (x + sk, y + h)], c) for x, y, w, h, sk, c in ((168, 180, 15, 25, -3, 'e8dcc0'), (190, 185, 11, 17, -2, '7d2f35'), (300, 184, 17, 27, -4, '3f4a62'), (326, 178, 9, 15, -2, 'e8dcc0'))]; [p.line([(x + 2, y + 1), (x + 1, y + h - 3)], c) for x, y, h, c in ((172, 181, 23, 'bfae90'), (306, 185, 24, '27304a'))]
    for x, y, L in ((244, 0, 126), (470, 0, 168), (486, 0, 146)): p.line([(x, top(x)), (x, y + L)], '2a1518'); b = p.poly([(x - 3, L), (x + 3, L), (x + 5, L + 10), (x + 8, L + 14), (x - 8, L + 14), (x - 5, L + 10)], 'a8742c'); p.put(b & (xx < x - 1), 'f0c860'); p.put(b & (xx > x + 3), '5f3a1c'); p.put((np.abs(xx - x) < 2) & (np.abs(yy - L - 15) < 2), '2a1518')
    weaver(p, 268, top(268), 206); ux = 346; uy = by((ux - A[0]) / (B[0] - A[0])); p.fig(hero(True), 'Hero', ux, int(uy) - 1)
    [p.poly([(x, 360), (x + 14, 330 - h), (x + 30, 360)], '2a1518') for x, h in ()]; return p.a
def weaver(p, x, top, y):                                # a weaver bird. She hangs by her feet, wings shut like a coat, and the needle is her beak
    p.line([(x, top), (x, y - 40)], 'f4e4c0'); D, M, L = '231521', '4a2c3f', '8a5a66'; [p.line([(x, y - 44), (x + a, y - 34), (x + a * .7, y - 26)], 'a8742c', 2) for a in (-5, 5)]
    t = p.poly([(x - 4, y - 30), (x + 4, y - 30), (x + 9, y - 52), (x + 3, y - 48), (x - 2, y - 54), (x - 7, y - 47)], D); b = p.poly(curve([(x - 9, y - 30), (x + 9, y - 30), (x + 15, y - 14), (x + 8, y + 2), (x, y + 6), (x - 8, y + 2), (x - 15, y - 14), (x - 9, y - 30)]).tolist(), M); p.put(b & (xx > x + 5), D); p.put(b & (np.abs(xx - x) < 1), D); [p.put(b & (np.abs((yy - y) + np.abs(xx - x) * .7 - k) < .9), D) for k in (-18, -11, -4, 3)]; p.put(edge(b, 0, 1), L)
    h = np.hypot(xx - x, yy - y - 9) < 6.5; p.put(h, 'e8dcc0'); p.put(h & (xx > x + 2), 'b8a488'); p.poly([(x - 2, y + 14), (x + 3, y + 14), (x + 1, y + 34)], 'c9a050'); p.put(np.hypot(xx - x + 3, yy - y - 9) < 2, '231521'); p.put((xx == x - 3) & (yy == y + 9), 'ff5a30'); th = [(x + 1, y + 33), (x + 12, y + 27), (x + 26, y + 34), (x + 40, y + 22)]; p.line(curve(th).tolist(), 'f4e4c0')

# ---------- THE GLASS HOUSE ON THE SLEEPER
def glass():
    p = Pic('c9d88a'); r = np.random.default_rng(21); ax, ay = 300, -70; u = np.arctan2(xx - ax, (yy - ay) * 1.0) ; R = np.hypot((xx - ax) * .92, yy - ay); rib = u * 9.2; ri = np.floor(rib); rg = np.floor((R - 92) / 46.); idn = r.random((40, 40)); v = idn[(ri + 20).astype(int) % 40, (rg + 3).astype(int) % 40]
    [p.put(v > a, c) for a, c in ((-1, '6f8a55'), (.30, '7f9a5c'), (.58, '93aa66'), (.80, '5f7a4e'))]; gone = v < .13; p.put(gone, 'e6dd9c'); s = (np.abs((xx * .5 + yy) % 37 - 4) < 3) & ~gone & (v > .45); p.put(s, 'b3c47e'); jag = gone & (((xx * 7 + yy * 3) % 23 < 6) & (np.minimum(np.abs(rib - ri - .5), .5) > .30)); p.put(jag, '7f9a5c')
    p.put(np.abs((R - 92) % 46 - 23) > 21.4, '39543a'); w = np.abs(rib - np.round(rib)) * R / 9.2; p.put(w < 3.2, '172a20'); p.put((w < 3.2) & (rib < np.round(rib)) & (w > 1.4), '4a6a48')
    # leaves behind the glass and in front of it, round, always round
    for x, y, q, c in ((36, 150, 44, '4d6b40'), (84, 190, 34, '3f5a36'), (600, 120, 50, '4d6b40'), (560, 60, 34, '3f5a36'), (250, 236, 30, '587847')): e = np.hypot(xx - x, yy - y) + 9 * (noise(11, 2, int(x)) - .5); p.put(e < q, c); p.put((e < q - 8) & (np.hypot(xx - x + q * .3, yy - y + q * .35) < q * .55) & (noise(5, 1, int(y)) > .4), '6f8f50')
    # she sleeps under it all
    def feathers(m, cx, cy, step, wd, cs, ph=0): d = np.hypot(xx - cx, yy - cy); a = np.arctan2(yy - cy, xx - cx); k = np.floor(d / step); n_ = np.maximum(np.round(2 * np.pi * np.maximum(k, 1) * step / wd), 4); t = (a * n_ / (2 * np.pi) + (k % 2) * .5 + ph) % 1; q = d / step - k; tip = 1 - (2 * np.abs(t - .5)) ** 2; s = q < tip * .95; tone = np.random.default_rng(3).random((400, 400))[(k + (~s)).astype(int) % 400, np.floor(a * n_ / (2 * np.pi) + (k % 2) * .5).astype(int) % 400]; p.put(m, cs[1]); p.put(m & (tone > .66), cs[2]); p.put(m & (tone < .22), cs[0]); p.put(m & (np.abs(q - tip * .95) < 1.3 / step), cs[3]); p.put(m & (np.abs(q - tip * .95 + .16) < .07) & (t < .5), cs[4]); p.put(m & (np.abs(t - .5) * wd < .6) & (q < .5) & s, cs[3])
    G = ('5a3f24', '74522a', '8d6834', '2f2015', 'c79a4e'); bk = curve([(-10, 262), (70, 246), (160, 252), (250, 262), (330, 250), (430, 196), (540, 168), (650, 176)]); body = p.poly(list(bk) + [(650, 370), (-10, 370)]); feathers(body, 640, 560, 24, 34, G); p.put(edge(body, 1) | edge(body, 2), 'f0d078')
    hd = p.poly(curve([(196, 330), (206, 292), (240, 262), (292, 250), (342, 262), (372, 298), (380, 350), (372, 372)]).tolist() + [(200, 372)]); feathers(hd, 420, 330, 17, 22, ('6d4e2a', '8c6633', 'a87f40', '3a2816', 'e0b660')); p.put(edge(hd, 1) | edge(hd, 2), 'f7dd8c')
    bk = p.poly(curve([(214, 300), (176, 304), (120, 322), (84, 346), (92, 352), (140, 350), (206, 352)]).tolist(), '6d6a5a'); p.put(bk & (yy < 326 + (214 - xx) * .16), '8f8b74'); p.put(edge(bk, 1), 'd8d4b0'); p.line(curve([(96, 349), (140, 340), (210, 334), (236, 338)]).tolist(), '3a3428', 2); p.put(np.hypot((xx - 178) / 2.2, yy - 316) < 2.6, '3a3428')
    lid = p.poly(curve([(252, 306), (268, 292), (292, 288), (314, 296), (324, 312), (290, 318), (262, 314)]).tolist(), '8a6430'); p.put(edge(lid, 1), 'ecc86c'); p.line(curve([(248, 306), (268, 317), (296, 321), (328, 312)]).tolist(), '2a1a10', 3); [p.line([(x, y), (x + dx, y + 8)], '2a1a10', 2) for x, y, dx in ((262, 315, -4), (278, 319, -2), (296, 321, 1), (313, 318, 4))]; [p.line([(248 + k * 8, 282 - k * 3 + (k > 4) * (k - 4) * 4), (252 + k * 8, 279 - k * 3 + (k > 4) * (k - 4) * 4)], 'ecc86c') for k in range(9)]
    # moss where nobody has moved for a hundred years
    mo = body & ((yy - np.argmax(body, 0)[None]) < 5 + 12 * noise(28, 2, 14)[:1]) & (noise(60, 2, 15)[:1] > .30); p.put(mo, '5f7f3a'); p.put(mo & (noise(4, 1, 16) > .62), '7fa048'); p.put(edge(mo, 1) | edge(mo, 2), 'c4dc6c'); mh = hd & ((yy - np.argmax(hd, 0)[None]) < 3 + 9 * noise(20, 2, 17)[:1]) & (xx > 262) & (xx < 356); p.put(mh, '5f7f3a'); p.put(edge(mh, 1) | edge(mh, 2), 'c4dc6c')
    # seeds that he strikes: they grow into steps
    for x, y, h in ((408, 208, 74), (452, 190, 34)): st = curve([(x, y), (x - 6, y - h * .4), (x + 3, y - h * .7), (x, y - h)]).tolist(); p.line(st, '35522c', 4); p.line([(a - 1, b) for a, b in st], '86a84c'); c = p.poly([(x - 21, y - h - 1), (x + 21, y - h - 1), (x + 13, y - h + 6), (x, y - h + 10), (x - 13, y - h + 6)], '4f7434'); p.put(edge(c, 1) | edge(c, 2), 'd8ec84'); p.put(c & (xx > x + 6), '35522c')
    for x, y in ((66, 244), (236, 254)): b = np.hypot((xx - x) / .8, yy - y + 11) < 10; p.put(b, '8f3f4a'); p.put(b & (np.hypot(xx - x + 3, yy - y + 14) < 5), 'd8737a'); p.line([(x, y), (x, y - 4)], '35522c', 3); p.poly([(x - 3, y - 21), (x, y - 27), (x + 3, y - 21)], 'f0b0a0')
    for x0, wd, k in ((120, 44, 1.16), (232, 26, 1.12), (470, 60, 1.16)): m = (xx > x0 - yy * .34) & (xx < x0 + wd - yy * .34 + yy * .08); p.shade(m, (k, k, 1.02))
    gardener(p, 572, 170); p.fig(hero(True), 'Hero', 310, 250); [p.poly(curve([(x, 360), (x + a * .3, 360 - h * .6), (x + a, 360 - h), (x + a * .5, 360 - h * .5), (x + 14, 360)]).tolist(), '1a2a1c') for x, a, h in ((6, 34, 74), (24, -30, 56), (606, -30, 60), (618, 26, 84))]; return p.a
def gardener(p, x, y):                                   # she keeps the garden in shape. Everything in it
    D, M, L = '26302a', '4d6350', '93ad84'; [p.line([(x + a, y), (x + a * .6, y - 14), (x + a * .9, y - 24)], '6a4a2a', 2) for a in (-7, 6)]; b = p.poly(curve([(x - 13, y - 26), (x - 9, y - 40), (x + 4, y - 44), (x + 18, y - 32), (x + 25, y - 18), (x + 8, y - 20), (x - 8, y - 20)]).tolist(), M); p.put(b & (yy > y - 28), D); p.put(edge(b, 1), L); ap = p.poly([(x - 12, y - 32), (x - 3, y - 34), (x + 2, y - 14), (x - 12, y - 12)], 'c9b88a'); p.put(ap & (xx > x - 4), '94825c'); p.line([(x - 6, y - 38), (x - 13, y - 50), (x - 11, y - 58)], M, 5); h = np.hypot(xx - x + 12, yy - y + 60) < 6; p.put(h, M); p.put(edge(h, 1), L); p.poly([(x - 16, y - 63), (x - 42, y - 72), (x - 18, y - 58)], 'cfd6d8'); p.poly([(x - 16, y - 57), (x - 40, y - 48), (x - 17, y - 60)], '8f9aa0'); p.put(np.hypot(xx - x + 18, yy - y + 60) < 1.6, '2a2a2a'); p.put((np.abs(xx - x + 12) < 1) & (np.abs(yy - y + 62) < 1), 'ff5a30'); p.poly([(x - 20, y - 64), (x + 2, y - 66), (x - 6, y - 72), (x - 14, y - 72)], 'a8843c')
# ---------- THE TIED-DOWN SKY: what is left of the towers would fly away if it were not chained
def chain(p, a, b, c=('2c3550', '8fa3c0'), k=1.):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; u = (xx - a[0]) * d[0] + (yy - a[1]) * d[1]; v = -(xx - a[0]) * d[1] + (yy - a[1]) * d[0]; q = u % (12 * k); on = (u >= 0) & (u <= L); e = np.hypot((q - 4 * k) / (4.6 * k), v / (2.9 * k)); p.put(on & (e < 1.05) & (e > .45), c[0]); p.put(on & (np.abs(q - 10 * k) < 3 * k) & (np.abs(v) < 1.1 * k), c[0]); p.put(on & (e < 1.05) & (e > .62) & (v < -1), c[1])
def frag(p, x, y, w, h, t, c, seed, roof=None, win=()):   # a piece of a tower: x, y the middle of its top; t: how far the wind has tipped it
    C, S = np.cos(t), np.sin(t); u = (xx - x) * C + (yy - y) * S; v = -(xx - x) * S + (yy - y) * C; j = 16 * noise(7, 2, seed)[0][np.clip(u + w, 0, W - 1).astype(int)] + 10 * np.sin(u / w * 5 + seed); m = (np.abs(u) < w / 2) & (v >= 0) & (v < h + j - 8); r = np.floor(v / 8); o = (r % 2) * 8; p.put(m, c[1]); idn = np.random.default_rng(seed).random((80, 80))[r.astype(int) % 80, np.floor((u + 400 + o) / 16).astype(int) % 80]; p.put(m & (idn > .78), c[2]); p.put(m & (idn < .16), c[0]); p.put(m & (u > w * .2), c[0]); p.put(m & (u > w * .2) & (idn > .7), c[1]); p.put(m & ((v % 8 < 1) | ((u + 400 + o) % 16 < 1)), c[3]); p.put(m & (u < -w / 2 + 3), c[4])
    [(p.put(m & (np.hypot((u - a) / 1., np.minimum(v - b, 0)) < 5.5) & (v < b + 13), c[4]), p.put(m & (np.hypot(u - a, np.minimum(v - b, 0)) < 4.2) & (v < b + 12), c[5])) for a, b in win]
    g = (np.abs(u) < w / 2 + 4) & (v >= -5) & (v < 2); p.put(g, c[2]); p.put(g & (v < -3), c[4]); p.put(g & (v > 0), c[3])
    if roof: q = (v < -5) & (v > -5 - roof) & (np.abs(u) < (w / 2 + 6) * (1 + (v + 5) / roof)); p.put(q, '4a2a44'); p.put(q & (u > 2), '35223e'); p.put(q & (np.floor(v / 5) % 2 == 0) & (u < 2), '6a3850')
    return m
def sail(q0, a, b, tip, belly, n=6, c=('a3252f', 'd9c8a4', '64182a', '9b8a7c')):      # cloth between two ends of a yard, full of wind, held at the tip
    a, b, tip = (np.array(q, float) for q in (a, b, tip)); s = np.linspace(0, 1, n + 1); e = lambda k: a + (b - a) * k; out = np.array(belly, float); p = Pic('000000'); p.a = q0.a.copy()
    for i in range(n): f = [curve([tuple(e(s[i + d])), tuple(e(s[i + d]) * .55 + tip * .45 + out * np.sin(np.pi * (.15 + .7 * s[i + d]))), tuple(e(s[i + d]) * .2 + tip * .8 + out * .6), tuple(tip + (e(s[i + d]) - tip) * .06)]) for d in (0, 1)]; m = p.poly([tuple(q) for q in np.concatenate([f[0], f[1][::-1]])], c[i % 2]); lo = p.poly([tuple(q) for q in np.concatenate([(f[0] + f[1]) / 2, f[1][::-1]])], c[2 + i % 2]) if i >= n / 2 else None
    ch = (p.a != q0.a).any(2); hole = noise(15, 2, int(abs(a[0]))) + .10 * (noise(4, 1, 5) - .5) > .74; q0.a[ch & ~hole] = p.a[ch & ~hole]; rim = ch & ~hole & (np.roll(hole, 1, 0) | np.roll(hole, 1, 1)); q0.put(rim & ch, 'e2d3ac'); p = q0
    p.line([tuple(a), tuple(b)], '4a2c28', 4); p.line([tuple(a - (0, 1)), tuple(b - (0, 1))], '9c6a4a')
def sky():
    p = Pic('14233f'); n = noise(110, 3, 6); d = np.hypot((xx - 468) / 1.25, yy - 262) / 330 + (n - .5) * .10; [p.put(d < a, c) for a, c in ((.92, '1b3155'), (.72, '26456f'), (.54, '3a6189'), (.38, '6289a3'), (.24, 'a3b7ae'), (.14, 'e6d9a8'))]; p.put(np.hypot(xx - 468, yy - 262) < 24, 'fff3c4')
    for y0, c, k, sd in ((92, '22395f', 9, 2), (150, '30507a', 11, 3)): q = noise(k * 5, 3, sd)[0] * 40; m = (yy > y0 + (xx * -.10) + np.abs((np.arange(W) % 210) - 105) * .5 - q[None] * .7) & (yy < y0 + xx * -.10 + 10 - np.abs((np.arange(W) % 210) - 105) * .12); p.put(m, c)
    FARS = ('2f4c74', '3a5a82', '466890', '294368', '7393ae', '1d3354'); [chain(p, (x, y + h - 6), (x - 120, y + h + 190), ('2f4c74', '5a7a9c'), .6) or frag(p, x, y, w, h, .16, FARS, sd, roof=ro) for x, y, w, h, sd, ro in ((76, 120, 24, 54, 4, 20), (300, 66, 20, 40, 5, None), (384, 128, 26, 50, 6, 22), (604, 60, 28, 60, 7, 24))]
    def cloud(y0, amp, cs, sd):                          # a sea of round heads
        r = np.random.default_rng(sd); h = np.full((H, W), 1e9)
        for _ in range(46): x, q = r.integers(-20, 660), r.integers(14, 44); y = y0 + r.integers(-amp, amp) + 10; h = np.minimum(h, np.hypot(xx - x, (yy - y) * 1.15) - q)
        m = (h < 0) | (yy > y0 + 14); e = nd.distance_transform_edt(m); p.put(m, cs[0]); p.put(m & (e > 5), cs[1]); p.put(m & (e > 15), cs[2]); p.put(m & (e > 32), cs[3])
    cloud(300, 10, ('e9d6b0', '8f8a9c', '5d6284', '3d4568'), 3)
    ST = ('4a4a62', '6b6876', '85808a', '2f3048', 'e2d3ac', '10162c')
    chain(p, (108, 262), (10, 420), k=1.3); chain(p, (150, 258), (76, 420), k=1.3); chain(p, (398, 214), (270, 430), k=1.3); chain(p, (580, 226), (470, 420), k=1.3)
    p.line([(150, 170), (194, 58)], '4a2c28', 4); sail(p, (166, 40), (256, 74), (178, 142), (44, 18)); frag(p, 122, 178, 92, 84, .13, ST, 11, win=((-20, 26), (12, 30)))
    p.line([(560, 116), (592, 10)], '4a2c28', 4); sail(p, (562, -8), (662, 26), (584, 92), (40, 20)); frag(p, 566, 124, 78, 100, .15, ST, 12, win=((-14, 30), (12, 58)))
    frag(p, 408, 176, 66, 40, .10, ST, 13); cloud(338, 8, ('b9ab9c', '4f5678', '323b5e', '1d2645'), 8)
    for x, y, L in ((250, 150, 60), (330, 212, 44), (470, 60, 54), (40, 84, 50), (300, 40, 38), (500, 180, 40)): p.line([(x, y), (x + L, y - L * .30)], '9fb6c4'); p.line([(x + 9, y + 4), (x + L * .6, y + 4 - L * .16)], '5f7f9c')
    [p.poly([(x, y), (x + 5, y - 2), (x + 7, y + 3), (x + 2, y + 5)], c) for x, y, c in ((176, 282, 'b3aaa8'), (196, 268, '8d8796'), (448, 236, 'b3aaa8'), (462, 224, 'cfc6b8'), (612, 246, '8d8796'))]
    kx, ky = 330, 104; k = p.poly([(kx - 22, ky - 6), (kx + 8, ky - 30), (kx + 24, ky + 2), (kx - 4, ky + 34)], 'e8d9b8'); a = p.poly([(kx + 8, ky - 30), (kx + 24, ky + 2), (kx - 4, ky + 34)], '3a4a78'); p.line([(kx + 8, ky - 30), (kx - 4, ky + 34)], '4a2c28', 2); p.line([(kx - 22, ky - 6), (kx + 24, ky + 2)], '4a2c28', 2); [p.put(np.hypot(xx - x, yy - y) < 3.2, '1a1428') for x, y in ((kx - 8, ky - 10), (kx + 11, ky - 7))]; [p.put(np.hypot(xx - x, yy - y) < 1.1, 'ff5a30') for x, y in ((kx - 8, ky - 10), (kx + 11, ky - 7))]; p.poly([(kx - 5, ky + 4), (kx + 6, ky + 5), (kx - 2, ky + 17)], 'c9862c'); tl = curve([(kx - 4, ky + 34), (kx - 22, ky + 46), (kx - 14, ky + 62), (kx - 38, ky + 72), (kx - 58, ky + 66)]); p.line(tl.tolist(), '4a2c28'); [p.poly([(x - 6, y - 4), (x, y), (x + 6, y - 4), (x + 5, y + 4), (x, y), (x - 6, y + 4)], 'b8323a') for x, y in tl[[14, 30, 48, 64]]]
    p.fig(hero(True), 'Hero', 410, 170); return p.a

# ---------- THE BIRD OF BONES: he climbs her back, and what burned her comes up behind him
def bones():
    p = Pic('150a1e'); n = noise(80, 3, 7); g = yy / H + (n - .5) * .34 - .12 * np.abs(xx - 320) / 320; [p.put(g > a, c) for a, c in ((.22, '1d0d29'), (.42, '2a1038'), (.60, '431549'), (.74, '6b1b5c'), (.86, 'a32a6c'))]
    sp = lambda k: (250 + 150 * (k - .5) + 62 * np.sin(k * 3.6 + .3), 372 - 390 * k); rng = np.random.default_rng(4)
    def rib(x, y, side, R, dr, w, c, back):              # one long bent bone, thick at the back and thin at the end
        q = curve([(x, y), (x + side * R * .45, y - 24 * dr), (x + side * R * .95, y + 8 * dr), (x + side * R * 1.08, y + 62 * dr), (x + side * R * .82, y + 116 * dr), (x + side * R * .5, y + 138 * dr)], 10); m = np.zeros((H, W), bool); lt = m.copy(); dk = m.copy()
        for i in range(len(q) - 1): z = w * (1 - .72 * i / len(q)); a, b = q[i], q[i + 1]; m |= p.mask(lambda d: (d.line([tuple(a), tuple(b)], fill=1, width=int(max(2, z))), d.ellipse([a[0] - z / 2, a[1] - z / 2, a[0] + z / 2, a[1] + z / 2], fill=1)))
        p.put(m, c[1]); p.put(edge(m, 2) | edge(m, 1), c[0]); p.put(edge(m, -3) | edge(m, -2) | edge(m, -1), c[2]); lo = (edge(m, -1) | edge(m, -2)) & (yy > 170); p.put(lo, c[3])
    BK = ('5a3a5e', '43284c', '2c1838', '8f2f6e'); BN = ('f4e8c8', 'cdb898', '856a78', 'e85a9a')
    for k in (.21, .44, .67, .90): x, y = sp(k); [rib(x, y - 8, s, 226 - 50 * k, .60, 15, BK, True) for s in (-1, 1)]
    # her fire: it is not his. It is pale and wrong, and it climbs
    fl = 308 + 26 * noise(30, 2, 5)[0] - 30 * noise(13, 2, 6)[0] ** 2 - 60 * np.maximum(0, noise(19, 1, 9)[0] - .62); [p.put(yy > fl + o, c) for o, c in ((-7, '7a1f66'), (0, 'c8317c'), (12, 'f0689c'), (25, 'ffb0b8'), (40, 'fff0dc'))]
    for k in (.10, .33, .56, .79, 1.02): x, y = sp(k); [rib(x, y, s, 196 - 60 * k, .56, 25, BN, False) for s in (-1, 1)]
    ks = np.linspace(.02, 1.04, 14)
    for k in ks:
        x, y = sp(k); x2, y2 = sp(k + .01); t = np.arctan2(x2 - x, y - y2); C, S = np.cos(t), np.sin(t); u = (xx - x) * C + (yy - y) * S; v = -(xx - x) * S + (yy - y) * C; w = 25 - 5 * k; b = (np.abs(u) < w - 3 * np.cos(np.clip(v / 9, -1, 1) * 3.1)) & (np.abs(v) < 10.5); e = np.hypot(u, v) < 6
        sp_ = (np.abs(v + np.abs(u) * .26 - 1) < 4.6 - np.abs(u) * .055) & (np.abs(u) < w + 21); p.put(sp_, 'a8907f'); p.put(edge(sp_, 1), 'f4e8c8'); p.put(b, 'cdb898'); p.put(b & (u > w * .3), 'a8907f'); p.put(b & (v > 5), '856a78'); p.put(b & (v < -7.5), 'fff6dc'); p.put(e, '3a1a40'); p.put(np.hypot(u, v) < 4, 'e85a9a' if k < .7 else 'a32a6c'); p.put(np.hypot(u, v) < 2, 'ffd6c8'); p.put(edge(b | sp_, -1) & (yy > 150), 'e85a9a'); p.put(b & (np.abs(u - v * .5 + w * .5) < .7) & (v > -4), '856a78')
    for _ in range(74): x, y = int(rng.integers(20, 620)), int(330 - 320 * rng.random() ** 1.7); p.put((np.abs(xx - x) < 1 + (y > 220)) & (yy == y), rng.choice(('f0689c', 'ffb0b8', 'c8317c')))
    # her skull hangs over everything and looks down at him
    X, Y = 470, 58; s = p.poly(curve([(X + 70, Y - 70), (X + 6, Y - 54), (X - 28, Y - 26), (X - 40, Y + 6), (X - 34, Y + 26), (X - 4, Y + 32), (X + 26, Y + 24), (X + 62, Y + 4), (X + 92, Y - 40)]).tolist(), 'cdb898'); p.put(s & (xx + yy > X + Y + 24), 'a8907f'); p.put(edge(s, 1) | edge(s, 2) | edge(s, 0, 1), 'f4e8c8'); p.put(edge(s, -1) | edge(s, -2), 'c25a8a'); bk = p.poly(curve([(X - 36, Y - 2), (X - 66, Y + 14), (X - 90, Y + 50), (X - 94, Y + 84), (X - 76, Y + 62), (X - 52, Y + 44), (X - 28, Y + 30)]).tolist(), 'b79f82'); p.put(edge(bk, 1) | edge(bk, 2) | edge(bk, 0, 1), 'f4e8c8'); p.put(edge(bk, -1) | edge(bk, -2), 'e85a9a'); p.line(curve([(X - 90, Y + 68), (X - 66, Y + 36), (X - 34, Y + 14)]).tolist(), '3a1a40', 2)
    ey = np.hypot((xx - X - 2) / 1.2, yy - Y + 4) < 15; p.put(np.hypot((xx - X - 2) / 1.2, yy - Y + 4) < 17, '856a78'); p.put(ey, '150a1e'); p.put(np.hypot(xx - X + 2, yy - Y) < 5, 'c8317c'); p.put(np.hypot(xx - X + 2, yy - Y) < 2.4, 'ffd6c8'); p.put(np.hypot((xx - X + 47) / 1.8, yy - Y - 14) < 2.5, '3a1a40'); p.line([(X + 20, Y - 40), (X + 30, Y - 22), (X + 26, Y - 8), (X + 38, Y + 4)], '856a78')
    k = ks[7]; x, y = sp(k); p.fig(hero(True), 'Hero', x - 30, int(y) - 3); p.poly([(0, 0), (70, 0), (44, 40), (30, 110), (14, 170), (0, 190)], '0b0512'); p.poly([(640, 150), (640, 360), (596, 360), (612, 280), (622, 210)], '0b0512'); return p.a

# ---------- THE HOUSE OF WAX: the warmest room of the game, and everybody who came before him is still in it
def wax():
    p = Pic('7a3a16'); d = np.hypot((xx - 330) / 1.5, yy - 170) / 260 + (noise(90, 3, 8) - .5) * .16; [p.put(d < a, c) for a, c in ((.95, '9c4f1c'), (.74, 'c06c22'), (.54, 'dc8c2e'), (.36, 'f0ad48'), (.20, 'f9cd74'))]; rng = np.random.default_rng(17)
    def flame(x, y, s=1.): e = np.hypot((xx - x) / (2.6 * s), (yy - y + 4 * s) / np.where(yy < y - 4 * s, 6.5 * s, 3.4 * s)); p.put(e < 1, 'ff9a2a'); p.put(e < .68, 'ffd860'); p.put(e < .36, 'fffbe0')
    def candle(x, y, w, c, base, sd, fire=True):         # its top has run, its sides have run over that
        q = np.random.default_rng(sd); m = (np.abs(xx - x) < w / 2) & (yy > y + 2 * np.sin(xx * .9 + sd)) & (yy < base); p.put(m, c[1]); p.put(m & (xx < x - w * .22), c[2]); p.put(m & (xx > x + w * .2), c[0]); p.put(m & (yy < y + 9), c[3])
        for k in range(int(w // 5) + 1): dx = x - w / 2 + k * 5 + 1; L = q.integers(8, 46); r = (np.abs(xx - dx) < 2) & (yy > y) & (yy < y + L) & (yy < base) | (np.hypot(xx - dx, yy - y - L) < 2.7) & (yy < base); p.put(r, c[2]); p.put(r & (xx > dx), c[1])
        fire and (p.put((np.abs(xx - x) < 1) & (yy > y - 4) & (yy < y + 2), '3a1a10'), flame(x, y - 3, .8 + w / 40))
    FC, IV, RD = ('a85a1e', 'c47628', 'd68d38', 'f0b45a'), ('b98a50', 'e2bd80', 'f8e4b4', 'fff6d8'), ('5e1418', '8f1f22', 'c23a30', 'e8694a')
    for x in range(8, 640, 17): candle(x, int(120 + 60 * np.abs(np.sin(x / 47.)) + rng.integers(-20, 30)), int(rng.integers(8, 13)), FC, 320, x, True)
    def stand(cx, w, top, base, n_, sd):                 # candles that have grown together until they carry the roof
        q = np.random.default_rng(sd); xs = np.linspace(cx - w / 2, cx + w / 2, n_); order = q.permutation(n_); [candle(xs[i], int(top + abs(xs[i] - cx) * 1.1 + q.integers(0, 26)), int(q.integers(12, 19)), RD if q.random() < .24 else IV, base, sd + i) for i in order]
    # the roof has melted too and comes down in drops
    rf = 26 + 14 * noise(40, 2, 3)[0] + 34 * np.maximum(0, noise(11, 1, 4)[0] - .6) * 2.4 + 40 * np.exp(-((np.arange(W) - 86) / 46.) ** 2) + 46 * np.exp(-((np.arange(W) - 566) / 50.) ** 2); r = yy < rf; p.put(r, 'b98a50'); p.put(r & (yy < rf - 7), '94602e'); p.put(r & (yy < rf - 20), '6b3c1c'); p.put(edge(r, -1) | edge(r, -2), 'fbe6b0')
    FL = 292; stand(84, 92, 66, FL + 20, 8, 40); stand(566, 100, 74, FL + 20, 9, 70); stand(196, 40, 196, FL + 12, 4, 90); stand(462, 34, 214, FL + 12, 3, 97)
    # those who came before him: a wing, a beak, a hand of claws, and the wax over them
    def caught(x, y, f):
        w = p.poly(curve([(x, y), (x + f * 20, y - 30), (x + f * 44, y - 40), (x + f * 40, y - 16), (x + f * 28, y + 6), (x + f * 12, y + 16)]).tolist(), 'e2bd80'); [p.line([(x + f * 5, y + 1), (x + f * a, y + b)], 'b98a50', 2) for a, b in ((40, -34), (40, -18), (30, 1))]; p.put(edge(w, 1) | edge(w, 2), 'fff6d8'); h = np.hypot(xx - x + f * 3, yy - y + 20) < 9; p.put(h, 'e2bd80'); p.put(edge(h, 1) | edge(h, 2), 'fff6d8'); bk = p.poly([(x + f * 3, y - 26), (x + f * 26, y - 15), (x + f * 3, y - 14)], 'f8e4b4'); p.put(np.hypot(xx - x - f * 0, yy - y + 21) < 2.6, '5a2c14'); [p.put((np.abs(xx - x - f * a) < 1.6) & (yy > y + b) & (yy < y + b + L), 'f8e4b4') for a, b, L in ((14, -18, 15), (30, 2, 22), (39, -18, 16))]
    caught(112, 178, 1); caught(536, 196, -1); caught(66, 250, 1)
    # a small chair. It is the only thing in here that has not melted
    cx = 330; ha = np.hypot(xx - cx, yy - 206); p.put((ha < 62) & (ha > 58) & (yy < FL), 'fff0c0'); p.put((np.hypot(xx - cx, yy - 206) < 72) & (ha > 70) & (yy < FL), 'fbdc90'); [p.put((np.abs(xx - cx) < w) & (yy >= y) & (yy < y + 9), c) for w, y, c in ((44, 283, 'b98a50'), (33, 274, 'cfa264'), (22, 265, 'e2bd80'))]; [p.put((np.abs(xx - cx) < w) & (yy >= y) & (yy < y + 2), 'fff6d8') for w, y in ((44, 283), (33, 274), (22, 265))]
    D, E = '2a1216', '6a3024'; p.put((np.abs(xx - cx) < 12) & (yy > 212) & (yy < 246), D); p.poly([(cx - 12, 213), (cx - 12, 204), (cx - 6, 210), (cx, 198), (cx + 6, 210), (cx + 12, 204), (cx + 12, 213)], D); p.put((np.abs(xx - cx) < 14) & (yy > 243) & (yy < 249), D); [p.put((np.abs(xx - cx - a) < 1.6) & (yy > 230) & (yy < 265), D) for a in (-12, 12)]; p.put((xx == cx - 12) & (yy > 206) & (yy < 264), E); p.put((np.abs(xx - cx) < 8) & (yy > 216) & (yy < 240), '8f1f22'); p.put((np.abs(xx - cx) < 8) & (yy > 216) & (yy < 219), 'c23a30'); p.put((np.abs(xx - cx) < 14) & (yy == 244), E)
    # the floor is soft: it holds every step he takes
    f = FL + 2.4 * np.sin(xx / 23.) + 2 * noise(16, 2, 9)[:1]; fm = yy > f; p.put(fm, 'e2bd80'); p.put(yy > f + 9, 'cfa264'); p.put(yy > f + 24, 'b98a50'); p.put(yy > f + 42, '8f5f32'); p.put(edge(fm, 1) | edge(fm, 2), 'fff6d8')
    for x, w, k in ((226, 40, 50), (408, 58, 44), (520, 34, 62), (120, 50, 36)): m = fm & (yy < f + 5 + k * np.exp(-((xx - x) / (w * .3)) ** 2) * (.6 + .4 * np.sin(xx * .8))) & (np.abs(xx - x) < w); p.put(m, '8f1f22'); p.put(m & (yy < f + 3), 'e8694a'); p.put(m & (np.sin(xx * .8) > .5) & (yy > f + 3), 'c23a30')
    for x in (150, 172, 194, 216): e = np.hypot((xx - x) / 5., (yy - f - 1) / 3.) < 1; p.put(e, 'b98a50'); p.put(e & (yy > f + 2), 'fff6d8')
    for x, s in ((284, 1), (376, -1), (420, 1)): bearer(p, x, FL + 1, s) if x == 420 else None
    p.fig(hero(), 'Hero', 246, FL + 4); return p.a
def bearer(p, x, y, f):                                  # a servant with a candle on its head. It is running down over its own eyes
    C, S, L = 'e2bd80', 'b98a50', 'fff6d8'; r = p.poly(curve([(x - 12, y), (x - 9, y - 18), (x - 6, y - 31), (x + 6, y - 31), (x + 10, y - 16), (x + 14, y)]).tolist() , '8f1f22'); p.put(r & (xx > x + 3), '5e1418'); p.put(edge(r, 0, 1), 'e8694a'); [p.put(r & (np.abs(xx - x - a - (yy - y) * b) < .8), '5e1418') for a, b in ((-5, .1), (1, 0))]
    h = np.hypot(xx - x, yy - y + 37) < 8; p.put(h, C); p.put(h & (xx > x + 2), S); p.put(edge(h, 1), L); p.poly([(x - 5, y - 41), (x - 24, y - 33), (x - 5, y - 33)], S); p.line([(x - 5, y - 41), (x - 23, y - 34)], L); p.put(np.hypot(xx - x + 3, yy - y + 38) < 2, '2a1216'); c = (np.abs(xx - x - 1) < 4) & (yy > y - 60) & (yy < y - 43); p.put(c, 'f8e4b4'); p.put(c & (xx > x + 2), S); [p.put((np.abs(xx - x - a) < 1.6) & (yy > y - 44) & (yy < y - 44 + k), L) for a, k in ((-6, 13), (-1, 9), (5, 17))]; e = np.hypot((xx - x - 1) / 3.4, (yy - y + 66) / np.where(yy < y - 66, 9, 5)); p.put(e < 1, 'ff9a2a'); p.put(e < .6, 'ffe88a'); p.line([(x - 7, y - 24), (x - 18, y - 19), (x - 24, y - 26)], '8f1f22', 4); p.line([(x - 27, y - 42), (x - 22, y - 10)], '5a2c14', 2); p.poly([(x - 31, y - 42), (x - 24, y - 43), (x - 29, y - 56)], 'cfd2d0')
def show(names):
    ims = []
    for n in names: a = globals()[n](); Image.fromarray(a).save(f'{OUT}/{n}.png'); Image.fromarray(a).resize((W * 2, H * 2), 0).save(f'{OUT}/{n}_2x.png'); print(n)
    fs = sorted(f for f in os.listdir(OUT) if f.endswith('.png') and not f.endswith('_2x.png') and f != 'all.png'); c = 2; o = Image.new('RGB', (c * (W + 8), -(-len(fs) // c) * (H + 8)))
    [o.paste(Image.open(f'{OUT}/{f}'), ((i % c) * (W + 8), i // c * (H + 8))) for i, f in enumerate(fs)]; o.save(f'{OUT}/all.png')
if __name__ == '__main__': show(sys.argv[1:])
