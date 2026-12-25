# One picture of every region, as WORLDS.md decides it: 640x360 dots, with the hero and somebody who lives there. Not the game yet: this is where a place is found.
#   py -3 worlds.py book street ...      -> Temp/worlds/<name>.png and all of them side by side in Temp/worlds/all.png
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
import small as sm
W, H = 640, 360; OUT = os.path.join(sm.ROOT, 'Temp', 'worlds'); os.makedirs(OUT, exist_ok=True)
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)); yy, xx = np.mgrid[0:H, 0:W]
def noise(k, o=2, seed=0, w=W, h=H):
    r = np.random.default_rng(seed + k * 7); a = np.zeros((h, w)); t = 0; g = 1.
    for _ in range(o): z = r.random((h // k + 3, w // k + 3)); a += g * nd.zoom(z, k, order=1)[:h, :w]; t += g; g *= .5; k = max(2, k // 2)
    a /= t; return (a - a.min()) / np.ptp(a)
class Pic:                                               # a picture painted straight in colours
    def __init__(s, c): s.a = np.zeros((H, W, 3), 'u1'); s.a[:] = hx(c)
    def mask(s, f): im = Image.new('1', (W, H)); f(ImageDraw.Draw(im)); return np.asarray(im).copy()
    def put(s, m, c): s.a[m] = hx(c) if isinstance(c, str) else c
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
    q = np.array(pts, float); t, _ = splprep(q.T, s=0, k=3); return np.stack(splev(np.linspace(0, 1, len(pts) * k), t), 1)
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
def show(names):
    ims = []
    for n in names: a = globals()[n](); Image.fromarray(a).save(f'{OUT}/{n}.png'); Image.fromarray(a).resize((W * 2, H * 2), 0).save(f'{OUT}/{n}_2x.png'); print(n)
    fs = sorted(f for f in os.listdir(OUT) if f.endswith('.png') and not f.endswith('_2x.png') and f != 'all.png'); c = 2; o = Image.new('RGB', (c * (W + 8), -(-len(fs) // c) * (H + 8)))
    [o.paste(Image.open(f'{OUT}/{f}'), ((i % c) * (W + 8), i // c * (H + 8))) for i, f in enumerate(fs)]; o.save(f'{OUT}/all.png')
if __name__ == '__main__': show(sys.argv[1:])
