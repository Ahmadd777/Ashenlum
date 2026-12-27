# The King (Docs/regions/Wax.md, "The fight"): a magpie in a coat of red wax with three flames for a crown. The coat runs off him; under it is a small old bird.
#   py -3 wax_king.py  -> Foes/King.png, sheets/foes/King.json, Temp/small_foes/King_look.png       KING_OUT=folder draws it there instead
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic
from street_foes import ROOT
from wax_foes import disc, rim, done, bend, fire
KW, KH, KX, KY = 192, 144, 84, 134
RED, REDL, REDD, REDE = '9a2228', 'd2503c', '64141f', '2a0a18'
IV, IVL, IVD = 'dcc09a', 'fff4dc', 'a07c60'
INK, SHEEN, WHITE = '1c1830', '4a5890', 'e8e4ee'
def king(H=84, lean=0., head=(.05, 0.), wing=(-70, .3), crown=3, step=0., drip=0., eye='ffd860', jaw=0., flare=1., seed=0, spread=0., far=(-80, .24)):
    w.size(KW, KH); p = Pic(); s = H / 84.; sx, sy = KX + lean * H, KY - H * .70; hem = H * .30 + spread; hx, hy = sx + head[0] * H, sy - H * .17 + head[1] * H; k = s ** .6
    def arm(ang, long, c, cl):                               # a wing in a sleeve of wax: what hangs from it is still running
        a = np.deg2rad(ang); ex, ey = sx + 4 * k + np.cos(a) * long * H, sy + 7 * k - np.sin(a) * long * H; B = bend((sx + 2 * k, sy + 6 * k), ((sx + ex) / 2, (sy + ey) / 2 - 6 * k), (ex, ey), 20)
        for i, (x, y) in enumerate(B): r = (4 + 3.4 * i / 19.) * k; q = disc(x, y, r); p.put(q, c); p.put(q & (w.yy < y - r * .3), cl)
        for i in range(5, 20, 4): x, y = B[i]; n = (8 + (i * 7 + seed * 3) % 11) * k; p.line([(x, y + 3 * k), (x, y + 5 * k + n)], c, max(2, int(3 * k))); p.put(disc(x, y + 5 * k + n, 1.8 * k + .4), cl)
        for d in (-.5, -.1, .3): p.line([(ex, ey), (ex + np.cos(a + d) * 11 * k, ey - np.sin(a + d) * 11 * k)], INK, max(2, int(3 * k))); p.line([(ex, ey - 1), (ex + np.cos(a + d) * 9 * k, ey - 1 - np.sin(a + d) * 9 * k)], SHEEN, 1)
    # his long tail, out from under the coat
    p.poly([(sx - 6 * k, KY - 14 * k), (KX - hem - 22 * k, KY - 9 * k), (KX - hem - 26 * k, KY - 3), (sx, KY - 3)], INK); p.line([(sx - 6 * k, KY - 13 * k), (KX - hem - 22 * k, KY - 8 * k)], SHEEN, 1)
    arm(*far, REDD, RED)
    t = np.clip((w.yy - sy) / max(KY - 3 - sy, 1), 0, 1); mid = sx + (KX - step * 3 - sx) * t; half = 9 * k + (hem - 9 * k) * t ** 1.35; low = KY - 3 + 2.4 * np.sin(w.xx * .55 + seed + drip) - abs(step) * 2; m = (w.yy > sy - 1) & (w.yy < low) & (np.abs(w.xx - mid) < half); u = (w.xx - mid) / np.maximum(half, 1)
    p.put(m, RED); p.put(m & (u > .3), REDD); p.put(m & (u < -.6), REDL)
    for i, (a, b) in enumerate(((-.75, .4), (-.45, .7), (-.15, .5), (.2, .85), (.5, .6), (.8, .9))): x = mid + half * a; p.put(m & (np.abs(w.xx - x) < 1.3 * k) & (t < b), REDL if i < 3 else RED); p.put(m & (np.abs(w.xx - x - 2 * k) < 1 * k) & (t < b), REDD if i < 3 else REDE)
    q = m & (np.abs(u) < .34 * (1 - t)) & (t < .55); p.put(q, WHITE); p.put(q & (u > .1), 'b8b0c8')                 # a magpie's white breast
    g = m & (w.yy > low - 5 * k - 3 * np.sin(w.xx * .4 + seed)); p.put(g, IV); p.put(g & (u < -.3), IVL); p.put(g & (u > .4), IVD)          # the hem, ivory
    c = disc(sx, sy + 2 * k, 14 * k, 6 * k); p.put(c, IV); p.put(c & (w.yy < sy), IVL); p.put(c & (w.xx > sx + 6 * k), IVD)
    for d, n in ((-11, 9), (-6, 15), (1, 8), (7, 17), (11, 10)): p.line([(sx + d * k, sy + 4 * k), (sx + d * k, sy + (4 + n) * k)], IVL if d < 0 else IV, max(1, int(2.4 * k))); p.put(disc(sx + d * k, sy + (5 + n) * k, 1.8 * k), IV)
    for x, y in bend((sx, sy), (sx - 1, (sy + hy) / 2), (hx, hy), 10): p.put(disc(x, y, 5.4 * k), INK)
    face(p, hx, hy, k, eye, jaw, seed, crown, flare, .12 + max(0, head[1]) * 1.2); arm(*wing, RED, REDL); rim(p, REDE)
    flames(p, hx, hy, k, crown, flare, seed); return done(p)
def face(p, hx, hy, k, eye, jaw, seed, crown, flare, tip=.12):
    for i, d in enumerate((-.55, -.2, .12)): a = np.pi / 2 - d * 1.1 + .35; p.poly([(hx - 5 * k, hy - 2 * k), (hx - 4 * k + np.cos(a) * 17 * k, hy - np.sin(a) * 17 * k), (hx - 1 * k, hy - 4 * k)], INK)          # three tall feathers
    c, d = np.cos(tip), np.sin(tip); L = 17 * k
    if jaw: p.poly([(hx + 2 * k, hy + 3 * k), (hx + L * .8 * c - jaw * 2, hy + L * .8 * d + jaw * 5 * k), (hx + 1, hy + 6 * k)], '3a3450')
    p.poly([(hx + 3 * k, hy - 4 * k), (hx + L * c, hy + L * d + 1), (hx + 3 * k, hy + 4 * k)], '3a3450'); p.poly([(hx + 3 * k, hy - 4 * k), (hx + L * c, hy + L * d), (hx + 4 * k, hy)], '6a6888')
    q = disc(hx, hy, 8 * k, 7 * k); p.put(q, INK); p.put(q & disc(hx - 2 * k, hy - 3 * k, 5 * k, 2.6 * k), SHEEN); p.put(disc(hx + 3.4 * k, hy - .8 * k, 2.2 * k), 'f4ecd8'); p.put(disc(hx + 3.8 * k, hy - .8 * k, 1.2 * k), eye)
    r = (w.yy > hy - 10.5 * k) & (w.yy < hy - 6 * k) & (np.abs(w.xx - hx) < 7.6 * k)
    if crown >= 0: p.put(r, 'e0a83c'); p.put(r & (w.yy < hy - 9 * k), 'ffe49a'); p.put(r & (w.xx > hx + 3 * k), 'a86c24'); [p.put((np.abs(w.xx - hx - x * k) < 1.6 * k) & (w.yy > hy - 15 * k) & (w.yy < hy - 9 * k), IVL) for x in (-5.6, 0, 5.6)]
def flames(p, hx, hy, k, crown, flare, seed): [fire(p, hx + x * k, hy - 15 * k, (15 if x == 0 else 11) * k * flare, -.05 * x / 5, seed * 5 + i, (4.4 if x == 0 else 3.4) * k) for i, x in enumerate((0, -5.6, 5.6)[:max(crown, 0)])]
def old(step=0., hug=1., look=0., crouch=0., flame=9., seed=0, face_=1, jaw=0., arms=(8, -9)):       # nothing left of the coat: thin legs, ruffled feathers, both wings round one flame
    w.size(KW, KH); p = Pic(); bx, by = KX, KY - 13 + crouch * 4; hx, hy = bx + 3 + look * 3, by - 11 + crouch * 2
    for z, f in ((-2, step), (2, -step)): p.line([(bx + z, by + 5), (bx + z + f * 3 - 1, (by + KY) / 2 + 3), (bx + z + f * 6, KY - 1)], 'a08474', 1); p.line([(bx + z + f * 6 - 1, KY - 1), (bx + z + f * 6 + 3, KY - 1)], 'a08474', 1)
    p.poly([(bx - 3, by + 1), (bx - 17, by + 7), (bx - 16, by + 9), (bx - 1, by + 6)], INK); p.line([(bx - 4, by + 1), (bx - 16, by + 7)], SHEEN, 1)
    q = disc(bx, by, 6.6, 7.6); p.put(q, INK); p.put(q & disc(bx + 3, by + 2, 4, 5), WHITE); p.put(q & disc(bx - 3, by - 3, 3, 3.4), SHEEN)
    g = np.random.default_rng(4); [p.line([(bx - 5 + i * 1.6, by - 6 + i % 3), (bx - 8 + i * 1.6, by - 9 + i % 3 + g.integers(-1, 2))], INK, 1) for i in range(6)]
    p.line([(bx, by - 6), (hx, hy)], INK, 5)
    for i, a in enumerate((2.0, 2.4, 2.8)): p.line([(hx - 2, hy - 2), (hx - 2 + np.cos(a) * (8 - i), hy - 2 - np.sin(a) * (8 - i) + (2 if i == 1 else 0))], INK, 1)
    q = disc(hx, hy, 4.6, 4.2); p.put(q, INK); p.put(q & (w.yy < hy - 1.6) & (w.xx < hx), SHEEN); p.put(q & (w.xx > hx + 1) & (w.yy > hy + 1), 'a8a4b8'); p.poly([(hx + 3, hy - 1.6), (hx + 11, hy + 2), (hx + 3, hy + 2.4)], '6a6888'); jaw and p.line([(hx + 3, hy + 3), (hx + 9, hy + 5)], '3a3450', 1); p.put(disc(hx + 1.8, hy - .6, 1.6), 'f4ecd8'); p.put(disc(hx + 2.2, hy - .6, .7), INK)
    fx, fy = bx + arms[0], by + arms[1] + 8
    for o in (-2, 2): p.line([(bx, by + o - 1), ((bx + fx) / 2 + 1, max(by, fy) + 3 + o), (fx + 2, fy + 2)], INK, 3); p.line([(bx + 1, by + o - 2), ((bx + fx) / 2 + 1, max(by, fy) + 2 + o)], SHEEN, 1)
    rim(p, REDE); flame and fire(p, fx + 1, fy, flame, 0, seed, 3.4); return done(p)
def coat(H, k):
    n = lambda **a: dict(H=H, **a); q = H < 70
    return {'idle' + k: [n(seed=1), n(seed=2, head=(.05, .01), wing=(-68, .31))], 'walk' + k: [n(step=s, lean=.02 + .02 * q, seed=i, wing=(-60, .3)) for i, s in enumerate((-1, 0, 1, 0))],
        'sweeptell' + k: [n(lean=-.06, wing=(140, .34), seed=1, eye='ffffff'), n(lean=-.12, wing=(155, .42), seed=2, eye='ffffff', flare=1.3, jaw=.5)], 'sweep' + k: [n(lean=.16, wing=(-28, .62), head=(.12, .06), seed=3, spread=8, jaw=1), n(lean=.18, wing=(-20, .66), head=(.12, .08), seed=4, spread=5, jaw=.4)],
        'lighttell' + k: [n(wing=(50, .36), seed=1), n(wing=(84, .44), far=(100, .4), seed=2, flare=1.5, head=(.02, -.03), eye='ffffff')], 'light' + k: [n(wing=(8, .5), lean=.08, seed=3, flare=1.7, jaw=1, eye='ffffff')],
        'throwtell' + k: [n(wing=(115, .34), lean=-.05, seed=1, eye='ffffff'), n(wing=(128, .38), lean=-.1, seed=2, eye='ffffff', flare=1.4)], 'throw' + k: [n(wing=(16, .56), lean=.14, seed=3, crown=0, jaw=1)],
        'bare' + k: [n(crown=0, head=(.14, .10), lean=.05, wing=(-40, .42), seed=1, eye='8a6a4a'), n(crown=0, head=(.15, .12), lean=.05, wing=(-44, .4), seed=2, eye='8a6a4a')], 'hurt' + k: [n(lean=-.1, head=(-.02, .02), wing=(-20, .4), far=(170, .3), crown=1, flare=.6, seed=5, jaw=1, spread=10)]}
KING = {'sit': [dict(H=66, wing=(-50, .34), head=(.08, .04), seed=1, spread=6), dict(H=66, wing=(-50, .33), head=(.08, .05), seed=2, spread=6)], **coat(84, 'a'), **coat(54, 'b')}
OLD = dict(idlec=[dict(seed=1), dict(seed=2, crouch=.3)], runc=[dict(step=s, seed=i, look=-.4, crouch=.4) for i, s in enumerate((-1, 0, 1, 0))], tellc=[dict(arms=(10, -20), seed=1, flame=13, jaw=1), dict(arms=(9, -24), seed=2, flame=17, jaw=1)], throwc=[dict(arms=(13, -10), seed=3, flame=20, jaw=1, look=1)], fearc=[dict(crouch=1.4, look=-1, seed=i, flame=6, arms=(6, -6)) for i in (4, 5)], outc=[dict(crouch=2, look=1, flame=0, arms=(6, -5))])
if __name__ == '__main__':
    F = [(f'{m}_{i}', king(**k)) for m, l in KING.items() for i, k in enumerate(l)] + [(f'{m}_{i}', old(**k)) for m, l in OLD.items() for i, k in enumerate(l)]; N = 8; O = os.environ.get('KING_OUT'); sheet = np.zeros((-(-len(F) // N) * KH, N * KW, 4), 'u1')
    for i, (n, a) in enumerate(F): e = a[..., 3] > 0; (e[:3].any() or e[-3:].any() or e[:, :3].any() or e[:, -3:].any()) and print('   touches the edge:', n); sheet[i // N * KH:i // N * KH + KH, i % N * KW:i % N * KW + KW] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save((O or f'{ROOT}/Assets/Sprites/Pixel/Foes') + '/King.png'); json.dump(dict(cw=KW, ch=KH, cols=N, px=KX, py=KY, names=[n for n, _ in F]), open((O or f'{ROOT}/Tools/art/pixel/sheets/foes') + '/King.json', 'w'))
    o = Image.new('RGB', im.size, (204, 122, 40)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/small_foes/King_look.png'); print('King', len(F), im.size)
