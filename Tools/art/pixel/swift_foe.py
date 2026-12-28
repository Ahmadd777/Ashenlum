# The Swift (Docs/regions/Swift.md): a bird that is all wing, thin as a blade, and has never stood on the ground.
#   py -3 swift_foe.py  -> Foes/Swift.png, sheets/foes/Swift.json, Temp/small_foes/Swift_look.png       SWIFT_OUT=folder draws it there instead
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic
from street_foes import ROOT
from wax_foes import disc, rim, done, bend
W, H, X, Y = 112, 92, 56, 46
INK, MID, SHEEN, PALE, EDGE, RED = '1a1628', '343052', '7078b0', 'd8d4e4', '0a0814', 'e02c34'

def wing(p, root, tip, bow, wide, c, light):
    # A sickle: broad at the root, one line at the tip, the front edge in the light.
    B = np.array(bend(root, bow, tip, 40)); T = np.gradient(B, axis=0); N = np.stack([-T[:, 1], T[:, 0]], 1) / np.maximum(np.hypot(*T.T), 1e-3)[:, None]
    s = 1 if N[8, 1] > 0 else -1; k = np.linspace(0, 1, 40); wd = wide * np.sin(np.pi * np.clip(k * .62 + .36, 0, 1)) + .6
    p.poly([tuple(q) for q in B] + [tuple(q) for q in (B + N * (s * wd)[:, None])[::-1]], c)
    for i in range(3, 36, 5): a = B[i] + N[i] * s * wd[i] * .45; b = B[i] + N[i] * s * wd[i]; p.line([tuple(a), tuple(b)], EDGE, 1)
    p.line([tuple(q) for q in B], light, 1)

def swift(far, near, turn=0., eye='ffd860', jaw=0., long=1., fork=6., stand=0., look=0., glow=False):
    w.size(W, H); p = Pic(); c, s = np.cos(turn), np.sin(turn); bx, by = X, Y
    def R(x, y): return bx + x * c + y * s, by - x * s + y * c
    f = [R(*far[0]), R(*far[1])]; n = [R(*near[0]), R(*near[1])]
    wing(p, R(3, -2), f[1], f[0], 7, MID, SHEEN)
    for d in (-1, 1): p.line([R(-7, 0), R(-15 * long, d * fork * .4), R(-25 * long, d * fork + 1)], INK if d > 0 else MID, 3)       # two long tail feathers
    p.line([R(-9, 0), R(-25 * long, fork + 1)], RED, 1)                                                                                  # one of them is red
    body = [R(-10, -1.5), R(-3, -4.6), R(6, -5), R(12, -3.4), R(12, 1.4), R(6, 3.6), R(-3, 3.2)]; p.poly(body, INK)
    p.poly([R(3, 1), R(12, -.2), R(11, 2), R(5, 3.6)], PALE); p.line([R(-6, -3.4), R(7, -4.6)], SHEEN, 1)
    hx, hy = R(12, -2.4 + look * 3); q = disc(hx, hy, 4.4, 3.9); p.put(q, INK); p.put(q & (w.yy < hy - 1.8), SHEEN)
    a, b = R(15.4, -2.4 + look * 4), R(20.5, -.6 + look * 6 - jaw * 1.5); p.line([a, b], 'b0a8c8', 1); jaw and p.line([R(15.4, 0), R(19.5, 2.4)], 'b0a8c8', 1)
    if stand:
        for z in (-2, 3): p.line([(bx + z, by + 3), (bx + z, by + 3 + 5 * stand)], 'c0a090', 1); p.line([(bx + z - 1, by + 3 + 5 * stand), (bx + z + 2, by + 3 + 5 * stand)], 'c0a090', 1)
    wing(p, R(2, -1), n[1], n[0], 9, INK, PALE if glow else SHEEN); rim(p, EDGE)
    ex, ey = R(13.4, -3.2 + look * 3); p.put(disc(ex, ey, 1.3), eye); glow and p.line([(ex - 4, ey), (ex + 4, ey)], 'ffffff', 1)
    return done(p)

UP, FLAT, DOWN, BACK, WIDE = ((-6, -20), (-22, -31)), ((-4, -11), (-30, -13)), ((-4, 12), (-20, 26)), ((-10, -7), (-39, -3)), ((2, -24), (6, -36))
def o(a, dx=3, dy=-2): return tuple((x + dx, y + dy) for x, y in a)
SWIFT = {
    'idle': [dict(near=a, far=o(a)) for a in (UP, FLAT, DOWN, FLAT)],
    'tell': [dict(near=BACK, far=o(BACK), turn=.1, eye='ffffff'), dict(near=BACK, far=o(BACK, 2, -4), turn=.16, eye='ffffff', jaw=1, glow=True)],
    'line': [dict(near=((-14, -4), (-44, 1)), far=((-14, -7), (-42, -6)), long=1.25, fork=2., jaw=1, eye='ffffff', glow=True), dict(near=((-14, -3), (-45, 3)), far=((-14, -8), (-43, -8)), long=1.3, fork=1.5, jaw=1, eye='ffffff', glow=True)],
    'turn': [dict(near=WIDE, far=((14, -14), (26, -26)), turn=.7, fork=11), dict(near=((0, -20), (-6, -36)), far=((14, -16), (24, -30)), turn=.85, fork=12)],
    'cry': [dict(near=WIDE, far=((16, -20), (30, -30)), turn=.35, jaw=2, fork=11, eye='ffffff', glow=True), dict(near=((0, -22), (2, -37)), far=((16, -22), (28, -33)), turn=.4, jaw=2, fork=12, eye='ffffff', glow=True)],
    'stagger': [dict(near=((-8, -14), (-20, -28)), far=((4, -14), (4, -30)), turn=-.9, eye='8a6a4a', fork=9), dict(near=((-10, -12), (-24, -24)), far=((4, -16), (0, -32)), turn=-1.1, eye='8a6a4a', fork=9)],
    'dead': [dict(near=((-4, -20), (-14, -34)), far=((8, -18), (10, -34)), turn=.3, stand=.7, fork=9), dict(near=((-10, -3), (-32, 4)), far=((-10, -6), (-30, -2)), turn=.12, stand=1, fork=3, look=0.), dict(near=((-10, -2), (-32, 5)), far=((-10, -5), (-30, 0)), turn=.06, stand=1, fork=3, look=1.)],
}
if __name__ == '__main__':
    F = [(f'{m}_{i}', swift(**k)) for m, l in SWIFT.items() for i, k in enumerate(l)]; N = 6; O = os.environ.get('SWIFT_OUT'); sheet = np.zeros((-(-len(F) // N) * H, N * W, 4), np.uint8)
    for i, (n, a) in enumerate(F):
        e = a[..., 3] > 0; (e[:3].any() or e[-3:].any() or e[:, :3].any() or e[:, -3:].any()) and print('   touches the edge:', n)
        sheet[i // N * H:i // N * H + H, i % N * W:i % N * W + W] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save((O or f'{ROOT}/Assets/Sprites/Pixel/Foes') + '/Swift.png')
    json.dump(dict(cw=W, ch=H, cols=N, px=X, py=Y, names=[n for n, _ in F]), open((O or f'{ROOT}/Tools/art/pixel/sheets/foes') + '/Swift.json', 'w'))
    q = Image.new('RGB', im.size, (150, 170, 200)); q.paste(im, (0, 0), im); q.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/Swift_look.png'); print('Swift', len(F), im.size)
