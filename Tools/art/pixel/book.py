# The inside of a painted book, drawn and described in one go. The words are the ground. Units: 1 = 16 dots, y goes up in the world and down in a picture.
#   py -3 Tools/art/pixel/book.py     -> Assets/Sprites/Pixel/Places/Book, place_Book.json, Temp/places/Book.png       then in Unity: Ashenlum > Places > The painted book
# He comes from the sky at the right edge of the right page, so he goes against the reading. Down the page, over the fold, past the torn hole, to the empty page of the Librarian.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import worlds as w
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Book'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 248, 100); art = {}
PAPER, PLIGHT, PSHADE, STAIN, PEDGE = 'e8d5a8', 'f2e4c0', 'dac390', 'c9ae76', 'a5834e'
INK, INKD, INKL = '2f2860', '1b163c', '5a50a0'; RED, REDD, REDL = 'b4302c', '741a26', 'e2684c'; BLUE, BLUED, BLUEL = '2d5ca4', '1b3670', '6a9ed0'; GREEN, GREEND, GREENL = '4a7f52', '2a5038', '8ab468'; GOLD, GOLDD, GOLDL, GOLDW = 'd6992a', '8c561c', 'f4d470', 'fff6cc'; ROSE, ROSED = 'd99a8c', 'a8605e'
book = dict(box=BOX, start=[231., 61.1], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[], reads=[], papers=[])
def keep(name, a): a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def save(name, p, clear=True): keep(name, np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]))
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor=(0, 0), follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))
def off(m, dy, dx=0): return m & ~np.pad(m, ((max(dy, 0), max(-dy, 0)), (max(dx, 0), max(-dx, 0))))[max(-dy, 0):max(-dy, 0) + m.shape[0], max(-dx, 0):max(-dx, 0) + m.shape[1]]
def moved(m, dy, dx): return np.pad(m, ((max(dy, 0), max(-dy, 0)), (max(dx, 0), max(-dx, 0))))[max(-dy, 0):max(-dy, 0) + m.shape[0], max(-dx, 0):max(-dx, 0) + m.shape[1]]

# ==== PAPER ====   light by itself. The writing of the other side shows through
def paper(p): p.put(w.xx >= 0, PAPER); n = noise(90, 3, 4); p.put(n > .60, 'e2cd9c'); p.put(n < .33, 'eedeb6'); m = noise(50, 2, 9); p.put(m > .88, 'dac38f'); f = noise(3, 1, 5); p.put(f > .975, STAIN)
back('back_0', 640, 600, 1., paper, False)
def cinzel(px, weight=800): f = w.font('Cinzel-VariableFont_wght.ttf', int(px)); f.set_variation_by_axes([weight]); return f
def write(p, t, x, y, px, c, weight=800, shadow=None):                              # x, y: upper left corner of the letters. Gives back where they are
    g = w.words(t, cinzel(px, weight)); m = np.zeros((w.H, w.W), bool); x, y = int(x), int(y); h, W_ = min(g.shape[0], w.H - y), min(g.shape[1], w.W - x); m[y:y + h, x:x + W_] = g[:h, :W_]
    if shadow: p.put(moved(m, 2, 2) & ~m, shadow)
    p.put(m, c); return m
def ghost(p):
    r = np.random.default_rng(2); T = ('THE KING IS THE SUN', 'IT WAS ALWAYS DAY', 'NOBODY ASKED', 'SO IT IS WRITTEN', 'THE LAMPS ARE LIT')
    for i, y in enumerate(range(10, w.H - 60, 74)): m = np.zeros((w.H, w.W), bool); q = Pic(); write(q, T[i % 5], r.integers(20, 420), y, 58, 'ffffff'); p.put(q.m[:, ::-1], 'dfcb9a')
back('back_1', 1280, 560, .7, ghost)

# ==== ORNAMENT ====
def leaf(p, x, y, a, L, c, cd, cl, W=.36):
    xx, yy = w.xx, w.yy; u = (xx - x) * np.cos(a) + (yy - y) * np.sin(a); v = -(xx - x) * np.sin(a) + (yy - y) * np.cos(a); k = np.clip(u / L, 0, 1); m = (u > 0) & (u < L) & (np.abs(v) < L * W * np.sin(np.pi * k ** .8) ** .8); p.put(m, c); p.put(m & (v > 0), cd); p.put(m & (np.abs(v) < .7) & (k > .1) & (k < .85), cl)
def ball(p, x, y, q, c=GOLD, cd=GOLDD, cl=GOLDL): d = np.hypot(w.xx - x, w.yy - y); p.put(d < q + 1, cd); p.put(d < q, c); p.put(np.hypot(w.xx - x + q * .3, w.yy - y + q * .3) < q * .45, cl)
def flower(p, x, y, q, c, cd): [ball(p, x + q * np.cos(a), y + q * np.sin(a), q * .62, c, cd, 'f6e0c8') for a in np.arange(5) * 1.257 + .4]; ball(p, x, y, q * .5)
def spray(p, pts, sd, c=GREEND, wide=2, step=17, gold=True):                        # a tendril with leaves, golden drops on hairs, now and then a flower
    q = np.array(curve(pts)); r = np.random.default_rng(sd); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; p.line(q.tolist(), c, wide); n = 0
    for s in np.arange(step, L[-1], step):
        i = min(int(np.searchsorted(L, s)), len(q) - 2); a = np.arctan2(*(q[i + 1] - q[i])[::-1]); side = 1 if n % 2 else -1; x, y = q[i]; b = a + side * r.uniform(.7, 1.2); n += 1; k = r.random()
        if k < .52: C = ((GREEN, GREEND, GREENL), (GREEN, GREEND, GREENL), (BLUE, BLUED, BLUEL), (RED, REDD, REDL))[r.integers(0, 4)]; leaf(p, x, y, b, r.uniform(11, 17), *C)
        elif k < .88 and gold: e = (x + 13 * np.cos(b), y + 13 * np.sin(b)); p.line([(x, y), e], INK); ball(p, *e, 2.6)
        else: e = (x + 12 * np.cos(b), y + 12 * np.sin(b)); p.line([(x, y), e], c, wide); flower(p, *e, 4.4, *((ROSE, ROSED), (BLUEL, BLUED))[r.integers(0, 2)])
def curl(p, cx, cy, q, a0, d, sd, c=GREEND, turns=1.35, **k): t = np.linspace(0, turns * 2 * np.pi, 26); R = q * (1 - .78 * t / t[-1]); spray(p, [(cx + r_ * np.cos(a0 + d * v), cy + r_ * np.sin(a0 + d * v)) for r_, v in zip(R, t)], sd, c, **k)
def frame(p, x0, y0, x1, y1, t=9):                                                  # leaf of gold round a picture, with a dark line on both sides
    xx, yy = w.xx, w.yy; d = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum(yy - y0, y1 - 1 - yy)); m = (d >= 0) & (d < t); p.put(m, GOLD); p.put(m & (d < 1), INKD); p.put(m & (d >= t - 1), INKD); p.put(m & (d == 2), GOLDL); p.put(m & (d == t - 3), GOLDD); s = m & (d > 2) & (d < t - 3) & (((xx + yy) % 46) < 9); p.put(s, GOLDW); return d >= t
def diaper(p, m, a, b, c, k=22):                                                    # the pattern old painters put where we put the sky
    u, v = (w.xx + w.yy) % k, (w.xx - w.yy) % k; p.put(m, a); p.put(m & ((np.floor((w.xx + w.yy) / k) + np.floor((w.xx - w.yy) / k)) % 2 == 0), b); p.put(m & ((u < 1) | (v < 1)), c); q = (np.hypot(u - k / 2, v - k / 2) < 2.2); p.put(m & q, GOLD)

# ==== LINES ====   a line of writing with a golden rule on it: gold is what carries him
def rule(p, x0=0, x1=None, y=2): m = (w.xx >= x0) & (w.xx < (x1 or w.W)) & (w.yy >= y) & (w.yy < y + 5); p.put(m, GOLD); p.put(m & (w.yy < y + 1), GOLDW); p.put(m & (w.yy == y + 1), GOLDL); p.put(m & (w.yy >= y + 4), GOLDD); p.put((w.xx >= x0) & (w.xx < (x1 or w.W)) & (w.yy == y + 5), INKD)
def line(name, t, x0, x1, y, c=INK, first=RED, order=-2, solid=True, px=50, up=False):        # up: he can also come through it from below
    W = int((x1 - x0) * D)
    def f(p):
        q = w.words(t, cinzel(px)).shape[1]; k = px * (W - 12) / q; k = min(k, px * 1.25); m = write(p, t, 6, 11, k, c, 800, STAIN); p.put(off(m, 1), INKL if c == INK else REDL if c == RED else BLUEL); p.put(m & (w.xx < 6 + w.words(t[0], cinzel(k)).shape[1]), first); rule(p)
    piece(name, W, 66, f); hang(name, x0, y, order, (0, 2)); solid and (stand(name, [(x0, y), (x1, y)]) if up else stand(name, [(x0, y - .12), (x0 + .25, y), (x1 - .25, y), (x1, y - .12), (x1 - .2, y - .5), (x0 + .2, y - .5)], False, True))      # the ends lean a little: two lines side by side must not catch his feet
READ = 0
def read(t, x0, y, speed=12., px=50):                                              # every word by itself, so that they can go one after the other
    global READ; X = x0; ws = []
    for j, t_ in enumerate(t.split()):
        W = w.words(t_, cinzel(px)).shape[1] + 14; n = f'read_{READ}_{j}'; piece(n, W, 66, lambda p: (p.put(off(write(p, t_, 7, 11, px, BLUE, 800, STAIN), 1), BLUEL), rule(p))); ws.append(dict(file=n, x=round(X, 3), w=W / D)); X += W / D
    book['reads'].append(dict(name=f'read {READ}', y=y, speed=speed, back=4., words=ws)); READ += 1; return X

# ==== THE RIGHT PAGE ====
line('begin', 'HERE BEGINS', 212, 246, 60, RED, BLUE, up=True)
def initial_h(p):                                                                  # H, as tall as a house: two towers and a bridge. The hearth stands on the bridge
    xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; m = frame(p, 0, 0, W_, H_, 11); n = noise(60, 2, 3); p.put(m, BLUE); p.put(m & (n > .62), '2a5296'); p.put(m & (n < .3), '3566ae'); d = np.minimum(np.minimum(xx, W_ - 1 - xx), np.minimum(yy, H_ - 1 - yy)); p.put((d == 15) & m, GOLDL)
    keep_ = p.m.copy(); [curl(p, x, y, q, a, s, sd, 'c8d8b0', step=20) for x, y, q, a, s, sd in ((208, 96, 66, 1.5, 1, 1), (208, 226, 60, -1.6, -1, 2), (208, 420, 74, 1.5, -1, 3), (208, 540, 52, -1.5, 1, 4), (52, 120, 34, 0, 1, 5), (364, 120, 34, 3.1, -1, 6), (52, 480, 36, 0, -1, 7), (364, 480, 36, 3.1, 1, 8), (52, 300, 36, 0, 1, 9), (364, 300, 36, 3.1, -1, 10))]; p.m &= keep_
    by = (80 - 60) * D; L = np.zeros(xx.shape, bool)
    for x0, x1 in ((74, 154), (262, 342)): L |= (xx >= x0) & (xx < x1) & (yy > 44) & (yy < H_ - 44); [L.__ior__((np.abs(xx - (x0 + x1) / 2) < 40 + 18 * np.clip(1 - np.abs(yy - y) / 20, 0, 1) ** 2 + 4) & (np.abs(yy - y) < 20)) for y in (52, H_ - 52)]
    L |= (xx >= 150) & (xx < 266) & (yy >= by) & (yy < by + 46); i = nd.distance_transform_edt(L); p.put(nd.binary_dilation(L, iterations=3), GOLDD); p.put(nd.binary_dilation(L, iterations=2), GOLD); p.put(L, RED); p.put(L & (off(L, 2) | off(L, 0, 2)), REDL); p.put(L & (off(L, -3) | off(L, 0, -3)), REDD); p.put(L & (np.abs(i - 9) < .8), GOLDL)
    for x in (114, 302): [ (ball(p, x, y, 5), [leaf(p, x, y, a, 15, GOLDL, GOLD, GOLDD) for a in (.6, 2.5, -.6, -2.5)]) for y in range(100, H_ - 80, 62) if abs(y - by - 20) > 30]
    m = (xx >= 26) & (xx < W_ - 26) & (yy >= by - 2) & (yy < by + 4); p.put(m, GOLD); p.put(m & (yy < by), GOLDW); p.put(m & (yy == by + 3), GOLDD)
piece('initial_h', 26 * D, 38 * D, initial_h); hang('initial_h', 186, 80, -8); stand('bar of the H', [(186, 60), (212, 60), (211.8, 59.4), (186.2, 59.4)], False, True); stand('top of the H', [(186, 80), (212, 80), (211.8, 79.4), (186.2, 79.4)])
read('ALL LAMPS WERE LIT', 151, 60)
line('filler', 'AMEN', 134, 149, 60, BLUE, RED); line('l2', 'THE KING SAID IT WAS NEVER DARK', 146, 183, 47); line('l3', 'AND THEY WROTE IT DOWN', 176, 206, 35, BLUE, RED); line('l4', 'AND CUT THE REST', 206, 228, 23)
def bird(p, x, y, h, robe, dark, lit, crown=False, look=1):                        # a small painted person of the court
    xx, yy = w.xx, w.yy; p.poly([(x - h * .30, y), (x - h * .16, y - h * .62), (x + h * .16, y - h * .62), (x + h * .30, y)], dark); p.poly([(x - h * .24, y - 1), (x - h * .12, y - h * .6), (x + h * .10, y - h * .6), (x + h * .16, y - 1)], robe); p.line([(x - h * .05, y - 2), (x - h * .02, y - h * .56)], lit, 2); p.put((xx > x - h * .30) & (xx < x + h * .30) & (yy > y - 5) & (yy < y - 2), GOLD)
    d = np.hypot(xx - x, (yy - y + h * .74) * .9); p.put(d < h * .16, INKD); p.put(d < h * .135, 'e9dcc4'); p.put((d < h * .135) & (xx * look < (x - h * .03) * look), 'c4ac94'); p.poly([(x + look * h * .10, y - h * .80), (x + look * h * .36, y - h * .70), (x + look * h * .10, y - h * .66)], GOLD); p.line([(x + look * h * .10, y - h * .73), (x + look * h * .34, y - h * .70)], GOLDD); p.put(np.hypot(xx - x - look * h * .05, yy - y + h * .77) < max(1.2, h * .026), INKD)
    if crown: p.poly([(x - h * .14, y - h * .86), (x - h * .17, y - h * 1.04), (x - h * .07, y - h * .94), (x, y - h * 1.08), (x + h * .07, y - h * .94), (x + h * .17, y - h * 1.04), (x + h * .14, y - h * .86)], GOLD); p.line([(x - h * .14, y - h * .86), (x + h * .14, y - h * .86)], GOLDD, 2)
def night(p, m, y0, y1, stars=60, sd=3):                                            # what lies behind the paper
    g = np.clip((w.yy - y0) / max(1, y1 - y0), 0, 1) + .10 * (noise(60, 2, sd) - .5); [p.put(m & (g >= a), c) for a, c in ((-1, '10143a'), (.30, '171f52'), (.55, '22306c'), (.76, '33488a'), (.92, '4f6aa6'))]; q = np.random.default_rng(sd)
    for a, b, k in zip(q.integers(0, w.W, stars), q.integers(int(y0), int(y1), stars), q.random(stars)): d = np.abs(w.xx - a) + np.abs(w.yy - b); p.put(m & (d < (1 if k < .6 else 2)), 'cfd8f0' if k > .3 else '8f9fd0')
def torn(p, m, sd=1): e = nd.binary_dilation(m, iterations=5) & ~m; e2 = nd.binary_dilation(m, iterations=8) & ~nd.binary_dilation(m, iterations=5); p.put(e2, STAIN); p.put(e, 'fbf3dc'); p.put(e & moved(m, -2, -2), PEDGE)
def court(p):                                                                      # the king and his people. One of them has been cut out of it with a knife
    xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; m = frame(p, 0, 0, W_, H_, 13); fl = H_ - 4 * D; diaper(p, m & (yy < fl), BLUE, BLUED, '5a84c0', 30)
    for x, h_, c, cd, rf in ((78, 210, ROSE, ROSED, BLUE), (150, 262, 'e4c8a0', 'b48c64', RED), (W_ - 150, 262, 'e4c8a0', 'b48c64', RED), (W_ - 78, 210, ROSE, ROSED, BLUE)):
        t = (np.abs(xx - x) < 30) & (yy > fl - h_) & (yy < fl) & m; p.put(t, c); p.put(t & (xx > x + 10), cd); p.put(t & (yy % 14 < 1), cd); p.put(t & (np.abs(xx - x) > 28), INKD); [p.put(t & (np.hypot(xx - x, np.minimum(yy - y, 0)) < 7) & (yy < y + 15), INKD) for y in range(int(fl - h_ + 34), int(fl - 30), 56)]; p.poly([(x - 38, fl - h_), (x, fl - h_ - 58), (x + 38, fl - h_)], rf); p.poly([(x + 4, fl - h_), (x, fl - h_ - 58), (x + 38, fl - h_)], BLUED if rf == BLUE else REDD); p.line([(x - 38, fl - h_), (x + 38, fl - h_)], GOLD, 3); ball(p, x, fl - h_ - 60, 3.4)
    g = m & (yy >= fl); p.put(g, GREEN); p.put(g & (noise(30, 2, 5) > .6), GREEND); q = np.random.default_rng(4); [flower(p, a, b, 3, *((RED, REDD), (GOLDL, GOLD), (BLUEL, BLUED))[i % 3]) for i, (a, b) in enumerate(zip(q.integers(24, W_ - 24, 26), q.integers(fl + 14, H_ - 22, 26)))]
    c = W_ / 2 - 84; s = (np.abs(xx - c) < 50) & (yy > fl - 190) & (yy < fl) & ((yy > fl - 150) | (np.abs(xx - c) < 50 - (fl - 150 - yy))); p.put(s, GOLDD); s2 = nd.binary_erosion(s, iterations=4); p.put(s2, RED); p.put(s2 & ((xx + yy) % 16 < 2), REDL); bird(p, c, fl - 10, 132, RED, REDD, REDL, True, 1)
    for x, h_, c1 in ((c - 104, 92, (GREEN, GREEND, GREENL)), (c + 214, 98, (BLUE, '122a5c', BLUEL)), (c + 268, 90, (ROSE, ROSED, 'f2d0c0'))): bird(p, x, fl - 2, h_, *c1, False, 1 if x < c else -1)
    # the hole has the shape of who stood there. A long tail, open wings
    x, y = c + 128, fl - 84; hole = p.poly([(x - 6, y + 82), (x - 16, y + 30), (x - 20, y - 6), (x - 62, y - 44), (x - 66, y - 84), (x - 34, y - 58), (x - 14, y - 46), (x - 12, y - 78), (x + 2, y - 96), (x + 22, y - 84), (x + 14, y - 70), (x + 12, y - 46), (x + 34, y - 60), (x + 66, y - 90), (x + 60, y - 46), (x + 20, y - 4), (x + 18, y + 34), (x + 30, y + 60), (x + 46, y + 80), (x + 14, y + 70), (x + 4, y + 86)]); torn(p, hole); night(p, hole, y - 96, y + 86, 26)
piece('court', 38 * D, 27 * D, court); hang('court', 132, 35, -8); stand('frame of the court', [(132, 35), (170, 35), (170, 34.2), (132, 34.2)]); stand('ground of the court', [(132.8, 12), (170, 12), (170, 8), (132.8, 8)], False, True); stand('court left', [(132, 34.8), (132.8, 34.8), (132.8, 21), (132, 21)], False, True)
line('l5', 'AND THE COURT WAS GLAD', 170, 202, 12, BLUE, RED)
# the margins: a vine grown out of the book's own foot. Its leaves carry him
def margin(sd):
    def f(p):
        W_, H_ = w.W, w.H; pts = [(W_ / 2 + 16 * np.sin(k * 1.9 + sd), H_ - k * H_ / 12) for k in range(13)]; spray(p, pts, sd, GREEND, 5, 23); q = np.array(curve(pts)); d = np.min([np.hypot(w.xx - a, w.yy - b) for a, b in q[::3]], 0); p.put(d < 1.6, GREENL)
    return f
def step(p): y = 7; m = (np.abs(w.xx - 40) < 38 * np.sqrt(np.clip(1 - ((w.yy - y) / 13.) ** 2, 0, 1)) - 0) & (w.yy >= y); p.put(m, GREENL); p.put(m & (w.yy > y + 4), GREEN); p.put(m & (w.yy > y + 9), GREEND); p.put(m & (np.abs(w.yy - y - 5 - np.abs(w.xx - 40) % 12 * .3) < .7), GREENL); p.put((np.abs(w.xx - 40) < 38) & (w.yy >= y - 3) & (w.yy < y), GOLD); p.put((np.abs(w.xx - 40) < 38) & (w.yy == y - 3), GOLDW)
piece('leaf_step', 80, 24, step)
for i, (x, y0, h_) in enumerate(((236, 8, 88), (12, 38, 58))): piece(f'margin_{i}', 90, h_ * D, margin(i + 3)); hang(f'margin_{i}', x, y0 + h_, -9, (45, 0))
for i, (x, y) in enumerate([(233 + 4 * (i % 2), 16 + i * 5.4) for i in range(8)] + [(233 + 4 * (i % 2), 65 + i * 5.4) for i in range(5)] + [(10 + 4 * (i % 2), 43 + i * 5.4) for i in range(4)]): hang('leaf_step', x, y, -3, (40, 4)); stand(f'leaf {i}', [(x - 2.3, y), (x + 2.3, y)])
line('top', 'AND WHAT BURNS HERE IS LOST', 196, 230, 92, RED, BLUE)

# ==== THE FOLD ====   where the two pages go into the dark. The thread that holds them is his ladder
def fold(p):
    d = np.abs(w.xx - w.W / 2 + 3 * np.sin(w.yy / 90.)); [p.put(d < a, c) for a, c in ((104, 'd8c08c'), (84, 'c4a673'), (66, 'a88658'), (50, '86654a'), (35, '614644'), (21, '40304a'), (9, '241c40'))]
    n = noise(5, 2, 4); p.put((d < 100) & (n > .8) & (d > 22), 'b39260')
piece('fold', 13 * D, 100 * D, fold); hang('fold', 117.5, 100, -20)
def thread(p): y = 5; m = (w.yy >= y) & (w.yy < y + 6); p.put(m, RED); p.put(m & (w.yy < y + 1), GOLDW); p.put(m & (w.yy == y + 1), GOLDL); p.put(m & (w.yy > y + 4), REDD); p.put(m & (((w.xx + w.yy * 2) % 12) < 2) & (w.yy > y + 1), REDD); [ball(p, a, y + 5, 5, RED, REDD, REDL) for a in (7, w.W - 8)]
piece('thread', 6 * D, 20, thread)
for i, (x, y) in enumerate(((121, 54), (126.5, 48.6), (121, 43), (126.5, 37.4), (121, 32), (126.5, 26.4), (121, 21), (126.5, 15.6))): hang('thread', x, y, -3, (48, 5)); stand(f'thread {i}', [(x - 2.9, y), (x + 2.9, y)])

# ==== THE LEFT PAGE ====
read('THE BIRD BURNED AND', 83, 60)
def arcade(p):                                                                     # painted architecture, more colour than stone
    xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; m = frame(p, 0, 0, W_, H_, 11); N = 3; b = (W_ - 22) / N; top = 96
    p.put(m, 'e8c890'); p.put(m & (yy < top + 80) & ((xx // 8 + yy // 8) % 2 == 0) & False, GOLD)
    for i in range(N):
        a = 11 + i * b; c = a + b / 2; R = b / 2 - 15; in_ = ((np.hypot(xx - c, yy - top - R) < R) | (yy > top + R)) & (np.abs(xx - c) < R) & m; diaper(p, in_, (RED, BLUE, RED)[i], (REDD, BLUED, REDD)[i], (REDL, BLUEL, REDL)[i], 26); o = (np.hypot(xx - c, yy - top - R) < R + 10) & (yy <= top + R) & ~in_ & m; p.put(o, ROSE); p.put(o & (np.floor(np.arctan2(yy - top - R, xx - c) * 9) % 2 == 0), 'f0e0c0'); p.put(o & (np.abs(np.hypot(xx - c, yy - top - R) - R - 9) < 1), GOLDD); p.put(in_ & (np.hypot(xx - c, np.minimum(yy - top - R, 0)) > R - 4), INKD); p.put(in_ & (yy > H_ - 60), GREEN); p.put(in_ & (yy > H_ - 60) & (noise(14, 2, i) > .55), GREEND)
    for i in range(N + 1):
        x = 11 + i * b; k = (np.abs(xx - x) < 11) & (yy > top + b / 2 - 16) & m; p.put(k, BLUEL if i % 2 else 'cf8c80'); p.put(k & (xx > x + 3), BLUE if i % 2 else ROSED); p.put(k & (xx < x - 7), 'd8e6f0' if i % 2 else 'f4d8cc'); p.put(k & (np.abs(xx - x) > 9.4), INKD); g = (np.abs(xx - x) < 17) & (np.abs(yy - top - b / 2 + 12) < 7) & m; p.put(g, GOLD); p.put(g & (yy < top + b / 2 - 16), GOLDL); p.put(g & (yy > top + b / 2 - 8), GOLDD)
    t = m & (yy < top - 14); p.put(t, BLUE); q = Pic(); L = write(q, 'NOTHING IS MISSING', (W_ - w.words('NOTHING IS MISSING', cinzel(46)).shape[1]) // 2, 34, 46, GOLD); p.put(moved(L, 2, 2) & t, BLUED); p.put(L & t, GOLD); p.put(L & t & off(L, 2), GOLDL); p.put(m & (np.abs(yy - top + 14) < 2), GOLDD)
piece('arcade', 34 * D, 25 * D, arcade); hang('arcade', 82, 54.6, -8); line('l6', 'OF THE GARDEN WHERE HE WALKED', 80, 118, 30, INK, BLUE, up=True); stand('top of the arcade', [(82, 54.6), (116, 54.6)])
# the torn place. Behind the paper is the night, and the bird is still in it, in stars. The word that stood here hangs in the air
def hole(p):
    xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; t = np.arctan2(yy - H_ / 2, xx - W_ / 2); k = 1 + .10 * np.sin(t * 5 + 1) + .07 * np.sin(t * 11) + .10 * (noise(17, 2, 6) - .5); m = (np.abs((xx - W_ / 2) / (W_ / 2 - 26)) ** 3 + np.abs((yy - H_ / 2) / (H_ / 2 - 26)) ** 3) < k ** 3 * .72; torn(p, m); night(p, m, 20, H_ - 20, 190, 8)
    B = [(290, 150), (262, 200), (214, 236), (150, 214), (92, 168), (60, 200), (120, 262), (206, 300), (268, 330), (300, 400), (262, 480), (214, 560), (300, 520), (330, 590), (350, 510), (430, 560), (372, 470), (338, 400), (350, 326), (410, 296), (490, 250), (540, 190), (506, 160), (450, 214), (388, 238), (336, 200), (330, 158), (290, 150)]
    for (a, b), (c, d) in zip(B, B[1:]): L = int(np.hypot(c - a, d - b) / 9); [p.put(m & (xx == int(a + (c - a) * i / L)) & (yy == int(b + (d - b) * i / L)), '6a80bc') for i in range(L)]
    for a, b in B: d = np.abs(xx - a) + np.abs(yy - b); p.put(m & (d < 6) & ((xx == a) | (yy == b)), 'f0c050'); p.put(m & (d < 3), 'fff0b8')
piece('hole', 38 * D, 44 * D, hole); hang('hole', 43, 72, -10)
def loose(ch, c, cd, cl):
    def f(p): L = write(p, ch, 7, 9, 74, c); p.put(nd.binary_dilation(L, iterations=2) & ~L, GOLD); p.put(L & off(L, 2), cl); p.put(L & off(L, -2), cd); x = np.where(L.any(0))[0]; rule(p, x[0] - 4, x[-1] + 5, 1)
    return f
for ch, x, y, C in zip('NIGHT', (48, 55.2, 62.4, 70, 77.4), (57, 52, 56, 51, 55.5), ((RED, REDD, REDL), (BLUEL, BLUE, 'b4d4ee'), (RED, REDD, REDL), (BLUEL, BLUE, 'b4d4ee'), (RED, REDD, REDL))): piece(f'loose_{ch}', w.words(ch, cinzel(74)).shape[1] + 15, 74, loose(ch, *C)); q = art[f'loose_{ch}'].width / 2; hang(f'loose_{ch}', x, y, -2, (q, 1)); stand(f'loose {ch}', [(x - q / D + .2, y), (x + q / D - .2, y)])
line('l7', 'AND IT WAS', 26, 44, 60, RED, BLUE); line('desk', 'NEVER ASK', 58, 82, 20, BLUE, RED, up=True)
# the page of the Librarian: ruled, empty, waiting
def gone(p, back=False):                                             # nobody whose name stands here has ever lived. It has seen to that
    r = np.random.default_rng(12)
    for y, names in ((76, ('WREN', 'THE OLD HERON', 'MARTIN', 'TWO LARKS', 'ROOK')), (128, ("THE BELL RINGER'S SON", 'PLOVER', 'A CHILD', 'SWIFT')), (180, ('LINNET', 'THE ONE WHO ASKED', 'DUNNOCK', 'HER SISTER')), (232, ('THE ONE WITH THE FLAME',))):
        x = 72
        for n in names:
            px = 34 if y == 232 else 24; g = w.words(n, cinzel(px, 600)); h, L = g.shape
            if x + L > w.W - 62: break
            L_ = write(p, n, x, y - h - 4, px, ('cdb688' if y < 232 else 'b89a72') if not back else INK if y < 232 else RED, 600); a = [(x - 6 + i * 9, y - 4 - h / 2 + r.uniform(-1.6, 1.6)) for i in range(L // 9 + 2)]; q = Pic() if back else p; q.line(a, 'd58f7e' if y < 232 else 'c4322c', 2 if y < 232 else 3); y == 232 and q.line([(u, z + 5) for u, z in a], 'c4322c', 2); x += L + int(r.integers(26, 44))
def empty(p, back=False): xx, yy = w.xx, w.yy; m = frame(p, 0, 0, w.W, w.H, 11); p.put(m, 'f4e9cc'); p.put(m & (noise(80, 2, 5) > .6), 'eee0be'); [p.put(m & (yy == y), 'd8a090') for y in range(76, w.H - 20, 52)]; [p.put(m & (xx == x), 'd06a58') for x in (52, 57, w.W - 53)]; gone(p, back)
piece('empty', 42 * D, 24 * D, empty); piece('empty_true', 42 * D, 24 * D, lambda p: empty(p, True)); hang('empty', 12, 38, -9); stand('top of the page', [(12, 38), (54, 38), (54, 37.2), (12, 37.2)], False, True); line('floor', 'WHAT IS WRITTEN HERE HAS HAPPENED', 10, 60, 14, INK, RED); line('out', 'AMEN', 0, 10, 14, BLUE, RED)
# ==== WHAT THE MARGINS REMEMBER ====   the text lies, the small drawings beside it do not. He walks against the reading, so he meets the story from its end to its beginning
def flame(p, x, y, h, c=('d0482a', 'f08c30', 'ffd668', 'fff6d0')):                  # y: its foot
    xx, yy = w.xx, w.yy
    for k, c_ in zip((1, .74, .48, .24), c): H_ = h * k; v = np.clip((y - yy) / H_, 0, 1); p.put((yy <= y) & (yy > y - H_) & (np.abs(xx - x - h * .10 * np.sin(v * 5 + k * 2) * v) < h * .30 * k * np.sin(np.pi * np.clip(v * .82 + .18, 0, 1)) ** .8), c_)
def inked(p, fade=.16):                                                             # one dark line round all of it, and a little of the paper in every colour
    e = nd.binary_dilation(p.m, iterations=2) & ~p.m; p.put(e, INKD); p.a[:] = (p.a * (1 - fade) + np.array(w.hx(PAPER)) * fade).astype('u1')
def twig(p, x0, x1, y, sd): p.line([(x0 + (x1 - x0) * k, y + 3 * np.sin(k * 9 + sd)) for k in np.linspace(0, 1, 24)], GREEND, 3); [leaf(p, x0 + (x1 - x0) * k, y + 2, .5 + (i % 2) * 2.1, 13, GREEN, GREEND, GREENL) for i, k in enumerate(np.linspace(.06, .94, 9))]
def small(p, x, y, h, look):                                                        # him, long ago: a dark coat and a flame for a head
    p.poly([(x - h * .28, y), (x - h * .13, y - h * .62), (x + h * .13, y - h * .62), (x + h * .24, y), (x + h * .08, y - h * .06), (x - h * .06, y)], INK); p.line([(x - h * .06, y - 3), (x - h * .02, y - h * .56)], INKL, 2); flame(p, x, y - h * .56, h * .56); p.put((np.abs(w.xx - x - look * h * .06) < 1.6) & (np.abs(w.yy - y + h * .72) < 2.4), INKD)
def m_knight(p):                                                                    # the end of it: hunted by somebody who has all the time in the world
    xx, yy = w.xx, w.yy; y = w.H - 14; twig(p, 6, w.W - 6, y + 2, 1); small(p, 34, y, 62, -1); p.line([(48, y - 22), (62, y - 32)], INK, 4)
    X, Y = 176, y - 42; p.poly([(98, y), (108, y - 12), (150, y - 16), (222, y - 14), (252, y)], 'c8a878'); p.poly([(98, y), (108, y - 4), (252, y - 3), (252, y)], '8a6a48'); p.poly([(100, y - 6), (92, y - 40), (104, y - 46), (118, y - 14)], 'c8a878'); p.line([(96, y - 42), (86, y - 62)], 'c8a878', 4); p.line([(102, y - 44), (104, y - 66)], 'c8a878', 4); ball(p, 86, y - 63, 3, RED, REDD, REDL); ball(p, 104, y - 67, 3, RED, REDD, REDL)
    d = np.hypot(xx - X, yy - Y); a = np.arctan2(yy - Y, xx - X); p.put(d < 38, BLUED); p.put(d < 35, BLUE); p.put((d < 34) & (np.abs((d / 9. - a / (2 * np.pi)) % 1 - .5) < .13), GOLD); p.put((d < 34) & (d > 30) & (a > .2) & (a < 2.6), BLUED)
    bird(p, 178, y - 74, 74, 'b8bcc8', '6c7088', 'eef0f6', False, -1); p.poly([(166, y - 136), (178, y - 156), (192, y - 134)], '8a90a4'); p.line([(180, y - 154), (200, y - 166)], RED, 5); p.line([(40, y - 74), (222, y - 116)], 'a87a48', 5); p.line([(40, y - 75), (222, y - 117)], 'e0b880', 1); p.poly([(24, y - 70), (44, y - 80), (44, y - 68)], 'dfe4ee'); p.poly([(92, y - 86), (96, y - 60), (120, y - 74), (126, y - 94)], RED); p.poly([(170, y - 116), (196, y - 118), (194, y - 92), (182, y - 82), (172, y - 94)], RED); p.line([(183, y - 116), (183, y - 84)], GOLD, 3); inked(p)
def m_lamps(p):                                                                     # so many lamps, and in every one of them there is somebody
    xx, yy = w.xx, w.yy; y = w.H - 12; twig(p, 4, w.W - 4, 10, 2)
    for i, (x, L) in enumerate(((44, 66), (112, 104), (186, 58), (258, 96), (326, 70))):
        p.line([(x, 10), (x, L)], GOLDD, 2); p.poly([(x - 20, L + 12), (x, L - 8), (x + 20, L + 12)], GOLD); p.line([(x - 20, L + 12), (x + 20, L + 12)], GOLDD, 3); b = (np.abs(xx - x) < 17) & (yy > L + 13) & (yy < L + 62); p.put(b, '3a2c68' if i != 1 else 'dac390')
        if i != 1: small(p, x, L + 60, 40, 1 if i % 2 else -1)
        [p.put(b & (np.abs(xx - x - q) < 1), GOLD) for q in (-15, -7, 7, 15) if i != 1 or q != 7]; p.poly([(x - 21, L + 61), (x + 21, L + 61), (x + 16, L + 69), (x - 16, L + 69)], GOLD)
    p.poly([(116, 122), (134, 118), (140, 160), (130, 164)], GOLDD); small(p, 146, y, 40, 1)
    for x, c in ((210, (RED, REDD, REDL)), (292, (GREEN, GREEND, GREENL))): bird(p, x, y, 48, *c, False, 1 if x < 250 else -1)
    inked(p)
def m_shears(p):                                                                    # whoever is in the row and should not be
    xx, yy = w.xx, w.yy; W_ = w.W; r = [(x, 118 + 10 * np.sin(x / 60.)) for x in range(32, W_ - 90, 50)]
    for i, (x, y) in enumerate(r):
        if i == 3: x, y = x + 6, y + 74
        q = [(x - 16, y + 44), (x - 9, y + 6), (x - 25, y - 8), (x - 23, y - 14), (x - 7, y - 8), (x - 7, y - 24), (x + 2, y - 31), (x + 14, y - 23), (x + 7, y - 19), (x + 7, y - 8), (x + 23, y - 14), (x + 25, y - 8), (x + 9, y + 6), (x + 16, y + 44)]
        if i == 3: q = [(x + (a - x) * .8 - (b - y) * .6, y + (a - x) * .6 + (b - y) * .8) for a, b in q]
        p.poly(q, 'fbf3dc'); p.line(q + q[:1], INK, 2)
        if i == 3: flame(p, x + 17, y - 14, 24)
        else: p.line([(x + 1, y - 24), (x + 3, y - 22)], INKD, 2)
    X, Y = r[3][0] + 40, 78
    for s in (1, -1): p.poly([(X, Y - 4), (X, Y + 5), (X - 80, Y + 26 + s * 20), (X - 92, Y + 27 + s * 22)], '9aa4b8' if s > 0 else 'c8d0de'); p.line([(X, Y), (X - 88, Y + 26 + s * 21)], 'eef2f8', 2)
    ball(p, X, Y, 5)
    for s in (1, -1): a = np.hypot(xx - X - 40, (yy - Y + 18 + s * 20) * 1.15); p.line([(X, Y), (X + 24, Y - 14 - s * 12)], REDD, 7); p.put((a < 21) & (a > 13), RED); p.put((a < 21) & (a > 18) & (yy < Y - 18 - s * 20), REDL)
    p.poly([(X + 36, Y - 34), (X + 70, Y - 60), (W_ - 6, Y - 70), (W_ - 22, Y - 58), (W_ - 8, Y - 50), (W_ - 26, Y - 40), (W_ - 10, Y - 28), (W_ - 34, Y - 20), (W_ - 26, Y - 8), (X + 84, Y - 2), (X + 40, Y - 6)], INK); [p.line([(X + 40 + 9 * k, Y - 8 - k), (X + 66 + 9 * k, Y - 44 - k)], INKL, 1) for k in range(8)]; inked(p)
def m_cage(p):                                                                      # a small one with a key, and what it was so afraid to lose
    xx, yy = w.xx, w.yy; y = w.H - 14; X = 286; twig(p, 6, w.W - 6, y + 2, 4); d = np.hypot((xx - X) / 84., np.minimum(yy - 96, 0) / 80.); b = (d < 1) & (yy < y - 6) & (np.abs(xx - X) < 84); p.put(b, '3a2c68'); p.put(b & (np.hypot(xx - X, yy - 120) < 62), '5a3c6c')
    for s in (1, -1): p.poly([(X, 126), (X + s * 34, 70), (X + s * 70, 52), (X + s * 62, 86), (X + s * 70, 104), (X + s * 50, 122), (X + s * 52, 140), (X + s * 24, 146), (X, 160)], 'd0482a'); p.poly([(X, 130), (X + s * 32, 82), (X + s * 54, 72), (X + s * 48, 96), (X + s * 50, 108), (X + s * 34, 126), (X + s * 18, 138), (X, 152)], 'f08c30'); p.line([(X + s * 8, 132), (X + s * 40, 88)], 'ffd668', 3)
    p.poly([(X - 13, 150), (X, 96), (X + 13, 150), (X + 6, 196), (X, 204), (X - 6, 196)], 'ffd668'); flame(p, X, 108, 40); p.put(np.hypot(xx - X + 3, yy - 94) < 2.4, INKD)
    [p.put(b & (np.abs(xx - X - 84 * np.sin(a) * np.where(yy < 96, np.sqrt(np.clip(1 - ((96 - yy) / 80.) ** 2, 0, 1)), 1)) < 1.6), GOLD) for a in np.linspace(-1.5, 1.5, 9)]; p.put((np.abs(yy - 96) < 3) & (np.abs(xx - X) < 84), GOLD); p.put((np.abs(yy - y + 8) < 6) & (np.abs(xx - X) < 90), GOLD); ball(p, X, 14, 6)
    bird(p, 104, y, 104, 'e9e4dc', INK, 'ffffff', False, 1); [p.line([(98 - 6 * i, y - 88), (84 - 12 * i, y - 122 + 6 * i)], INK, 5) for i in range(3)]; p.line([(118, y - 48), (176, y - 62)], INK, 8); k = np.hypot(xx - 176, yy - y + 62); p.put((k < 12) & (k > 6), GOLD); p.line([(186, y - 64), (208, y - 68)], GOLD, 5); p.line([(200, y - 66), (202, y - 54)], GOLD, 4); p.line([(207, y - 67), (209, y - 56)], GOLD, 4); inked(p)
def m_night(p):                                                                     # the beginning: one night, and nobody was alone in it
    xx, yy = w.xx, w.yy; y = w.H - 18; k = 1 + .06 * np.sin(np.arctan2(yy - w.H / 2, xx - w.W / 2) * 9); m = ((xx - w.W / 2) / (w.W / 2 - 14)) ** 2 + ((yy - w.H / 2) / (w.H / 2 - 10)) ** 2 < k ** 2 * .9; night(p, m, 6, w.H + 40, 60, 6); g = m & (yy > y - 22 + 5 * np.sin(xx / 30.)); p.put(g, '2a2450')
    X = w.W / 2; p.put(np.hypot(xx - X, (yy - y + 30) * 1.3) < 74, '3a4484') if False else None; p.poly([(X - 62, y - 14), (X - 26, y - 34), (X + 4, y - 40), (X + 34, y - 32), (X + 66, y - 14)], '6a6480'); p.poly([(X - 40, y - 14), (X, y - 32), (X + 44, y - 14)], '4a4468'); d = np.hypot((xx - X) / 15., (yy - y + 42) / 19.); p.put(d < 1.5, 'b05838'); p.put(d < 1.18, 'f0a040'); p.put(d < 1, 'fff0c0'); p.put((d < 1) & (xx > X + 5), 'f8cc78')
    bird(p, X - 60, y - 12, 78, 'e9e4dc', INK, 'ffffff', False, 1); [p.line([(X - 65 - 4 * i, y - 78), (X - 76 - 8 * i, y - 102 + 5 * i)], INK, 4) for i in range(3)]; bird(p, X + 92, y - 12, 50, ROSE, ROSED, 'f2d0c0', False, -1); bird(p, X + 60, y - 12, 68, BLUE, BLUED, BLUEL, False, -1); e = nd.binary_dilation(m, iterations=3) & ~m; p.put(e, GOLDD); p.a[~(m | e)] = 0; p.m &= m | e
def m_hand(p):                                                                      # a hand in the margin says: here. Its back is a step on the way up again
    y = 12; p.poly([(44, y + 1), (84, y + 1), (92, y + 4), (140, y + 4), (146, y + 8), (142, y + 14), (98, y + 16), (100, y + 26), (92, y + 38), (76, y + 44), (44, y + 42)], 'e8c4a4'); [p.line([(x0, y0), (x1, y1)], 'a87858', 2) for x0, y0, x1, y1 in ((98, y + 16, 82, y + 16), (99, y + 26, 82, y + 26), (92, y + 36, 78, y + 35), (70, y + 8, 88, y + 12))]; p.poly([(128, y + 5), (140, y + 5), (145, y + 8), (136, y + 10)], 'f8e4d0'); p.poly([(34, y - 2), (48, y - 2), (48, y + 46), (34, y + 46)], 'fbf3dc'); p.line([(41, y), (41, y + 44)], STAIN, 1); p.poly([(2, y - 1), (34, y - 1), (34, y + 48), (22, y + 58), (12, y + 50), (2, y + 58)], RED); p.line([(4, y + 1), (32, y + 1)], REDL, 2); [flower(p, 14 + 9 * (i % 2), y + 12 + 13 * i, 2.4, GOLDL, GOLD) for i in range(3)]; inked(p, 0); rule(p, 4, 146, 8)
for n, W_, H_, x, y, f in (('m_knight', 262, 190, 213.6, 75.6, m_knight), ('m_lamps', 368, 218, 156.5, 76.6, m_lamps), ('m_shears', 400, 250, 176, 30.6, m_shears), ('m_cage', 384, 226, 18, 76.4, m_cage), ('m_night', 340, 236, 95, 24.6, m_night)): piece(n, W_, H_, f); hang(n, x, y, -9)
piece('m_hand', 150, 76, m_hand); hang('m_hand', 84, 25, -2, (0, 8)); stand('hand', [(84.3, 25), (93, 25)])
# the foot of the book: ink that never dried
def ink(p): xx, yy = w.xx, w.yy; h = 20 + 6 * np.sin(xx / 640. * 2 * np.pi * 3) + 4 * np.sin(xx / 640. * 2 * np.pi * 7 + 1); m = yy > h; p.put(m, INK); p.put(m & (yy < h + 3), INKL); p.put(m & (yy > h + 14 + 5 * np.sin(xx / 640. * 2 * np.pi * 5)), '251f50'); p.put(m & (yy > h + 32 + 6 * np.sin(xx / 640. * 2 * np.pi * 4 + 2)), INKD); [p.put(m & (np.abs(xx - a) < 22 - np.abs(yy - h - 8) * 6) & (np.abs(yy - h - 8) < 2), '8a80cc') for a in (90, 260, 330, 520)]
piece('ink', 640, 5 * D, ink); [hang('ink', x, 4.6, 43) for x in range(-40, 280, 40)]
book['deep'] = [-20, -9, 246, 2.6]
# what reads: a golden feather with its light. It runs along the line, and what it has read is gone
def quill(p):
    xx, yy = w.xx, w.yy; g = np.clip(1 - np.abs(xx - 12) / 12., 0, 1) * np.clip(1 - np.abs(yy - 66) / 66., 0, 1); [p.put(g > a, c) for a, c in ((.52, 'f4dc8c'), (.72, 'fff0b8'))]
    q = p.poly(curve([(12, 70), (5, 48), (6, 24), (22, 4), (21, 26), (16, 50), (12, 70)]).tolist(), GOLD); p.put(q & (xx < 11), GOLDL); p.put(q & ((xx + yy) % 9 < 1), GOLDD); p.put(edge(q, 1), GOLDW); p.line([(20, 8), (12, 50), (11, 74)], GOLDD); p.put((np.abs(xx - 11) < 2) & (yy > 70) & (yy < 80), GOLDW)
piece('quill', 28, 82, quill)
# ==== PAPER THAT BURNS ====   loose pages across a way. Only a flame opens them: near death his dash is one
def sheet(H_, sd):
    r = np.random.default_rng(sd); W_ = 92; w.size(W_, H_); xx, yy = w.xx, w.yy; side = 6 + 3 * noise(23, 2, sd)[:, :1]; m = (xx > side) & (xx < W_ - 7 + 3 * noise(19, 2, sd + 1)[:, :1]); q = Pic(); q.put(m, 'f2e6c8'); q.put(m & (xx > W_ * .66), 'e0cfa6'); q.put(m & (xx > W_ - 14), 'c8b080'); q.put(m & (noise(40, 2, sd + 2) > .66), 'e6d6b0')
    q.put(m & (xx == 19), 'c8705e')
    for i, y in enumerate(range(16, H_ - 12, 10)):                                  # a running hand, as in the page behind it
        x = 24 + (22 if i % 9 < 2 else 0); c = INKL if i % 9 else RED
        while x < W_ - 20:
            L = int(r.integers(4, 11)); z = [(x + 2 * j, y + int(r.integers(-2, 3))) for j in range(L // 2 + 1)]; z = [a for a in z if a[0] < W_ - 17]
            if len(z) > 1: k = q.mask(lambda d: d.line(z, fill=1)); q.put(k & m, c)
            x += L + 4
        if i % 9 == 0: k = (xx > 23) & (xx < 41) & (yy > y - 5) & (yy < y + 14) & m; q.put(k, BLUE); q.put(k & ((xx < 25) | (xx > 39) | (yy < y - 3) | (yy > y + 11)), GOLD); g = w.words('ANOTB'[i // 9 % 5], cinzel(15)); a, b = y - 1, 32 - g.shape[1] // 2; z = np.zeros((H_, W_), bool); z[a:a + g.shape[0], b:b + g.shape[1]] = g[:max(0, H_ - a)]; q.put(z & k, 'f2e6c8')
    q.put(m & (off(m, 0, 2)), 'fffaf0'); q.put(m & off(m, 0, -2), PEDGE); q.put(m & (off(m, 2)), 'fffaf0'); q.put(m & off(m, -2), PEDGE); return q, m
def papers(name, x, y0, y1):
    H_ = int((y1 - y0) * D); q, m = sheet(H_, len(name) + int(x)); keep(f'{name}_0', np.dstack([q.a, np.where(m, 255, 0).astype('u1')])); n = noise(26, 3, 8)
    for k in range(1, 7):                                                          # the fire goes up. Black edge, then gold, and holes run before it
        lim = H_ * (1.12 - k / 6. * 1.3); e = w.yy + 70 * (n - .5) - lim; e = np.minimum(e, H_); a = Pic(); a.a[:] = q.a; a.m[:] = m; a.put(m & (e > -26), '9a6a3c'); a.put(m & (e > -15), '4a2a24'); a.put(m & (e > -9), INKD); a.put(m & (e > -5), 'e8622a'); a.put(m & (e > -2), 'ffd060'); a.m &= m & (e < 1); keep(f'{name}_{k}', np.dstack([a.a, np.where(a.m, 255, 0).astype('u1')]))
    book['papers'].append(dict(name=name, x=x, y=y0, high=y1 - y0))
# 1: the loose page before the fold. Burn it, and the way to the left page is one straight line
papers('page_fold', 135.6, 60, 100)
# 2: a small box of gold at the top, and what is in it
def niche(p): m = frame(p, 0, 0, w.W, w.H, 11); diaper(p, m, RED, REDD, REDL, 26); [leaf(p, w.W / 2, w.H - 22, a, 58, GREEN, GREEND, GREENL, .16) for a in (-2.6, -2.1, -1.57, -1.04, -.54)]
piece('niche', 17 * D, 8 * D, niche); hang('niche', 196, 100, -8); papers('page_niche', 211.6, 92, 100)
stand('left of the niche', [(195.4, 101), (196.4, 101), (196.4, 91.5), (195.4, 91.5)], False, True)
line('l8', 'BUT ONE', 176, 190, 86, BLUE, RED)
# ==== THE THICKNESS OF THE BOOK ====   right of the page all the other pages lie, seen from their edge
def thick(p): xx, yy = w.xx, w.yy; k = np.random.default_rng(6).random(w.W); v = 3 * np.sin(yy / 70.) + 2 * np.sin(yy / 23. + 1); q = k[np.clip((xx + v).astype(int), 0, w.W - 1)]; p.put(xx >= 0, 'b89a62'); p.put(q > .55, 'cdb27c'); p.put(q > .82, 'e0ca98'); p.put(q < .22, '8c6c44'); p.put(q < .08, '4c3a3c'); p.put(xx < 14, 'f2e6c8'); p.put(xx < 3, 'fffaf0'); p.put((xx > 13) & (xx < 20), '6a4e3c')
piece('thick', 56 * D, 100 * D, thick); hang('thick', 246, 100, -14)
import tomes; piece('tome_tops', 52 * D, 6 * D, tomes.tops); hang('tome_tops', 240, 81.5, 0)
stand('page edge above', [(246, 104), (300, 104), (300, 68), (246, 68)], False, True); stand('page edge below', [(245.8, 60), (300, 60), (300, -10), (245.8, -10)], False, True); stand('left edge', [(-3, 104), (-1, 104), (-1, 29.6), (-3, 29.6)], False, True); stand('sky of the page', [(-3, 104), (300, 104), (300, 101), (-3, 101)], False, True)
# ==== WHAT THE HERON DOES TO A LINE ====   a red stroke, and the thorns that come out of it
def stroke(p):                                           # along the ground he stands on, and once more through the words below it
    xx, yy = w.xx, w.yy; f = lambda y, a, k: np.abs(yy - y - a * np.sin(xx / 128. * 2 * np.pi * k))
    for y, a, k, h in ((6, 1.2, 3, 2.7), (21, 1.8, 2, 2.4)): m = f(y, a, k) < h; p.put(m, 'c4322c'); p.put(m & (yy < y - .8), 'ff6a4a'); p.put(m & (f(y + 2.2, a, k) < .8), '741a26')
    for x in range(5, 128, 17): p.put((np.abs(xx - x) < .8) & (yy > 8) & (yy < 11 + x % 5), 'c4322c')
piece('strip_stroke', 128, 30, stroke)
def thorn(p, k):
    xx, yy = w.xx, w.yy; H_ = w.H; r = np.random.default_rng(5); h = (.35, .75, 1.)[k]
    for i in range(16):
        x, a, L = i * 8 + r.integers(-1, 3), r.uniform(-4, 4), (13 + r.integers(0, 14)) * h
        for o in (-128, 0, 128): q = p.poly([(x + o - 4, H_), (x + o + a, H_ - L), (x + o + 4, H_)], INKD if i % 2 else INK); p.line([(x + o - 3, H_), (x + o + a, H_ - L)], INKL); k > 0 and p.put(np.hypot(xx - x - o - a, yy - H_ + L) < 1.4, 'ff6a4a')
[piece(f'strip_thorns_{k}', 128, 30, lambda p: thorn(p, k)) for k in range(3)]
# ==== WHO AND WHAT IS IN HERE ====
book['rooms'] = [dict(name='The Painted Book', at=[0, 0, 300, 100], view=[0, 0, 300, 100]), dict(name='The frozen leaf', at=[-56, 0, 12, 29], view=[-54, 0, 300, 100])]; book['edge'] = [-54, 0, 300, 100]
book['told'] = [dict(deed=0, x=165, y=53.6), dict(deed=1, x=217, y=29), dict(deed=2, x=30, y=49), dict(deed=3, x=33.2, y=19)]
book['desk'] = dict(left=12., right=54.5, floor=14., at=19., x=33.2, y=20.5)
stand('the frozen leaf', [(-56, 14), (.2, 14), (.2, 13.4), (-56, 13.4)], False, True); stand('over the frozen leaf', [(-56, 29.6), (-1, 29.6)], False)
book['throats'] = [dict(picture='Sky_Book', at=[266., 64.], above=11.5, way=[1, 0], id='Archive_1', to='Sky', target='Spires_2', enter=[231., 60.1], reach=0.), dict(picture='Book_Lake', at=[-20., 18.], above=11.5, way=[-1, 0], id='Archive_2', to='MirrorLake', target='Lake_1', enter=[8., 14.6], reach=0.)]
book['things'] = [dict(kind='rest', id='archive_checkpoint', what='The Painted Book', x=199., y=60.), dict(kind='rest', id='archive_desk_checkpoint', what='Before the Last Page', x=70., y=20.), dict(kind='prize', id='archive_shelf_strength', what='strength|Assets/Data/Strengths/StrengthUpgrade.asset', x=203., y=92.)]
for i, (what, x, y) in enumerate((('Blot', 165., 47.), ('Ink Heron', 192., 35.), ('Blot', 216., 23.), ('Letters', 155., 12.), ('Ink Heron', 100., 30.), ('Letters', 34., 38.), ('Blot', 36., 60.), ('Letters', 178.5, 35.), ('Blot', 186., 12.), ('Letters', 110., 30.), ('Ink Heron', 104., 54.6), ('Blot', 48., 38.), ('Ink Heron', 224., 92.))): book['things'].append(dict(kind='foe', id=f'book_foe_{i}', what='Enemies/Book/' + what, x=x, y=y))
for i, (x, y) in enumerate(((226., 23.), (140., 12.), (183., 86.), (28., 60.), (16., 38.), (89., 30.))): book['things'].append(dict(kind='money', id=f'book_money_{i}', what='', x=x, y=y))
import props; props.add(piece)

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Book.json'), 'w'), indent=0)
    im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (232, 213, 168, 255))
    def lay(q, x, y):
        x, y = int(x), int(y)
        if x >= im.width or y >= im.height or x + q.width <= 0 or y + q.height <= 0: return
        im.alpha_composite(q.crop((max(0, -x), max(0, -y), q.width, q.height)), (max(0, x), max(0, y)))
    [lay(art['back_0'], i * 640, j * 600) for i in range(7) for j in range(3)]; [lay(art['back_1'], i * 1280, j * 560) for i in range(4) for j in range(3)]
    todo = [(q['order'], art[q['file']], q['at'][0] * D, (BOX[3] - q['at'][1]) * D - art[q['file']].height) for q in book['pieces']]
    for r in book['reads']: todo += [(-2, art[q['file']], q['x'] * D, (BOX[3] - r['y']) * D - 2) for q in r['words']]
    for q in book['papers']: a = art[q['name'] + '_0']; todo.append((3, a, q['x'] * D - a.width / 2, (BOX[3] - q['y']) * D - a.height))
    for t in sorted(todo, key=lambda t: t[0]): lay(*t[1:])
    im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Book.png')); im.convert('RGB').resize((im.width // 2, im.height // 2), Image.BILINEAR).save(os.path.join(ROOT, 'Temp', 'places', 'Book_half.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
