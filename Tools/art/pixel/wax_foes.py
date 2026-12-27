# Who lives in the house of wax (Docs/regions/Wax.md): the candle bearer, who melts while he fights, and the snuffer, who puts out what the hero has lit.
#   py -3 wax_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/<Name>.png, sheets/foes/<Name>.json, a look in Temp/small_foes/      afterwards: flesh.py
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from scipy import ndimage as nd
import worlds as w; from worlds import Pic
from street_foes import ROOT
def disc(x, y, rx, ry=None): return np.hypot((w.xx - x) / rx, (w.yy - y) / (ry or rx)) < 1
def rim(p, c): p.put(nd.binary_dilation(p.m, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~p.m, c)
def done(p): return np.dstack([p.a, p.m.astype('u1') * 255])
def bend(a, b, c, n=14): t = np.linspace(0, 1, n)[:, None]; a, b, c = map(np.array, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c

# ---- CANDLE BEARER ---- a bird of wax with its own flame on its head. The flame eats it: tall and heavy, then half, then a stump that runs
CW, CH, CX, CY = 124, 92, 46, 84
WAX, LIT, SHADE, DEEP, EDGE = 'd8c4b4', 'fff4e0', 'a88c8c', '7a5c6a', '2c1626'
def fire(p, x, y, h, lean=0., seed=0, wide=5.):
    g = np.random.default_rng(seed); k = g.uniform(-1.5, 1.5)
    for c, b in (('c8401e', 1.), ('f58c2e', .8), ('ffc84a', .58), ('fffbe0', .32)):
        H = h * (b * .8 + .2); up = (y + 2 - w.yy) / H; q = (up >= 0) & (up < 1); u = np.abs(w.xx - x - lean * up * h - k * up * up); p.put(q & (u < wide * b * np.sqrt(np.clip(1 - up, 0, 1)) * (.7 + .7 * up)), c)
def bearer(H=46, head=(.08, 1.), lean=0., step=0., flame=11., fl=0., seed=0, jaw=0., eye='1c0c18', puddle=0., drip=0., splash=False):
    w.size(CW, CH); p = Pic(); s = (H / 46.) ** .55; hem = 14 * s + puddle; top = H * .56; sx, sy = CX + lean * H, CY - top; hx, hy = CX + head[0] * H, CY - head[1] * H; r = 5.6 * s
    for z, f in ((-3, step), (3, -step)):                      # two claws under the hem
        x = CX + z * s + f * 4 * s; p.line([(x, CY - 5), (x, CY - 1)], DEEP, 2); p.line([(x - 1, CY - 1), (x + 4, CY - 1)], DEEP, 2)
    # the robe: wax that ran down and set, wide at the floor
    t = np.clip((w.yy - sy) / max(top - 2, 1), 0, 1); mid = sx + (CX - step * 1.5 - sx) * t; half = (6.4 * s) + (hem - 6.4 * s) * t ** 1.5; low = CY - 3 + 2.2 * np.sin(w.xx * .9 + seed + drip) - abs(step) * 1.5
    m = (w.yy > sy - 2) & (w.yy < low) & (np.abs(w.xx - mid) < half); u = (w.xx - mid) / np.maximum(half, 1); p.put(m, WAX); p.put(m & (u > .35), SHADE); p.put(m & (u > .75), DEEP); p.put(m & (u < -.45), LIT)
    for i, (a, b) in enumerate(((-.55, .5), (-.1, .8), (.3, .62), (.6, .9))):      # runs: each ends in a drop
        x = mid + half * a; p.put(m & (np.abs(w.xx - x) < .9) & (t < b), LIT if i < 2 else WAX); p.put(m & (np.abs(w.xx - x - 1.5) < .6) & (t < b), SHADE if i < 2 else DEEP)
    if puddle: q = disc(CX, CY - 1, hem + puddle, 3) & (w.yy < CY); p.put(q, WAX); p.put(q & (w.yy < CY - 2), LIT)
    # a wing that melted to his side
    f = [(sx - 3 * s, sy + 2), (sx + 3 * s, sy + 3), (sx + 1 * s - lean * 5, sy + top * .48), (sx - 4 * s, sy + top * .34)]; q = p.poly(f, SHADE); p.put(q & (w.xx < sx - 1), WAX); p.line([f[0], f[3], f[2]], DEEP, 1)
    N = bend((sx, sy + 2), (sx + (hx - sx) * .1, sy - (sy - hy) * .75 if hy < sy else sy - 7 * s), (hx, hy)); 
    for i, (x, y) in enumerate(N): q = disc(x, y, 3.9 * s - i * .07); p.put(q, WAX); p.put(q & (w.xx > x + 1), SHADE); p.put(q & (w.xx < x - 1.6 * s), LIT)
    # the head, its beak long and heavy with wax
    a = np.arctan2(N[-1][1] - N[-4][1], N[-1][0] - N[-4][0]); down = np.clip((np.sin(a) + 1) / 2, 0, 1); tip = .5 + down * .55; bx, by = np.cos(tip), np.sin(tip); L = 16 * s
    for sgn in ((1,) if jaw else ()): p.poly([(hx + 1, hy + 2), (hx + bx * L * .8 - by * jaw * 3, hy + by * L * .8 + bx * jaw * 4), (hx + 1, hy + 4 * s)], DEEP)
    p.poly([(hx, hy - 3.6 * s), (hx + bx * L + by * 1, hy + by * L + 1), (hx - by * 3, hy + 3.4 * s)], SHADE); p.poly([(hx, hy - 3.8 * s), (hx + bx * L + 1, hy + by * L), (hx + 1, hy)], WAX)
    q = disc(hx, hy, r * 1.08, r); p.put(q, WAX); p.put(q & (w.yy > hy + r * .35), SHADE); p.put(q & disc(hx - r * .3, hy - r * .4, r * .6, r * .4), LIT)
    p.put(disc(hx + r * .4, hy - r * .05, 1.7 * s + .3, 2.1 * s + .3), '1c0c18'); p.put(disc(hx + r * .4, hy - .3, .8), eye); p.line([(hx + r * .4, hy + 2), (hx + r * .3, hy + 2 + 3 * s)], DEEP, 1)      # an eye that ran
    H2 = [(hx + bx * L * .45, hy + by * L * .45 + 2, 5), (hx - r * .5, hy + r * .7, 7)] + [(x, y + 3, n) for (x, y), n in zip(N[3:-3:3], (4, 7, 5, 6))]
    for i, (x, y, n) in enumerate(H2): n = n * s + (i * 5 + seed * 2) % 3; p.line([(x, y), (x, min(y + n, CY - 1))], WAX if i % 2 else SHADE, 2); p.put(disc(x, min(y + n, CY - 2), 1.5), LIT if i % 2 else WAX)
    for sx2, n in ((-1, 6), (1, 4)): x = sx + sx2 * 6 * s; p.line([(x, sy + 2), (x + sx2, sy + 2 + n * s)], WAX if sx2 < 0 else SHADE, 3)
    p.m[w.yy > CY - .4] = False                             # nothing of him goes into the floor
    rim(p, EDGE)
    if splash:                                               # the flame bursts on the floor before him
        x = min(hx + bx * L + 5, CW - 14); [fire(p, x + a * s, CY - 1, b * s, c, seed + i, 5 * s) for i, (a, b, c) in enumerate(((-7, 11, -.3), (7, 13, .35), (0, 20, .05)))]
    if flame: p.line([(hx - 1, hy - r), (hx - 1, hy - r - 2)], EDGE, 1); fire(p, hx - 1, hy - r - 1, flame, fl, seed, 3.2 + flame * .16)
    return done(p)
def size(H, k):
    W4 = [dict(H=H, step=s, head=(.10 + .02 * s, 1. - abs(s) * .02), lean=.02, seed=i, fl=-.25) for i, s in enumerate((-1, 0, 1, 0))]
    return {f'idle{k}': [dict(H=H, seed=1), dict(H=H, seed=2, head=(.07, .98))], f'walk{k}': W4,
        f'tell{k}': [dict(H=H, head=(-.12, 1.05), lean=-.06, seed=1, flame=14, jaw=.4), dict(H=H, head=(-.24, 1.06), lean=-.10, seed=2, flame=18, jaw=.8, eye='ffc84a'), dict(H=H, head=(-.28, 1.05), lean=-.12, seed=3, flame=22, jaw=1, eye='ffffff')],
        f'blow{k}': [dict(H=H, head=(.92, .24), lean=.14, seed=4, flame=6, fl=-.6, jaw=1, eye='ffffff', splash=True)], f'held{k}': [dict(H=H, head=(.86, .2), lean=.12, seed=5, flame=6), dict(H=H, head=(.84, .21), lean=.12, seed=6, flame=7)]}
BEARER = {**size(46, 'a'), **size(33, 'b'),
    'idlec': [dict(H=21, seed=1, puddle=1), dict(H=20, seed=2, puddle=1)], 'runc': [dict(H=21, step=s * 1.2, head=(.34, .95), lean=.12, seed=i, fl=-.7, flame=13) for i, s in enumerate((-1, 0, 1, 0))],
    'tellc': [dict(H=19, head=(-.2, .95), lean=-.1, seed=1, flame=15, jaw=.6, eye='ffc84a'), dict(H=17, head=(-.3, .95), lean=-.14, seed=2, flame=19, jaw=1, eye='ffffff')], 'leapc': [dict(H=22, head=(.62, .8), lean=.26, step=-1.4, seed=3, flame=17, fl=-1., jaw=1, eye='ffffff')],
    'out': [dict(H=14, head=(.3, .7), seed=4, flame=5, puddle=4), dict(H=9, head=(.6, .5), seed=5, flame=0, puddle=7)]}

# ---- SNUFFER ---- the only dark thing in the house. It never looks at him: it looks for light
SW, SH, SX, SY = 116, 104, 44, 96
CL, CLL, CLD, CLE, BRASS, BRL = '4a3050', '8a6484', '2e1a36', '140a18', 'b8863c', 'ffe49a'
def snuffer(step=0., bob=0., hook=(14, -30, 62), look=0., hem=0., glow=0.):
    w.size(SW, SH); p = Pic(); hx, hy = SX + 2 + look, SY - 42 + bob; f = np.deg2rad(hook[2]); gx, gy = SX + hook[0], SY + hook[1] + bob; dx, dy = np.cos(f), -np.sin(f)
    for z, s in ((-3, step), (4, -step)): p.line([(SX + z + s * 5, SY - 6), (SX + z + s * 5, SY - 1), (SX + z + s * 5 + 4, SY - 1)], 'a08474', 2)
    # the cloak: narrow shoulders, straight folds down to the floor
    t = np.clip((w.yy - hy) / (SY - 3 - hy), 0, 1); mid = hx + (SX - step * 2 - hem - hx) * t; half = 5 + 9 * t ** .8; low = SY - 3 + 1.6 * np.sin(w.xx * 1.3 + step); m = (w.yy > hy) & (w.yy < low) & (np.abs(w.xx - mid) < half); u = (w.xx - mid) / half
    p.put(m, CL); p.put(m & (u > .3), CLD); p.put(m & (u < -.62), CLL)
    for a in (-.3, .05, .5): p.put(m & (np.abs(w.xx - mid - half * a) < .7) & (t > .3), CLD if a < .3 else CLE)
    # the hood, long and bent over; out of it only a pale beak
    p.poly([(hx - 7, hy + 7), (hx - 8, hy - 4), (hx - 2, hy - 11), (hx + 7, hy - 7), (hx + 9, hy + 1), (hx + 4, hy + 8)], CL); p.poly([(hx - 7, hy + 5), (hx - 8, hy - 4), (hx - 2, hy - 11), (hx + 2, hy - 9), (hx - 4, hy - 3)], CLL)
    p.poly([(hx + 2, hy - 4), (hx + 8, hy - 4), (hx + 8, hy + 3), (hx + 3, hy + 5)], CLE); p.poly([(hx + 5, hy - 2), (hx + 17, hy + 5), (hx + 5, hy + 3)], 'e6d6bc'); p.line([(hx + 6, hy + 2), (hx + 16, hy + 5)], 'a08474', 1)
    # the pole with its bell of brass
    a, b = (gx - dx * 18, gy - dy * 18), (gx + dx * 34, gy + dy * 34); p.line([a, b], CLE, 4); p.line([a, b], '7a5030', 2); q = (b[0] + 5, b[1] + 1); p.line([b, q], CLE, 3); p.line([b, q], BRASS, 1)
    x, y = q; p.poly([(x - 2, y), (x + 2, y), (x + 6, y + 10), (x - 6, y + 10)], BRASS); p.line([(x - 2, y + 1), (x - 5, y + 9)], BRL, 1); p.line([(x - 6, y + 10), (x + 6, y + 10)], '6a4420', 2)
    if glow: p.put(disc(x, y + 11, 4 * glow, 2), 'ffc84a')
    s = (hx - 1, hy + 11); p.line([s, ((s[0] + gx) / 2 + 1, max(s[1], gy) + 3), (gx, gy)], CLE, 6); p.line([s, ((s[0] + gx) / 2 + 1, max(s[1], gy) + 3), (gx, gy)], CL, 4); p.put(disc(gx, gy, 2.4), 'a08474')
    rim(p, CLE); return done(p)
SNUFF = dict(idle=[dict(), dict(bob=1)], walk=[dict(step=s, bob=-abs(s) * 1., hem=s, hook=(14, -30, 62 + 2 * s)) for s in (-1, 0, 1, 0)], tell=[dict(hook=(12, -36, 74), look=-2), dict(hook=(10, -42, 84), look=-3, bob=-1)],
    snuff=[dict(hook=(18, -34, 22), look=4, bob=2, glow=1)], held=[dict(hook=(18, -33, 18), look=4, bob=2), dict(hook=(17, -32, 24), look=3, bob=1)])

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); ONLY = sys.argv[1:]
    for name, fn, moves, cw, ch, px, py, bg in (('Bearer', bearer, BEARER, CW, CH, CX, CY, (138, 84, 52)), ('Snuffer', snuffer, SNUFF, SW, SH, SX, SY, (138, 84, 52))):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', fn(**k)) for m, l in moves.items() for i, k in enumerate(l)]; N = 6; sheet = np.zeros((-(-len(F) // N) * ch, N * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[:3].any() or e[-3:].any() or e[:, :3].any() or e[:, -3:].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // N * ch:i // N * ch + ch, i % N * cw:i % N * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=N, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, bg); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
