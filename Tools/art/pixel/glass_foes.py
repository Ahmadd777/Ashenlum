# Who lives in the glass house. All three are dark plum and pale bone, because everything around them is green and gold.
#   py -3 glass_foes.py   -> Assets/Sprites/Pixel/Foes/{Gardener,Spitter,GlassMoth}.png, sheets/foes/*.json, a look in Temp/small_foes/
# Gardener: a stooped bird in a straw hat. The beak is a pair of garden shears. Spitter: a fat bird that never leaves its nest, cheeks full of seeds. Moth: four panes and a thread of a body.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
D, M, L, B, S = '1f1428', '432b4e', '7b5a86', 'f0e4c8', 'b09c84'; STEEL, STEELD, EDGE = '9db0b4', '566870', 'f4fbf0'; STRAW, STRAWD, STRAWL = 'd8a84c', '8f6428', 'f6dc8c'
def out(p): return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def outline(p):                                          # one dark dot all round: nobody gets lost in front of the glass
    m = p.m.copy(); r = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = np.roll(np.roll(m, dy, 0), dx, 1); r |= q
    p.put(r & ~m, '140c1c')

# ---- GARDENER ----  looks right, stands at (GX, GY)
GW, GH, GX, GY = 128, 72, 46, 66
def gardener(hx=15, hy=36, open_=0., tilt=0., bob=0, step=None, lean=0., eye='ff6a3a', glint=False, hat=0, wing=0., down=0.):
    w.size(GW, GH); p = Pic(); xx, yy = w.xx, w.yy; x, y = GX, GY - 1; by = y - 25 + bob + down; bx = x - 3 + lean
    feet = step or ((-5, 0), (6, 0))
    for (fx, fy), c, s in ((feet[0], D, 0), (feet[1], M, 1)): kx = (bx + x + fx) / 2 - 4; ky = y - 10 + bob * .5 - fy * .5 + down * .5; p.line([(bx + s * 3 - 1, by + 8), (kx, ky), (x + fx, y - fy)], c, 3); p.line([(x + fx - 3, y - fy), (x + fx + 5, y - fy)], c, 2)
    # tail feathers, coat of moss, the hunched back
    p.poly(curve([(bx - 6, by - 2), (bx - 19, by + 6), (bx - 23, by + 17), (bx - 15, by + 13), (bx - 4, by + 9)]).tolist(), D); p.line(curve([(bx - 8, by + 1), (bx - 18, by + 8), (bx - 21, by + 15)]).tolist(), M)
    b = p.poly(curve([(bx - 13, by + 5), (bx - 14, by - 6), (bx - 5, by - 14), (bx + 7, by - 11), (bx + 12, by - 1), (bx + 7, by + 9), (bx - 4, by + 11), (bx - 13, by + 5)]).tolist(), M); p.put(b & (yy > by + 4), D); p.put(b & (((xx - bx) * .6 + (yy - by)) % 6 < 1.1) & (yy > by - 6), D); p.put(edge(b, 1) & (xx < bx + 6), L)
    q = b & (yy < by - 8 + 2 * np.sin(xx * .9)) & (xx < bx + 4); p.put(q, '5f7f3a'); p.put(q & edge(b, 1), 'a8cc58'); p.line([(bx - 7, by - 12), (bx - 8, by - 17)], '5f7f3a'); p.put(np.hypot(xx - bx + 8, yy - by + 18) < 1.8, 'f0e6b0')
    ap = p.poly([(bx + 3, by - 2), (bx + 11, by - 1), (bx + 9, by + 13), (bx - 1, by + 14)], '7a4a34'); p.put(ap & (xx < bx + 3), '5a3428'); p.put(edge(ap, 0, -1), 'a06a48'); p.line([(bx + 3, by + 5), (bx + 9, by + 5)], '5a3428')
    if wing: r = curve([(bx - 2, by - 6), (bx - 12, by - 14 - 8 * wing), (bx - 25, by - 11 - 14 * wing), (bx - 18, by - 3 - 4 * wing), (bx - 6, by + 3)]).tolist(); p.poly(r, D); p.line(r[:len(r) // 2], L); [p.line([(bx - 6, by - 2), (bx - 24 + i * 5, by - 9 - 12 * wing + i * 3)], M) for i in range(3)]
    # neck and head
    X, Y = x + hx + lean, y - hy + bob + down; n = curve([(bx + 6, by - 8), (bx + 13 + hx * .1, by - 4 - max(0, hy - 30) * .3), (X - 7, Y + 7), (X - 1, Y + 1)]).tolist(); p.line(n, M, 6); p.line([(a, c - 2) for a, c in n], L); p.line([(a, c + 2) for a, c in n], D)
    h = np.hypot(xx - X, (yy - Y) * 1.1) < 6.2; p.put(h, B); p.put(h & (yy > Y + 2), S)
    # the shears: two blades and the screw they turn on
    for s in (1, -1):
        a = np.deg2rad(tilt + s * open_ * .5); c, d = np.cos(a), np.sin(a); T = lambda u, v: (X + 6 + u * c - v * d, Y + 1 + u * d + v * c); v = 1 if s > 0 else -1
        bl = p.poly([T(-2, 0), T(3, 3.4 * v), T(12, 3.6 * v), T(24, 0), T(12, -.4 * v)], STEEL if s < 0 else STEELD); p.line([T(3, 0), T(23, 0)], EDGE if open_ > 6 else STEELD); s < 0 and p.line([T(3, -3.2), T(12, -3.4), T(23, 0)], 'c8d6d4'); p.put(bl & (((xx * 5 + yy * 9) % 31) < 2) & (xx < X + 18), 'a0603c')
    p.put(np.hypot(xx - X - 7, yy - Y - 1) < 2.3, STRAWD); p.put(np.hypot(xx - X - 7, yy - Y - 1) < 1.1, STRAWL)
    # the hat hides everything but the eye
    if hat < 9:
        hy_ = Y - 4 - hat; e = np.hypot((xx - X + 1) / 15.5, (yy - hy_ - (xx - X) * .10) / 3.6) < 1; p.put(e, STRAW); p.put(e & (yy > hy_ + (xx - X) * .10 + .5), STRAWD); p.put(e & (((xx - X) * .8 + yy) % 5 < 1), STRAWD); cr = p.poly(curve([(X - 8, hy_), (X - 6, hy_ - 7), (X - 1, hy_ - 9), (X + 5, hy_ - 6), (X + 7, hy_)]).tolist(), STRAW); p.put(cr & (xx > X + 2), STRAWD); p.put(edge(cr, 1), STRAWL); p.put(cr & (yy > hy_ - 3) & (yy < hy_), '7a2f3a'); p.put(edge(e, 1) & ~cr, STRAWL)
    p.put((np.abs(xx - X - 2) < 2.2) & (np.abs(yy - Y - .5) < 1.6), D); p.put((np.abs(xx - X - 2) < 1.2) & (np.abs(yy - Y - .5) < .9), eye)
    if glint: gx, gy = X + 26, Y - 9; p.put((np.abs(xx - gx) < 6) & (np.abs(yy - gy) < .7) | (np.abs(yy - gy) < 6) & (np.abs(xx - gx) < .7) | (np.hypot(xx - gx, yy - gy) < 1.9), 'ffffff')
    outline(p); return out(p)
W4 = [((-9, 0), (9, 0)), ((-3, 0), (3, 4)), ((8, 0), (-8, 0)), ((2, 4), (-3, 0))]
GARDENER = dict(idle=[dict(), dict(bob=1, open_=8), dict(bob=1), dict(open_=5)], walk=[dict(step=s, bob=i % 2, hx=14 + i % 2 * 2, open_=10 * (i % 2)) for i, s in enumerate(W4)],
    tell=[dict(hx=9, hy=33, open_=26, lean=-2, tilt=6, eye='ffb347'), dict(hx=5, hy=30, open_=48, lean=-5, tilt=8, wing=.5, eye='fff6dc', down=2), dict(hx=4, hy=29, open_=62, lean=-6, tilt=8, wing=1., eye='fff6dc', glint=True, down=3)],
    snip=[dict(hx=26, hy=23, open_=44, lean=7, step=((-14, 0), (13, 0)), tilt=2, eye='fff6dc', down=4), dict(hx=33, hy=20, open_=0, lean=11, step=((-15, 0), (17, 0)), tilt=2, eye='fff6dc', down=6)],
    stuck=[dict(hx=30, hy=18, lean=9, step=((-13, 0), (15, 0)), tilt=8, down=6), dict(hx=28, hy=20, lean=8, step=((-13, 0), (15, 0)), tilt=-6, down=6, hat=1), dict(hx=30, hy=17, lean=9, step=((-13, 0), (15, 0)), tilt=12, down=6), dict(hx=27, hy=21, lean=8, step=((-13, 0), (15, 0)), tilt=-10, down=6, hat=2)])

# ---- SPITTER ----
PW, PH, PX, PY = 56, 48, 24, 43
def spitter(full=0., mouth=0., squash=0., eye='ff6a3a', glint=False, up=0.):
    w.size(PW, PH); p = Pic(); xx, yy = w.xx, w.yy; x, y = PX, PY
    for s, c in ((-1, '2f4a34'), (1, '3f6142')): [p.poly(curve([(x + s * 3, y), (x + s * (11 + i * 4), y - 9 + i * 4), (x + s * (17 + i * 3), y - 12 + i * 6), (x + s * (10 + i * 3), y)]).tolist(), c) for i in (0, 1)]
    rx, ry = 11.5 + 2 * squash + full * 2, 13 - 3 * squash + full * 1.5; cy = y - ry + 1; b = np.hypot((xx - x) / rx, (yy - cy) / ry) < 1; p.put(b, M); p.put(b & (xx < x - 4), D); p.put(b & (((yy - cy) * 1.2 + np.abs(xx - x + 2) * .7) % 6 < 1.1) & (xx < x + 6), D); p.put(edge(b, 1), L); p.put(edge(b, 1) & (xx > x), L)
    [p.line([(x - 2 + i * 2, cy - ry + 1), (x - 6 + i * 3, cy - ry - 5 - i % 2 * 2)], M, 2) for i in range(3)]
    fx, fy = x + 5, cy - 2 - up; c1 = 5 + 5.5 * full; c = np.hypot(xx - fx - 1, (yy - fy - 5) * 1.05) < c1; p.put(c, 'e8a03c' if full > .3 else 'a8763c'); p.put(c & (np.hypot(xx - fx + 1, yy - fy - 3) < c1 * .5), 'ffd884' if full > .3 else 'c79a4e'); p.put(edge(c, -1), '8f5428')
    f = np.hypot(xx - fx, (yy - fy) * 1.1) < 5.6; p.put(f, B); p.put(f & (yy > fy + 2), S); m = 3 * mouth; k = p.poly([(fx + 4, fy - 2 - m), (fx + 14, fy - 3 - m * 1.2), (fx + 14, fy - m * .8), (fx + 4, fy + 1)], STRAWD); p.poly([(fx + 4, fy + 1), (fx + 14, fy + 1 + m), (fx + 14, fy + 3 + m), (fx + 3, fy + 4)], '6d4a20'); mouth and p.poly([(fx + 5, fy), (fx + 13, fy - m * .6), (fx + 13, fy + 1 + m * .8)], '5f2632'); p.put(edge(k, 1), STRAWL)
    p.put(np.hypot(xx - fx - 1, yy - fy + 1) < 2.3, D); p.put((np.abs(xx - fx - 1) < 1.2) & (np.abs(yy - fy + 1) < 1), eye)
    if glint: gx, gy = fx + 12, fy - 8; p.put((np.abs(xx - gx) < 5) & (np.abs(yy - gy) < .7) | (np.abs(yy - gy) < 5) & (np.abs(xx - gx) < .7), 'ffffff')
    outline(p); return out(p)
SPITTER = dict(sit=[dict(), dict(squash=.15), dict(squash=.3), dict(squash=.15)], tell=[dict(full=.35, squash=.2, eye='ffb347'), dict(full=.7, up=1, eye='fff6dc'), dict(full=1., up=2, eye='fff6dc', glint=True)], spit=[dict(full=.3, mouth=1.3, squash=-.4, eye='fff6dc'), dict(mouth=.8, squash=.5)], empty=[dict(squash=.8, mouth=.3), dict(squash=.6, mouth=.5)])

# ---- GLASS MOTH ----
MW, MH, MX, MY = 48, 40, 24, 20
def moth(up=1., back=0., glint=False, crack=False, eye='ff6a3a', tilt=0.):
    w.size(MW, MH); p = Pic(); xx, yy = w.xx, w.yy; x, y = MX, MY
    for s, c, l in ((-1, 'a9c4a0', 'dcebc8'), (1, 'd6ebc4', 'ffffff')):
        big = [(x - 1, y - 2), (x + s * (9 - 14 * back * (s > 0)) - 3, y - 15 * up), (x + s * (16 - 24 * back * (s > 0)) - 2, y - 10 * up), (x + s * (11 - 18 * back * (s > 0)), y - 1)]; low = [(x - 2, y), (x + s * (9 - 15 * back * (s > 0)) - 2, y + 2), (x + s * (7 - 12 * back * (s > 0)) - 3, y + 9 * (.5 + .5 * abs(up)))]
        for q, j in ((low, 1), (big, 0)): m = p.poly(q, c); p.put(m & ((xx + yy * 1.5) % 9 < 2.4), l); [p.line([q[i], q[(i + 1) % len(q)]], '2a1a34') for i in range(len(q))]; j or p.line([q[0], ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2)], '2a1a34')
    p.line([(x - 5, y + 4 + tilt), (x + 1, y), (x + 5, y - 2 - tilt)], M, 4); p.line([(x - 5, y + 3 + tilt), (x + 4, y - 3 - tilt)], L); h = np.hypot(xx - x - 6, yy - y + 3 + tilt) < 3.4; p.put(h, B); [p.line([(x + 7, y - 5 - tilt), (x + 10 + i * 2, y - 10 - tilt + i * 2)], '2a1a34') for i in (0, 1)]; p.put((np.abs(xx - x - 7) < 1.2) & (np.abs(yy - y + 3 + tilt) < 1), eye)
    if crack: [p.line([(x + a, y + b), (x + a * 2.1 + 2, y + b * 1.7 - 2), (x + a * 2.6, y + b * 2.2)], 'ffffff') for a, b in ((-5, -5), (5, -6), (4, 4), (-4, 4))]
    if glint: gx, gy = x + 12, y - 9; p.put((np.abs(xx - gx) < 5) & (np.abs(yy - gy) < .7) | (np.abs(yy - gy) < 5) & (np.abs(xx - gx) < .7), 'ffffff')
    outline(p); return out(p)
MOTH = dict(fly=[dict(up=1.), dict(up=.35), dict(up=-.35), dict(up=.35)], tell=[dict(up=.8, back=.5, eye='ffb347'), dict(up=.7, back=1., eye='fff6dc', glint=True)], dart=[dict(up=.45, back=1., eye='fff6dc', tilt=1), dict(up=.3, back=1., eye='fff6dc', tilt=1)], crack=[dict(up=.6, crack=True, eye='fff6dc'), dict(up=.6, crack=True, glint=True, eye='fff6dc')])

os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True)
for name, moves, draw, cw, ch, px, py in (('Gardener', GARDENER, gardener, GW, GH, GX, GY), ('Spitter', SPITTER, spitter, PW, PH, PX, PY), ('GlassMoth', MOTH, moth, MW, MH, MX, MY)):
    F = [(f'{m}_{i}', draw(**k)) for m, l in moves.items() for i, k in enumerate(l)]; C = 6; sheet = np.zeros((-(-len(F) // C) * ch, C * cw, 4), 'u1')
    for i, (_, a) in enumerate(F): sheet[i // C * ch:i // C * ch + ch, i % C * cw:i % C * cw + cw] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=C, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
    o = Image.new('RGB', im.size, (127, 154, 92)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
# what the spitter spits, and what grows where it falls
w.size(11, 11); p = Pic(); p.put(np.hypot(w.xx - 5, w.yy - 5) < 4.2, 'e8a03c'); p.put(np.hypot(w.xx - 4, w.yy - 4) < 1.8, 'ffe2a0'); outline(p); Image.fromarray(out(p), 'RGBA').save(f'{ROOT}/Assets/Sprites/Pixel/Places/Glass/spat.png')
for k in range(3):
    w.size(48, 24); p = Pic(); g = (.35, .75, 1.)[k]; [(p.line(curve([(24 + a, 23), (24 + a * 1.4, 23 - h * g * .6), (24 + a * 1.9 + s * 2, 23 - h * g)]).tolist(), M, 4 if k else 3), p.line([(24 + a * 1.4, 23 - h * g * .6), (24 + a * 1.4 + s * 5, 23 - h * g * .8)], L, 2)) for a, h, s in ((-9, 14, -1), (-3, 19, 1), (4, 17, -1), (10, 12, 1))]; outline(p); Image.fromarray(out(p), 'RGBA').save(f'{ROOT}/Assets/Sprites/Pixel/Places/Glass/thorns_{k}.png')
