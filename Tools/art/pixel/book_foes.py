# Who lives in the painted book (WORLDS.md). The page is light, so they are ink: violet, wet, with one red eye. Red is what they do to him.
#   py -3 book_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/{Blot,InkHeron,Letters}.png, sheets/foes/*.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from scipy import ndimage as nd
import worlds as w; from worlds import Pic, edge, curve, noise
from street_foes import out, spark, turn, ROOT
INK, INKD, INKL, INKW = '2f2860', '171230', '5a50a0', '8a80cc'; RED, REDL, REDD = 'c4322c', 'ff6a4a', '741a26'; GOLD, GOLDL = 'd6992a', 'f4d470'; PAPER, WHITE = 'f2e4c0', 'fff6dc'
def rgb(c): return np.array(w.hx(c))
def disc(x, y, rx, ry=None): return np.hypot((w.xx - x) / rx, (w.yy - y) / (ry or rx)) < 1

# ---- BLOT ---- a stain that has seen him. It stands up as his own shape and does what he did
BW, BH, BX, BY = 104, 72, 46, 64
HERO = np.asarray(Image.open(f'{ROOT}/Assets/Resources/Pixel/Hero.png').convert('RGBA')); ITEMS = {i['name']: i for i in json.load(open(f'{ROOT}/Tools/art/pixel/Hero.json'))['items']}
def pool(p, wide=20., high=4.5, k=0, eye=True, cut=None):
    xx, yy = w.xx, w.yy; r = np.random.default_rng(k); u = (xx - BX) / wide; m = (np.abs(u) < 1) & (yy > BY - high * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (1 + .3 * np.sin(xx / 4. + k * 2.1))) & (yy <= BY + 1); p.put(m, INKD); p.put(m & (yy < BY - 1), INK); p.put(edge(m, 1), INKL); p.put(m & (np.abs(xx - BX + wide * .4) < 3) & (np.abs(yy - BY + 2) < .8), INKW)
    for i in range(3): a = BX + (wide + 3 + i * 3) * (1 if (i + k) % 2 else -1); p.put(np.hypot(xx - a, yy - BY) < 1.6 - .4 * i, INK)
    if eye: p.put(disc(BX + 3, BY - high * .55, 2.4, 1.8), WHITE); p.put(disc(BX + 3.6, BY - high * .55, 1.2), RED)
def shape(frame, eye=RED, drip=0, upto=1., glint=False, wet=0, wide=13.):          # his own frame, poured in ink. upto: how much of it has come out of the puddle
    w.size(BW, BH); p = Pic(); xx, yy = w.xx, w.yy; i = ITEMS[frame]; a = HERO[i['y']:i['y'] + i['h'], i['x']:i['x'] + i['w']]; ox, oy = int(BX - i['px'] * i['w']), int(BY - 14 - (1 - i['py']) * i['h']) + 1
    q = np.zeros((BH, BW, 4), 'u1'); q[oy:oy + i['h'], ox:ox + i['w']] = a; R, G, B = (q[..., c].astype(int) for c in range(3)); on = q[..., 3] > 0; fire = on & (R > 170) & (B < 120) & (R - B > 90); sweep = on & (R + G + B > 560) & ((np.hypot(xx - BX, yy - BY + 14) > 15) | (B >= R - 6)); bone = on & (R + G + B > 520) & ~sweep & ~fire; lum = R + G + B
    if upto < 1.: s = int((1 - upto) * 34); on, fire, sweep, bone = (np.pad(z, ((s, 0), (0, 0)))[:BH] & (yy <= BY) for z in (on, fire, sweep, bone)); lum = np.pad(lum, ((s, 0), (0, 0)))[:BH]
    body = on & ~sweep & ~fire; p.put(body, INK); p.put(body & (lum < 60), INKD); p.put(body & (lum > 170), INKL); p.put(bone, INKW); p.put(bone & (lum > 640), 'b8b0e8'); p.put(fire, INK); p.put(fire & (R > 235), INKL); p.put(sweep, RED); p.put(sweep & (lum > 690), REDL)
    # what runs down from it
    r = np.random.default_rng(len(frame) + drip * 7 + ord(frame[-1])); c = np.where(body.any(0))[0]
    for _ in range(5): x = int(r.choice(c)) if len(c) else BX; y = np.where(body[:, x])[0]; L = int(r.integers(2, 6)); len(y) and p.put((xx == x) & (yy > y[-1]) & (yy <= min(y[-1] + L, BY)), INK); len(y) and y[-1] + L < BY and p.put(disc(x + .5, y[-1] + L, 1.3), INK)
    if bone.any(): ys, xs = np.where(bone); ex, ey = np.median(xs) + 1, np.median(ys); p.put(disc(ex, ey, 2.6), INKD); p.put(disc(ex, ey, 1.6), eye); glint and spark(p, ex, ey - 6, 7)
    pool(p, wide, 2.6 + wet, drip, False); return out(p)
def flat(k, wide, high): w.size(BW, BH); p = Pic(); pool(p, wide, high, k); return out(p)
BLOT = dict(pool=[(flat, dict(k=0, wide=19, high=5)), (flat, dict(k=1, wide=21, high=4)), (flat, dict(k=2, wide=17, high=6)), (flat, dict(k=3, wide=20, high=4.5))],
    rise=[(flat, dict(k=4, wide=16, high=9)), (shape, dict(frame='idle_0', upto=.3, wet=4, wide=17)), (shape, dict(frame='idle_1', upto=.62, wet=3, wide=15, drip=1)), (shape, dict(frame='idle_2', upto=.9, wet=1, wide=14, drip=2))],
    idle=[(shape, dict(frame=f'idle_{i}', drip=i)) for i in (0, 2, 3, 5)], tell=[(shape, dict(frame='strike_0', drip=1, eye=REDL)), (shape, dict(frame='strike_1', drip=2, eye=WHITE)), (shape, dict(frame='strike_1', drip=3, eye=WHITE, glint=True))],
    strike=[(shape, dict(frame=f'strike_{i}', drip=i, eye=WHITE)) for i in (2, 3, 4, 5, 6)], sink=[(shape, dict(frame='idle_2', upto=.8, wet=1, drip=3)), (shape, dict(frame='idle_1', upto=.5, wet=3, wide=16, drip=4)), (shape, dict(frame='idle_0', upto=.2, wet=4, wide=18, drip=5)), (flat, dict(k=5, wide=20, high=6))])

# ---- INK HERON ---- six strokes of a wide brush. Its beak is a pen with red in it: what it crosses out is gone
HW, HH, HX, HY = 128, 106, 58, 96
def brush(p, pts, a, b, c=INK, k=0):                    # a stroke: thick where it begins, torn where it ends
    q = np.array(curve(pts)); n = len(q); r = np.random.default_rng(k)
    for i, (x, y) in enumerate(q): t = i / (n - 1.); h = a + (b - a) * t; p.put(disc(x, y, max(.8, h)), c)
    e = q[-1]; d = q[-1] - q[-4]; d = d / (np.hypot(*d) + 1e-6); [p.line([(e[0] - d[1] * s, e[1] + d[0] * s), (e[0] + d[0] * L - d[1] * s, e[1] + d[1] * L + d[0] * s)], c) for s, L in zip(np.linspace(-b, b, 4), r.uniform(1, 6, 4))]
def heron(legs=((-4, 0), (5, 0)), head=(15, -54), look=8., bob=0., wing=0., drop=0., eye=RED, glint=False, lean=0., coil=0.):
    w.size(HW, HH); p = Pic(); xx, yy = w.xx, w.yy; bx, by = HX + lean, HY - 30 + bob; hx, hy = HX + head[0], HY + head[1]
    for (fx, fy), z, c in zip(legs, (-2, 2), (INKD, INK)): f = (HX + fx, HY - fy); k = ((bx + z + f[0]) / 2 - 4, (by + 8 + f[1]) / 2 - 1); p.line([(bx + z, by + 4), k], c, 3); p.line([k, f], c, 1); p.put(disc(*k, 1.8), c); [p.line([f, (f[0] + d, f[1])], c) for d in (-4, 4, 8)]
    t = turn(bx, by, -16 + lean * .8)                    # the back falls away behind it, like a coat on a hook
    brush(p, [t(9, -3), t(0, -5), t(-10, 1), t(-20, 11)], 5.4, 2.2, INK, 1); brush(p, [t(8, 1), t(-2, 2), t(-12, 9)], 4.4, 1.4, INKD, 2); p.line(curve([t(9, -7), t(0, -9.4), t(-11, -3), t(-20, 8)]).tolist(), INKL, 1); [p.line(curve([t(-2 - i * 4, 3 + i), t(-7 - i * 4, 9 + i * 2), t(-9 - i * 5, 17 + i)]).tolist(), INKD if i % 2 else INK, 2) for i in range(3)]
    if wing > 0:                                         # wings as a pen would do them: one bone, and long loose feathers under it
        a, b, c = t(5, -6), t(-6, -14 - wing), t(-22 - wing * .5, -16 - wing * 1.5); n = 7
        for i in range(n): k = (i + .6) / n; q = np.array(b) + (np.array(c) - np.array(b)) * max(0, k * 1.5 - .5) if k > .33 else np.array(a) + (np.array(b) - np.array(a)) * k * 3; e = q + np.array((-7 - i * 1.6, 15 - i * 1.4 + wing * .2)); p.line(curve([tuple(q), tuple(q + (e - q) * .5 + np.array((1, -1))), tuple(e)]).tolist(), INK if i % 2 else INKD, 4)
        p.line(curve([a, b, c]).tolist(), INK, 4); p.line(curve([(a[0], a[1] - 2), (b[0], b[1] - 2), (c[0], c[1] - 2)]).tolist(), INKL, 1)
    c0 = t(9, -3); dx, dy = hx - c0[0], hy - c0[1]; n = [c0, (c0[0] + 9 + coil, c0[1] - 3 + dy * .10), (c0[0] + 1 + dx * .15 - coil * .6, c0[1] + dy * .55), (hx - 7, hy + (3 if dy < -15 else -4)), (hx - 1, hy)]; q = curve(n); L = len(q)
    for i, (a, b) in enumerate(q): p.put(disc(a, b, 3.6 - 1.7 * i / L), INK)
    p.line([(a - 1.4, b - .6) for a, b in q[2:]], INKL); [p.line([(q[2][0] + i * 2 - 1, q[2][1] + 1), (q[2][0] + i * 2 - 2, q[2][1] + 7 + (i % 2) * 3)], INK if i % 2 else INKL) for i in range(4)]
    f = turn(hx, hy, look); p.put(disc(hx, hy, 4.4, 3.4), INK); [p.line(curve([f(-3, -2), f(-10, -4 - i * 2), f(-17 - i * 2, 0 - i * 3)]).tolist(), INK if i else INKL) for i in range(2)]
    p.poly([f(2, -2.6), f(13, -1.4), f(26, .8), f(13, 2), f(2, 2.6)], GOLD); p.line([f(2, -2.6), f(13, -1.4), f(26, .8)], GOLDL); p.poly([f(14, -1.4), f(27, .8), f(14, 2)], RED); p.line([f(3, .4), f(24, .8)], REDD); e = f(.6, -.4); p.put(disc(*e, 2.4), WHITE); p.put(disc(*e, 1.3), eye); glint and spark(p, *f(27, 0), 8)
    if drop > 0: e = f(27, 1); p.put(disc(e[0], e[1] + drop * .5, 1.2 + drop * .22, 1.4 + drop * .34), RED); p.put(disc(e[0] - .8, e[1] + drop * .3, .9), REDL)
    return out(p)
S4 = [((-9, 0), (9, 0)), ((-3, 0), (4, 7)), ((8, 0), (-7, 0)), ((3, 7), (-2, 0))]
HERON = dict(idle=[dict(), dict(bob=1, head=(15, -53), look=13, coil=1)], walk=[dict(legs=l, head=(19 - (i % 2) * 6, -52), look=10, bob=-(i % 2), coil=(i % 2) * 2) for i, l in enumerate(S4)],
    tell=[dict(head=(6, -60), look=-34, wing=3, eye=REDL, drop=2), dict(head=(-3, -62), look=-58, wing=8, eye=WHITE, drop=4, lean=-3), dict(head=(-6, -62), look=-66, wing=11, eye=WHITE, drop=6, lean=-4, glint=True)],
    cross=[dict(head=(31, -22), look=44, wing=10, eye=WHITE, lean=6, bob=4, legs=((-12, 0), (12, 0))), dict(head=(35, -14), look=24, wing=5, eye=WHITE, lean=8, bob=6, legs=((-12, 0), (13, 0)))],
    wipe=[dict(head=(25, -26), look=62, lean=4, bob=4, eye='8a6a8a'), dict(head=(22, -25), look=74, lean=3, bob=5, eye='8a6a8a')])

# ---- LETTERS ---- they have got up and gone. When four of them stand in a row, read them: they do what they say
LW, LH, LX, LY = 52, 52, 26, 45
def letter(ch, legs=0, air=False, flat=1., eye=RED, red=False):
    w.size(LW, LH); p = Pic(); xx, yy = w.xx, w.yy; f = w.font('Cinzel-VariableFont_wght.ttf', 33); f.set_variation_by_axes([900]); g = w.words(ch, f); h, W_ = g.shape
    if flat < 1.: n = max(3, int(h * flat)); g = g[(np.arange(n) * h / n).astype(int)]; h = n
    foot = 0 if flat < 1. else 6; y0 = LY - foot - h + 1; x0 = LX - W_ // 2; m = np.zeros((LH, LW), bool); m[y0:y0 + h, x0:x0 + W_] = g; m = nd.binary_dilation(m, structure=np.array([[0, 0, 0], [0, 1, 1], [0, 0, 0]], bool))
    if foot:
        for s in (-1, 1): d = (s * 2 if air else (3 if (s > 0) == (legs == 0) else -2)); a = (LX + s * 3.5, LY - foot); b = (LX + s * 3.5 + d, LY - (3 if air else 0)); p.line([(a[0], a[1] - 2), (a[0] - 1.5, a[1] + 3), b], INK, 2); p.line([(b[0] - 1, b[1]), (b[0] + 4, b[1])], INK)
    a, b, c = (RED, REDL, REDD) if red else (INK, INKL, INKD); p.put(nd.binary_dilation(m, iterations=2), GOLDL if red else PAPER); p.put(m, a); p.put(edge(m, 1), b); p.put(m & edge(m[::-1], 1)[::-1], c)
    ys, xs = np.where(m); ex, ey = LX, y0 + h * .34; k = np.argmin((xs - ex - 2) ** 2 + (ys - ey) ** 2); ex, ey = xs[k], ys[k]
    if flat > .5: p.put(disc(ex, ey, 4.2), INKD); p.put(disc(ex, ey, 3.3), WHITE); p.put(disc(ex + .8, ey, 1.7), eye)
    return out(p)
WORDS = 'JUMPBITEHD'; LETTERS = {c: [dict(ch=c, legs=0), dict(ch=c, legs=1), dict(ch=c, air=True, eye=INKD), dict(ch=c, flat=.4), dict(ch=c, eye=INKD, red=True), dict(ch=c, air=True, eye=INKD, red=True)] for c in WORDS}
if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); as_ = lambda draw, moves: {m: [(draw, k) for k in l] for m, l in moves.items()}; ONLY = sys.argv[1:]
    for name, moves, cw, ch, px, py in (('Blot', BLOT, BW, BH, BX, BY), ('InkHeron', as_(heron, HERON), HW, HH, HX, HY), ('Letters', as_(letter, LETTERS), LW, LH, LX, LY)):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', f(**k)) for m, l in moves.items() for i, (f, k) in enumerate(l)]; C = 8; sheet = np.zeros((-(-len(F) // C) * ch, C * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // C * ch:i // C * ch + ch, i % C * cw:i % C * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=C, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, (232, 213, 168)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
