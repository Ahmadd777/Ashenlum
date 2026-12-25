# The hero in every pose of the game, in his three states. Like move.py: drawn once in layers, then bent. His neck is short and his head
# sits across it, so he is not wrapped round a line. Every dot belongs partly to body, neck and head and goes where they go.
import sys, os, numpy as np, scipy.ndimage as nd
from PIL import Image
from move import rigid, bend, over, rot, HERE
import move
TMP = os.path.join(HERE, '../../../Temp/art/hero'); W, H, GY, PX, PY = 660, 760, 712, 260, 330; K, KX = .455, .52      # 100 dots are a unit: 2.6 units high, and a little broader than drawn, because a thin black bird is lost in the game
O = lambda x, y: np.array([x + PX, y + PY], 'f8')
HUB, NK, HD, SH = O(372, 462), O(320, 372), O(302, 212), O(346, 388)
LEGS = [dict(hip=O(380, 480), heel=O(432, 592), foot=O(404, 704)), dict(hip=O(350, 476), heel=O(376, 588), foot=O(318, 706))]
s_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def layers(state):
    os.makedirs(TMP, exist_ok=True); f = os.path.join(TMP, f'layers{state}.npz')
    if not os.path.exists(f):
        import hero; np.savez_compressed(f, *[np.asarray(l, 'f4') for l in hero.draw(state, True)])
    z = np.load(f); return [np.pad(z[k], ((PY, 60), (PX, 260), (0, 0))) for k in z.files]

def skin(img, hub, tilt, a1, a2):                       # where does each dot of the new picture come from? Guess, look how wrong it is, correct
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h + 6:6, 0:w + 6:6].astype('f8'); hb = HUB + hub          # every sixth dot is enough, the rest lies between
    def go(x, y):
        hd = s_(O(0, 262)[1], O(0, 212)[1], y); nk = s_(O(0, 392)[1], O(0, 318)[1], y) * (1 - hd); bd = 1 - nk - hd; X = Y = 0
        def turn(x, y, p, a): c, s = np.cos(a), np.sin(a); return p[0] + (x - p[0]) * c - (y - p[1]) * s, p[1] + (x - p[0]) * s + (y - p[1]) * c
        for wt, chain in ((bd, ()), (nk, ((NK, a1),)), (hd, ((HD, a2), (NK, a1)))):
            x1, y1 = x, y
            for p, a in chain: x1, y1 = turn(x1, y1, p, a)
            x1, y1 = turn(x1, y1, HUB, tilt); X = X + wt * (x1 + hub[0]); Y = Y + wt * (y1 + hub[1])
        return X, Y
    d = rot((1, 0), -tilt); qx, qy = HUB[0] + (xx - hb[0]) * d[0] - (yy - hb[1]) * d[1], HUB[1] + (xx - hb[0]) * d[1] + (yy - hb[1]) * d[0]
    for _ in range(14): X, Y = go(qx, qy); ex, ey = X - xx, Y - yy; qx, qy = qx - .8 * (ex * d[0] - ey * d[1]), qy - .8 * (ex * d[1] + ey * d[0])
    big = [np.asarray(Image.fromarray(q.astype('f4')).transform((w, h), Image.Transform.AFFINE, (1 / 6, 0, .5 - .5 / 6 , 0, 1 / 6, .5 - .5 / 6), Image.Resampling.BILINEAR)) for q in (qy, qx)]
    return np.dstack([nd.map_coordinates(img[..., k], big, order=1) for k in range(4)]).astype('f4')

def leg(img, L, hip, foot, toes=0.):                    # as in move.py, but he runs: shin and toes meet in the ankle itself, or a foot that is lifted comes off
    a, b = np.hypot(*(L['heel'] - L['hip'])), np.hypot(*(L['foot'] - L['heel'])); d = foot - hip; r = min(np.hypot(*d), (a + b) * .995); u = d / np.hypot(*d); foot = hip + u * r
    c = (a * a - b * b + r * r) / (2 * r); k = np.sqrt(max(0, a * a - c * c)); heel = hip + u * c + np.array([u[1], -u[0]]) * k
    if heel[0] < (hip + u * c)[0]: heel = hip + u * c - np.array([u[1], -u[0]]) * k
    yy = np.arange(img.shape[0], dtype='f4')[:, None, None]; up = lambda y, soft: np.clip((yy - L['foot'][1] - y) / soft, 0, 1); J = L['foot'] + (0, -9) + (L['heel'] - L['foot']) * .02
    far = L['hip'] + (L['hip'] - L['heel']) * .5; ext = L['foot'] + (L['foot'] - L['heel']) * .1; e2 = foot + (foot - heel) * .1
    v = (L['foot'] - L['heel']) / b; xx = np.arange(img.shape[1], dtype='f4')[None, :, None]; off = np.abs((xx - L['heel'][0]) * v[1] - (yy - L['heel'][1]) * v[0]); bone = 1 - up(-40, 6) * np.clip((off - 8) / 4, 0, 1)      # below, only the bone: the toes belong to the foot
    shin = bend(img * (1 - up(-9, 8)) * bone, [far, L['hip'], L['heel'], L['foot'], ext], [hip + (hip - heel) * .5, hip, heel, foot, e2], 150)
    return over(shin, rigid(img * up(-22, 9), J, toes, foot + (heel - foot) / np.hypot(*(heel - foot)) * 9))

def where(p, hub, tilt, a1=None, a2=None):              # the same for one point
    p = np.array(p, 'f8')
    if a2 is not None: p = HD + rot(p - HD, a2)
    if a1 is not None: p = NK + rot(p - NK, a1)
    return HUB + hub + rot(p - HUB, tilt)

def pose(P, hub=(0, 0), tilt=0., neck=0., head=0., wing=0., wave=0., near=(0, 0), far=(0, 0), toes=(0., 0.), spread=None, tail=0.):
    ta, fa, ne, bo, wi, ru = P; hub = np.array(hub, 'f8'); T = lambda p: where(p, hub, tilt)
    out = np.zeros_like(bo)
    if spread is not None: b = rigid(wi, SH, tilt + spread + .35, T(SH) + (14, 6), wave); b[..., :3] *= .6; out = over(out, b)
    out = over(out, rigid(ta, O(440, 520), tilt + tail, T(O(440, 520)), wave * .6))
    out = over(out, leg(fa, LEGS[0], T(LEGS[0]['hip']), LEGS[0]['foot'] + np.array(far, 'f8'), toes[1])); out = over(out, leg(ne, LEGS[1], T(LEGS[1]['hip']), LEGS[1]['foot'] + np.array(near, 'f8'), toes[0]))
    out = over(out, skin(bo, hub, tilt, neck, head)); out = over(out, rigid(wi, SH, tilt + (wing if spread is None else spread), T(SH), wave))
    return over(out, skin(ru, hub, tilt, neck, head))

def run(t):
    def foot(p):
        p %= 1.
        if p < .42: q = p / .42; return (-150 + 300 * q, -4), .5 * s_(.6, 1, q)
        q = (p - .42) / .58; s = q * q * (3 - 2 * q); return (150 - 300 * s, -118 * np.sin(np.pi * q) ** .8), .75 * np.cos(np.pi * q * .9)
    (n, a), (f, b) = foot(t), foot(t + .5); w = 4 * np.pi * t
    return dict(hub=(-10, 26 + 12 * np.cos(w)), tilt=-.44, neck=.10 + .04 * np.sin(w), head=.30 - .04 * np.sin(w), wing=-.16 + .07 * np.sin(w - 1), wave=-.10 + .10 * np.sin(w - 1.8), near=n, far=f, toes=(a, b), tail=.06 * np.sin(w - 1.4))
B = lambda k: np.sin(k * np.pi / 2)
CLIPS = {
    'Idle': [dict(hub=(0, 4 + 4 * B(k)), neck=.03 * B(k - .4), head=-.03 * B(k - .7), wing=.02 * B(k - .8), wave=.03 * B(k - 1.2)) for k in range(4)],
    'Run': [run(k / 8) for k in range(8)],
    'Jump': [dict(hub=(0, -8), tilt=.06, neck=-.10, head=-.10, wing=-.30, wave=-.16 + .08 * np.sin(k * 2.1), near=(40, -62), far=(70, -34), toes=(-.75, -.9), tail=.10 + .05 * np.sin(k * 2.1 - .6)) for k in range(3)],
    'Fall': [dict(hub=(0, -6), tilt=-.20, neck=.12, head=.26, wing=-1.0 + .05 * np.sin(k * 2.1), wave=-.32 + .12 * np.sin(k * 2.1 - .5), near=(-34, -58), far=(6, -78), toes=(.35, .3), tail=-.2 + .06 * np.sin(k * 2.1)) for k in range(3)],
    'Attack': [dict(hub=(-34, 24), tilt=-.24, neck=.04, head=.16, wing=-.34, wave=-.16, near=(-92, 0), far=(66, 0), toes=(0, .3)), dict(hub=(-44, 30), tilt=-.30, neck=.06, head=.20, wing=-.46, wave=-.24, near=(-104, 0), far=(70, 0), toes=(0, .4)), dict(hub=(-20, 14), tilt=-.14, neck=.03, head=.10, wing=-.16, wave=-.06, near=(-70, 0), far=(48, 0), toes=(0, .2))],
    'Burst': [dict(hub=(0, 10 - 9 * k), tilt=.02 * k, neck=-.05 * k, head=-.10 * k, spread=a, wave=-.14 * k, near=(-26, 0), far=(26, 0)) for k, a in enumerate((-.35, -.80, -1.20, -1.50))]}
WIND = dict(hub=(0, 74), tilt=-.22, neck=.22, head=.34, wing=.10, near=(-22, 0), far=(20, 0))

def ember(im):                                          # Ash.shader keeps a colour only where it is full: a cream-white heart of a fire comes out grey. So the hottest is a full yellow
    a = np.maximum(im[..., 3:], 1e-3); c = im[..., :3] / a; r, g, b = c[..., 0], c[..., 1], c[..., 2]; k = s_(.30, .55, r) * s_(.08, .20, (r - b) / np.maximum(r, 1e-3))
    c = np.dstack([r, g + (np.minimum(g, .77 * r) - g) * k, b + (np.minimum(b, .15 * r) - b) * k]); im[..., :3] = c * a; return im

def fire(n=8, w=200, h=260, foot=28):                   # the flame he carries, for the game's Resources/Player/Fire: n pictures that go round, no outline, torn open at the top
    r = np.random.default_rng(11); soft = lambda sy, sx: (lambda q: q / q.std())(nd.gaussian_filter(r.standard_normal((128, 128)), (sy, sx), mode='wrap'))      # goes round without a seam
    big, small = soft(13, 9), soft(6, 3.6); yy, xx = np.mgrid[0:h * 2, 0:w * 2].astype('f4') / 2; v = (h - foot - yy) / (h - foot - 14); u = (xx - w / 2) / (w * .27); out = []
    at = lambda q, x, y: nd.map_coordinates(q, [y % 128, x % 128], order=1, mode='grid-wrap')
    for i in range(n):
        p = i / n * 128; sway = .34 * np.sin(2 * np.pi * (v * .9 - i / n)) * np.clip(v, 0, 1) ** 1.3; x = u - sway + .20 * at(big, xx * .5, v * 128 - p) * np.clip(v + .1, 0, 1)
        half = np.where(v < .20, np.sqrt(np.clip(1 - ((.20 - v) / .32) ** 2, 0, 1)), np.clip(1 - (v - .20) / .86, 0, 1) ** .75)
        d = half - np.abs(x) + (.20 * at(big, xx * .6 + 40, v * 128 - p) + .24 * at(small, xx * .62, v * 128 - p)) * np.clip(v * 2.2, 0, 1) - .30 * np.clip(v - .25, 0, 1)
        d = np.where(v < -.12, -1, d); al = s_(0, .07, d); t = np.clip(d * 1.25 * (1.15 - .55 * np.clip(v, 0, 1)) + .05 * at(small, xx * 2, v * 128 - p), 0, 1); lev = np.array([.02, .20, .42, .66, .92]); q = np.full_like(t, lev[0])
        for a, b in zip(lev[:-1], lev[1:]): q += (b - a) * s_((a + b) / 2 - .05, (a + b) / 2 + .05, t)
        t = .35 * t + .65 * q; col = np.dstack([np.interp(t, [0, .2, .45, .7, 1], c) for c in ([.36, .66, .93, 1., 1.], [.07, .19, .40, .60, .77], [.03, .03, .04, .07, .15])]); a = al * (1 - .25 * s_(.75, 1.05, v))
        im = np.dstack([col * a[..., None], a]).astype('f4'); im = np.dstack([np.asarray(Image.fromarray(im[..., k]).resize((w, h), Image.LANCZOS)) for k in range(4)]); im = np.clip(im, 0, 1)
        out.append(Image.fromarray((np.dstack([np.clip(im[..., :3] / np.maximum(im[..., 3:], 1e-3), 0, 1), im[..., 3]]) * 255).astype('u1'), 'RGBA'))
    return out

def edge(im):                                           # the light behind him catches whatever looks up or back: a black bird has to be seen before a dark wall too
    a = im[..., 3]; b = nd.gaussian_filter(a, 1.4); gx, gy = nd.sobel(b, 1), nd.sobel(b, 0); n = np.hypot(gx, gy) + 1e-6; up = np.clip((gy * .86 + gx * -.5) / n, 0, 1); k = np.clip(n * .55, 0, 1) * up * np.clip(a * 1.5 - .2, 0, 1) * .95
    im[..., :3] = im[..., :3] * (1 - k[..., None]) + np.array([.66, .60, .53]) * k[..., None] * a[..., None]; return im

def lamp(im, at, power):                                # the flame on his head is a lamp: it lies on head, neck and back, strongest on what looks up to it
    a = im[..., 3]; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype('f4'); dx, dy = at[0] - xx, at[1] - yy; d = np.hypot(dx, dy) + 1e-3
    g = im[..., :3].mean(-1); z = nd.gaussian_filter(nd.distance_transform_edt(a > .5), 2.5) + 26 * nd.gaussian_filter(g, .7); nx, ny = -nd.sobel(z, 1) / 8, -nd.sobel(z, 0) / 8; face = np.clip((nx * dx + ny * dy) / d / np.sqrt(nx * nx + ny * ny + .35), 0, 1)
    k = power * np.exp(-(d / 105) ** 1.6) * (.10 + .90 * face) * a; im[..., :3] = np.clip(im[..., :3] + k[..., None] * np.array([1., .50, .17]), 0, 1); return im

def frame(P, p, wide=384, power=.85):                   # looking to the right, his feet 1.18 units under the middle
    a = np.clip(pose(P, **p), 0, 1); im = [Image.fromarray(a[..., k]).resize((int(a.shape[1] * KX), int(a.shape[0] * K)), Image.LANCZOS) for k in range(4)]; a = np.dstack([np.asarray(i) for i in im])[:, ::-1]
    cx, cy = a.shape[1] - (348 + PX) * KX, (GY + PY) * K - 118; x0, y0 = int(round(cx - wide / 2)), int(round(cy - 160)); a = np.pad(a, ((200, 200), (200, 200), (0, 0)))[y0 + 200:y0 + 520, x0 + 200:x0 + 200 + wide]
    lab, n = nd.label(a[..., 3] > .06); big = nd.sum(a[..., 3], lab, range(n + 1)) > 60; big[0] = True; a = a * big[lab][..., None]      # no crumbs beside him
    c = place(O(300, 128), p); a = edge(ember(np.clip(a.copy(), 0, 1))); a = lamp(a, (wide / 2 + c[0] * 100, 160 - c[1] * 100), power); return Image.fromarray((np.dstack([np.clip(a[..., :3] / np.maximum(a[..., 3:], 1e-3), 0, 1), a[..., 3]]) * 255).astype('u1'), 'RGBA')

def place(q, p):                                        # where a dot of the drawing is in the game, in units from his middle, looking right
    q = where(q, np.array(p.get('hub', (0, 0)), 'f8'), p.get('tilt', 0), p.get('neck', 0), p.get('head', 0)); return round(float((348 + PX - q[0]) * KX / 100), 2), round(float((GY + PY - q[1]) * K / 100 - 1.18), 2)

def make(state):
    P = layers(state); out = os.path.join(TMP, str(state)); os.makedirs(out, exist_ok=True); done = []
    for n, c in CLIPS.items():
        for i, p in enumerate(c): f = os.path.join(out, f'{n}_{i}.png'); frame(P, p, 512 if n == 'Burst' else 384, (.75, .8, .5)[state - 1]).save(f); done.append(f)
    f = os.path.join(out, 'wind-up_0.png'); frame(P, WIND, 384, (.75, .8, .5)[state - 1]).save(f); return done + [f]

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor as Ex
    with Ex(3) as ex: all_ = list(ex.map(make, (1, 2, 3)))
    for n, c in CLIPS.items(): print(n, 'crown', np.round(np.mean([place(O(306, 166), p) for p in c], 0), 2), 'shoulder', np.round(np.mean([place(O(330, 400), {k: v for k, v in p.items() if k in ('hub', 'tilt')}) for p in c], 0), 2))
    for i, f in enumerate(fire()): f.save(os.path.join(TMP, f'fire{i}.png'))
    with open(os.path.join(HERE, '../../../Assets/Resources/Player/Crown.txt'), 'w', newline='\n') as f:        # where the flame stands in every picture
        for n, c in list(CLIPS.items()) + [('wind-up', [WIND])]:
            for i, p in enumerate(c): f.write('%s_%d %.2f %.2f\n' % (n, i, *place(O(310, 178), p)))
    pick = ['Idle_0', 'Run_0', 'Run_2', 'Run_4', 'Run_6', 'Jump_0', 'Fall_0', 'Attack_1', 'wind-up_0', 'Burst_3']; sh = Image.new('RGB', (384 * 9 + 512, 320 * 3), (84, 84, 88))
    for r in range(3):
        x = 0
        for n in pick: im = Image.open(os.path.join(TMP, str(r + 1), n + '.png')); sh.paste(im, (x, r * 320), im); x += im.width
    sh.save(os.path.join(TMP, 'sheet.png')); print(sh.size)
