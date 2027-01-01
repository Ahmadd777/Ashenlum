# The small fires of the three tiers: sparks, his track, the stripe of a burning dash, the flame that jumps or sinks, and the pattern by which a foe burns away.
#   python3 tier_fx.py   -> hero/HitHot, HitWarm, HeroFire (.png, .json), hero/BurnPattern.png        (hero_flow.py calls it too, and writes the times)
import os, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/hero'; N = 120; C = 60; YY, XX = np.mgrid[0:N, 0:N] + .5; XX = XX - C - .5; YY = YY - C - .5
COL = dict(r='b5301c', o='f07a1c', y='ffc94a', W='fff4c4', H='452a36', k='0b0a14', A='fbf4d6', B='ffe58a', C='e6d8b2')
def new(): return np.full((N, N), '.', '<U1')
def dot(g, x, y, c, s=1): i, j = int(np.floor(x + .5)) + C, int(np.floor(y + .5)) + C; g[j:j + s, i:i + s] = c
def tongue(g, x, y, a, L, w, bend=0., cols='roy', grow=1.):     # a lick of fire: round at the root, thin at the end, bent. a: degrees, up is plus; each colour lies inside the one before
    P = []; n = int(L * 3) + 1; qx, qy = x, y
    for i in range(n): u = i / max(1, n - 1); d = np.radians(a + bend * u); P.append((qx, qy, w * (min(1, .55 + 2 * u) * (1 - u) ** .8))); qx += np.cos(d) * L / n; qy -= np.sin(d) * L / n
    for k, c in enumerate(cols):
        m = np.zeros((N, N), bool)
        for i, (px, py, r) in enumerate(P):
            r = r - k * 1.15
            if r > .35 and i / n < 1 - .16 * k: m |= np.hypot(XX - px, YY - py) < r
        g[m] = c
    return g
def disc(g, x, y, r, c): g[np.hypot(XX - x, YY - y) < r] = c; return g
def bits(g, L): [dot(g, x, y, c, s) for x, y, c, s in L]; return g
# ---------- HitHot. Everything goes the way of the blow, nothing back: the star of a double blow shines to all sides and is pale, this is an orange fan
def hithot():
    a = new(); [tongue(a, 0, 0, d, L, 4.2, b) for d, L, b in ((32, 15, -10), (-26, 13, 14), (3, 20, 6))]; disc(a, 0, 0, 4.4, 'o'); disc(a, .5, 0, 3.3, 'y'); disc(a, 1, 0, 1.9, 'W')
    b = new(); [tongue(b, x, y, d, L, w, q) for x, y, d, L, w, q in ((7, -4, 34, 18, 4.5, 20), (7, 4, -24, 15, 4.2, -16), (8, 0, 4, 25, 5., 10))]; bits(b, ((-3, -6, 'o', 1), (-2, 5, 'r', 1), (24, -19, 'y', 2), (22, 12, 'o', 2)))
    c = new(); [tongue(c, x, y, d, L, w, q, 'ro') for x, y, d, L, w, q in ((19, -14, 48, 11, 2.6, 26), (18, 9, -34, 9, 2.4, -20), (24, -2, 10, 13, 2.9, 18))]; bits(c, ((27, -21, 'o', 2), (26, 15, 'r', 1), (14, -5, 'r', 1)))
    d = new(); [tongue(d, x, y, q, L, w, 20, 'r') for x, y, q, L, w in ((26, -22, 60, 5, 1.7), (35, -5, 22, 6, 1.8), (26, 14, -30, 4, 1.5))]; bits(d, ((30, -26, 'o', 1), (40, -9, 'o', 1)))
    return [(g, t) for g, t in zip((a, b, c, d), (45, 50, 60, 70))]
def fall(seed, n, T, vx, vy, grav, cols, x0=(2, 12), y0=(-6, 5), big=.35, life=(.62, .45)):     # sparks that fly, fall, cool and go out one after the other
    r = np.random.default_rng(seed).random((n, 6)); out = []; t = .012; end = sum(T) / 1000
    for ms in T:
        g = new()
        for a in r:
            u = t / (end * (life[0] + life[1] * a[4]))
            if u < 1: dot(g, x0[0] + (x0[1] - x0[0]) * a[0] + (vx[0] + (vx[1] - vx[0]) * a[1]) * t, y0[0] + (y0[1] - y0[0]) * a[2] + (vy[0] + (vy[1] - vy[0]) * a[3]) * t + grav * t * t / 2, cols[min(len(cols) - 1, int(u * len(cols)))], 2 if u < big + .25 * a[5] else 1)
        out.append((g, ms)); t += ms / 1000
    return out
def hitwarm():                                              # the spark of today, dot for dot, and behind it orange chips that fly on
    im = np.array(Image.open(f'{HERE}/../../../spark/Assets/Resources/Pixel/Hit.png').convert('RGBA')); S = json.load(open(f'{HERE}/../../../Tools/art/pixel/Hit.json'))['items']; out = []
    CH = [[(11, -7, 'o', 2), (13, 4, 'o', 2)], [(18, -11, 'o', 3), (22, 5, 'o', 3), (13, -2, 'y', 2), (10, 9, 'o', 2)], [(24, -14, 'o', 2), (29, 6, 'o', 3), (19, 12, 'r', 2), (21, -5, 'o', 2)], [(28, -16, 'r', 2), (34, 8, 'o', 2), (24, 15, 'r', 1), (27, -6, 'r', 1)]]
    for q, L, t in zip(S, CH, (45, 50, 60, 70)):
        z = np.zeros((N, N, 4), 'u1'); g = bits(new(), L); on = g != '.'; z[on] = [[int(COL[c][i:i + 2], 16) for i in (0, 2, 4)] + [255] for c in g[on]]
        c = im[q['y']:q['y'] + q['h'], q['x']:q['x'] + q['w']]; x, y = C - round(q['px'] * q['w']), C - (q['h'] - round(q['py'] * q['h'])); w = z[y:y + q['h'], x:x + q['w']]; w[c[..., 3] > 0] = c[c[..., 3] > 0]; out.append((z, t))
    return out
# ---------- what stays behind him
def track(s):
    a = new(); tongue(a, 0, -1, 90 + 14 * s, 6, 2.6, 20 * s, 'roy'); a[C + 1:] = '.'; b = bits(new(), ((-1, -1, 'r', 1), (0, -1, 'o', 2), (-1, -2, 'o', 1), (s, -4, 'o', 1))); b[C + 1:] = '.'
    return [(a, 70), (b, 90), (bits(new(), ((0, 0, 'o', 1), (-1, 0, 'r', 1), (2 * s, -6, 'o', 1))), 110), (bits(new(), ((0, 0, 'r', 1), (3 * s, -9, 'r', 1))), 130)]
def dashfire():                                             # a piece of 22 dots, left behind him every .04 s. It ends at his foot point; the older piece is thinner, so three of them make one tapering stripe
    out = []; x = np.arange(-22, 1); wave = np.round(1.2 * np.sin(x / 20 * 2 * np.pi)).astype(int)
    for k, (up, dn, t) in enumerate(((4, 3, 50), (3, 2, 60), (2, 1, 70), (1, 0, 70))):
        g = new()
        for i, w in zip(x, wave):
            if k == 3 and i % 7 in (0, 1, 2) or k == 2 and i % 10 in (4, 5): continue
            for y in range(-up, dn + 1):
                e = min(y + up, dn - y); c = 'r' if k == 3 or (e == 0 and (k or i % 3)) else 'o' if e < 2 or k > 1 else 'y'
                g[C - 10 + w + y, C + i] = c
            if k < 3 and i % 9 == 2 * k: g[C - 11 + w - up, C + i] = 'r'; 
        out.append((g, t))
    return out
# ---------- the tier changes. 0 0 is the root of his flame (places.json), except fill: there it is the light in his chest. The flame stands up, so never turned
def flameup():
    a = new(); tongue(a, 0, 1, 92, 26, 6.5, 8, 'royW'); tongue(a, -3, 0, 125, 13, 3.6, -25); tongue(a, 3, -2, 62, 12, 3.2, 25)
    b = new(); tongue(b, 0, 0, 92, 38, 7.6, -10, 'royW'); tongue(b, -5, -3, 128, 18, 4.2, -40); tongue(b, 4, -5, 58, 16, 3.8, 40); bits(b, ((-15, -20, 'o', 2), (13, -24, 'o', 2), (-9, -32, 'y', 1), (8, -37, 'o', 1)))
    c = new(); tongue(c, 1, -22, 84, 17, 3.6, 30, 'ro'); tongue(c, -9, -17, 120, 9, 2.6, -40, 'ro'); tongue(c, 9, -19, 62, 8, 2.4, 40, 'ro'); bits(c, ((-19, -26, 'o', 1), (17, -31, 'o', 1), (-11, -40, 'r', 1), (9, -44, 'r', 1), (2, -46, 'o', 1)))
    return [(a, 30), (b, 40), (c, 50)]
def sink():                                                 # the flame is drawn in from its tip, thin and bright at last, and runs down his neck
    a = new(); tongue(a, 0, 1, 95, 22, 5.6, 14); b = new(); tongue(b, 0, 2, 92, 14, 4., 0, 'oyW'); bits(b, ((-4, -15, 'r', 1), (3, -18, 'r', 1))); c = new(); tongue(c, 0, 4, 90, 9, 2.6, 0, 'oyW'); tongue(c, 0, 2, -86, 7, 1.9, 0, 'oy')
    return [(a, 50), (b, 50), (c, 50)]
def fill():
    def ring(g, r, c, gaps): h = np.hypot(XX, YY); an = np.degrees(np.arctan2(YY, XX)) % 360; g[(h < r + .6) & (h > r - .6) & ((an // 30) % gaps > 0)] = c; return g
    a = new(); tongue(a, 0, 0, 92, 8, 2.1, 0, 'oy'); disc(a, 0, 0, 2.2, 'y'); ring(a, 9, 'o', 2); b = disc(disc(disc(new(), 0, 0, 5.2, 'o'), 0, 0, 3.9, 'y'), 0, 0, 2.2, 'W'); c = disc(disc(new(), 0, 0, 2.9, 'o'), 0, 0, 1.6, 'y'); return [(a, 50), (ring(b, 7.6, 'r', 3), 50), (c, 50)]
def cinders(): return fall(21, 15, (60, 70, 80, 90, 100, 100, 100), (-26, 30), (-75, -30), -25, 'yoorrH', (-15, 15), (-9, 8), .2)
# ---------- the pattern of BurnAway: 64x64, goes on over its edges. 0 burns first
def pattern():
    r = np.random.default_rng(5); z = sum(k * (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(r.random((64, 64)), s, mode='wrap')) for s, k in ((6, .8), (2.6, .8), (1., .35))); o = np.empty(4096); o[np.argsort(z.ravel())] = np.linspace(0, 255, 4096); return o.reshape(64, 64).round().astype('u1')
def burn(im, t, side=1, T=.6, ax=None, ay=None, pat=None):  # THE RULE, for any picture (RGBA array). t since the blow, side: where the blow came from (1 from the right, -1 from the left, as the picture is drawn), ax ay his anchor in it
    h, w = im.shape[:2]; pat = pattern() if pat is None else pat; ax = w // 2 if ax is None else ax; ay = h - 1 if ay is None else ay; j, i = np.mgrid[0:h, 0:w]; i = i - ax; j = j - ay
    b = pat[j % 64, i % 64] / 255.; s = np.clip(.5 - side * i / 56., 0, 1); a = .6 * b + .4 * s                      # when it burns: pattern, and the struck side first
    F = -.1 + .95 * np.floor(t / .05 + 1e-6) * .05 / (T - .05); d = a - F; o = im.copy(); on = im[..., 3] > 0; lum = im[..., :3] @ [.3, .59, .11]
    o[on] = [0x0b, 0x0a, 0x14, 255]; o[on & (lum > 48)] = [0x45, 0x2a, 0x36, 255]; o[on & (lum > 120)] = [0x93, 0x60, 0x4a, 255]                                                # charred at once, his shape stays readable
    for lim, c in ((.20, 'b5301c'), (.11, 'f07a1c'), (.045, 'ffc94a')): o[on & (d < lim)] = [int(c[k:k + 2], 16) for k in (0, 2, 4)] + [255]
    o[d < 0] = 0
    if t >= T - 1e-6: o[:] = 0
    return o
def sheet(name, mv, BW=1024):
    x = y = rh = 0; items = []; im = Image.new('RGBA', (BW, 512))
    for n, v in mv.items():
        for k, (g, ms) in enumerate(v):
            if g.ndim == 2: z = np.zeros((N, N, 4), 'u1'); on = g != '.'; z[on] = [[int(COL[c][i:i + 2], 16) for i in (0, 2, 4)] + [255] for c in g[on]]
            else: z = g
            ys, xs = np.nonzero(z[..., 3]); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1; w, h = x1 - x0, y1 - y0
            if x + w > BW: x, y, rh = 0, y + rh + 1, 0
            im.paste(Image.fromarray(z[y0:y1, x0:x1]), (x, y)); items.append(dict(name=f'{n}_{k}', x=x, y=y, w=w, h=h, px=(C - x0) / w, py=(y1 - C) / h, dx=x0 - C, dy=y0 - C, ms=ms)); x += w + 1; rh = max(rh, h)
    H2 = 2 ** int(np.ceil(np.log2(y + rh))); W2 = BW if y else 2 ** int(np.ceil(np.log2(x))); im = im.crop((0, 0, W2, H2)); im.save(f'{OUT}/{name}.png', optimize=True); json.dump(dict(w=W2, h=H2, items=items), open(f'{OUT}/{name}.json', 'w')); print(name, im.size, [(q['name'], q['w'], q['h']) for q in items])
def out():
    sheet('HitHot', dict(hit=hithot(), embers=fall(3, 9, (60, 70, 80, 90, 100, 100), (20, 125), (-110, -25), 560, 'yyooor', life=(.86, .3), big=.5))); sheet('HitWarm', dict(hit=hitwarm()))
    sheet('HeroFire', dict(track=track(1), track2=track(-1), dash_fire=dashfire(), flame_up=flameup(), flame_sink=sink(), flame_fill=fill(), cinders=cinders())); Image.fromarray(pattern()).save(f'{OUT}/BurnPattern.png')
if __name__ == '__main__': out()
