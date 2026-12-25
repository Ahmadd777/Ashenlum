# One still picture of a room, to see whether the plan of Docs/study/art.md E holds: ground black and quiet, air dim and smooth, bodies on it.
# The light comes from the way out, upper left. Creatures are drawn once and kept (py -3 room.py out.png; add "new" to draw them again).
import os, sys, tempfile
from bones import *
W, H = 2560, 1440
KEEP = os.path.join(tempfile.gettempdir(), 'ash_practice'); os.makedirs(KEEP, exist_ok=True)

def actor(name, fn, again=False):
    p = os.path.join(KEEP, name + '.npy')
    if again or not os.path.exists(p): np.save(p, fn())
    return np.load(p)

def scav():        # it looks the other way here, so it is drawn with the light from the other side and then turned round
    import scavenger as m; d = Clay.light.__defaults__; Clay.light.__defaults__ = ((-LIGHT[0], *LIGHT[1:]), *d[1:])
    try: return m.draw()[:, ::-1]
    finally: Clay.light.__defaults__ = d
def hero2(): import hero as m; return m.draw(2)
def ice(): import frozen as m; return m.draw()

yy, xx = np.mgrid[0:H, 0:W].astype('f4')
LAMP = (318, 800)                                  # where the light of this room stands: in the way out

def soft(mask, r): return nd.gaussian_filter(mask.astype('f4'), r)
def put(bg, m, col): return bg * (1 - m[..., None]) + (hexc(col) if isinstance(col, str) else col) * m[..., None]
def fill(poly): im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=255); return np.asarray(im) > 127
def limb(d, pts, seed, wob=.10):                  # a branch or root: (x, y, radius), knotty, never of one width
    r = rng(seed); q = np.asarray(pts, 'f4'); c, _ = even(spline(q[:, :2], 20), 2.); t = np.linspace(0, 1, len(c)); g = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; w = np.interp(t, g / g[-1], q[:, 2]); k = max(3, len(c) // 26); n = np.interp(np.arange(len(c)), np.linspace(0, len(c), k), r.normal(0, 1, k)); dx = np.interp(np.arange(len(c)), np.linspace(0, len(c), k), r.normal(0, 1, k))
    for (x, y), v, a, b in zip(c, w, n, dx): v = max(.6, v * (1 + wob * a)); d.ellipse([x - v + b * v * .3, y - v, x + v + b * v * .3, y + v], fill=255)
def branch(d, p, a, L, w, r, depth):              # the dead tree: every branch bends down at last, and more of them break off than end
    if depth == 0 or w < 1.: return
    q = [(p[0], p[1], w)]; b = np.array(p, 'f4'); n = 6; stub = r.random() < .22
    for i in range(n): a += r.normal(0, .16) + .05 * np.cos(a); b = b + turn(a, L / n * (.6 if stub else 1)); q.append((b[0], b[1], w * (1 - (.95 if stub or depth == 1 else .62) * ((i + 1) / n) ** (2.5 if stub else 1))))
    limb(d, q, int(r.integers(1e6)))
    if stub: return
    for _ in range(int(r.integers(2, 4))): t = int(r.integers(2, n + 1)); branch(d, q[t][:2], a + r.choice([-1, 1]) * r.uniform(.25, .8), L * r.uniform(.45, .8), q[t][2] * r.uniform(.5, .8), r, depth - 1)

# Rock: it breaks along flat faces. The outline is made of whole pieces, and every piece turns its own face to the light
def rock(poly, seed, cell=74, flat=None, minus=None, lie=.52):      # lie < 1: the pieces lie flat, like slabs
    m = fill(poly); ids, e, p = plates(H, W, cell / 2, seed, .07, lie); q = np.clip(p.astype(int), 0, [W - 1, H - 1]); keep = m[q[:, 1], q[:, 0]]
    if minus is not None: keep &= ~minus[q[:, 1], q[:, 0]]
    id2, e2, p2 = plates(H, W, cell / 4.6, seed + 1, .09, lie); q2 = np.clip(p2.astype(int), 0, [W - 1, H - 1]); r = rng(seed + 2); edge = soft(keep[ids], cell * .10); out = (edge[q2[:, 1], q2[:, 0]] > r.uniform(.30, .66, len(p2)))[id2]; top = None
    if flat is not None:
        top = np.interp(xx[0], [f[0] for f in flat], [f[1] for f in flat]); n = noise(1, W, 46, seed + 5, 2)[0]; top = top + np.round(n * 1.6) * 2.2 + noise(1, W, 7, seed + 6, 1)[0] * .7; inx = (xx[0] >= flat[0][0]) & (xx[0] <= flat[-1][0]); deep = 24 + 16 * noise(1, W, 60, seed + 7, 2)[0] - 22 * np.clip(1 - np.minimum(xx[0] - flat[0][0], flat[-1][0] - xx[0]) / 40, 0, 1)
        out = np.where(inx[None], (out | ((yy >= top) & (yy < top + np.maximum(6, deep)))) & (yy >= top), out & (yy >= np.where(xx[0] < flat[0][0], flat[0][1], flat[-1][1]) + 8))
    lab, n = nd.label(out); size = np.bincount(lab.ravel()); size[0] = 0; out = size[lab] > 9000                       # no crumbs in the air
    hol, k = nd.label(~out); hs = np.bincount(hol.ravel()); hs[0] = 0; out = out | ((hol > 0) & (hs[hol] < 16000)); out = soft(out, 1.7) > .5; face = r.normal(0, 1, (len(p), 2)) * .8; f2 = rng(seed + 3).normal(0, 1, (len(p2), 2)) * .34; return dict(m=out, f=face[ids] + f2[id2], e=e, e2=e2, top=top)

def paint(bg, R, lo, hi, seed, rim, reach=26, crack=.55, col=('#07080C', '#2A2D33', '#8F8B84')):      # quiet inside; only where a side looks at the lamp does it come out of the black
    m = R['m']; lx, ly = LAMP[0] - xx, LAMP[1] - yy; d = np.hypot(lx, ly) + 1; ux, uy = lx / d, ly / d; far = 1 / (1 + (d / 950) ** 2); g = soft(m, 5); gy, gx = np.gradient(g); gn = np.hypot(gx, gy) + 1e-5; out = np.clip(-(gx * ux + gy * uy) / gn, 0, 1) ** 1.3; inn = nd.distance_transform_edt(m).astype('f4')
    big = .5 + .5 * np.clip(noise(H, W, 250, seed + 9, 2) * 1.1, -1, 1); see = step(.50, .92, big) * (.25 + .75 * far) + .8 * np.exp(-inn / 34)                                         # where the stone shows its faces at all: in a third of the wall
    t = np.full((H, W), lo, 'f4') + (hi - lo) * .40 * big * (.4 + .8 * far)
    if 'f' in R: turnd = np.clip(.42 + .5 * (R['f'][..., 0] * ux + R['f'][..., 1] * uy), 0, 1); see = np.clip(see, 0, 1); t = t * lerp(1, .45 + 1.25 * turnd, see) * (1 - see * crack * np.exp(-R['e'] * 2 / 2.2) - see * crack * .35 * np.exp(-R['e2'] * 2 / 1.3))
    else: turnd = .5
    t = t + rim * out * np.exp(-inn / (reach * (.25 + 1.0 * turnd))) * far * (.25 + 1.2 * turnd); t = soft(t, 1.1); k = np.clip(t, 0, 1)[..., None]; c0, c1, c2 = (hexc(c) for c in col); l0, l1, l2 = (float(grey(c[None, None])[0, 0]) for c in (c0, c1, c2)); cc = np.where(k < l1, c0 + (c1 - c0) * np.clip((k - l0) / (l1 - l0), -.6, 1), c1 + (c2 - c1) * np.clip((k - l1) / (l2 - l1), 0, 1.4)); return put(bg, np.clip(soft(m, .75), 0, 1), np.clip(cc, 0, 1))

def worn(bg, R, x0, x1, seed):                    # the edge one can stand on: lit, broken, the same everywhere; under it a few scratches of light
    m = R['m']; run = yy - R['top'][None]; n = noise(1, W, 44, seed, 3)[0][None]; n2 = noise(H, W, 8, seed + 1, 2); gate = step(x0 - 2, x0 + 10, xx) * step(x1 + 2, x1 - 10, xx) * (run > -2) * (run < 60); wd = 1.6 + 4.4 * step(-.6, 1.2, n); e = np.clip(wd + .9 * n2 - run, 0, 1) * step(-1.2, -.5, n + .4 * n2) * m * gate; bg = put(bg, e * .96, '#8F8B84')
    q = step(.1, 1.3, noise(1, W, 4, seed + 2, 1)[0][None] + .8 * noise(1, W, 60, seed + 3, 2)[0][None]); return bg + (np.exp(-run / 9) * q * m * gate * (1 - e) * .13)[..., None] * hexc('#8F8B84') * 1.5

def cage(d, cx, y0, w, h, tilt, seed):            # an empty cage, bent open from the inside. Somebody got out, or was taken out
    r = rng(seed); ca, sa = np.cos(tilt), np.sin(tilt); Q = lambda x, y: (cx + x * ca - y * sa, y0 + x * sa + y * ca); f = lambda v: np.sin(np.clip(.10 + v * 1.55, 0, 1.57)) ** .75
    for i, u in enumerate(np.linspace(-1, 1, 8)):
        if i in (2,): continue
        u2 = u * .97; out_ = {1: -.34, 3: .30}.get(i, 0); limb(d, [(*Q(u2 * w / 2 * f(v) + out_ * w * np.sin(v * 2.7) * v, v * h * (.82 if i == 3 else 1)), 2.6) for v in np.linspace(0, 1, 9)], int(r.integers(1e5)), .25)
    for v, t in ((.34, 2.6), (.66, 2.6), (1.0, 5.)): limb(d, [(*Q(u * w / 2 * f(v), v * h + (1 - u * u) * 9), t) for u in np.linspace(-1, 1, 7)], int(r.integers(1e5)), .2)
    x, y = Q(0, 0)
    while y > 60: d.ellipse([x - 4, y - 15, x + 4, y - 1], outline=255, width=3); y -= 13; x += r.normal(0, .5)

def draw(again=False):
    bg = ash(W, H, 3, .29, .36, light=(.50, .34))
    # far: the tree, as big as a mountain, hardly more than a change in the fog
    pale = np.exp(-(((xx - 1530) / 520) ** 2 + ((yy - 560) / 420) ** 2)); bg = bg + pale[..., None] * hexc('#6B6A68') * .14; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); r = rng(23); cx = 1560
    hs = np.linspace(200, 1500, 70); wob = np.interp(hs, np.linspace(200, 1500, 12), r.normal(0, 7, 12)); half = 50 + 14 * np.clip((900 - hs) / 700, 0, 1) + 330 * np.clip((hs - 560) / 740, 0, 1) ** 3.2; lean = cx + 34 * np.sin(hs / 230); d.polygon([(float(a - b + c), float(h)) for a, b, c, h in zip(lean, half, wob, hs)] + [(float(a + b + c * .6), float(h)) for a, b, c, h in list(zip(lean, half, wob, hs))[::-1]], fill=255)
    X = lambda y: cx + 34 * np.sin(y / 230)
    for y, a, L, w in [(640, -2.62, 330, 30), (560, -.42, 350, 34), (470, -2.15, 300, 30), (420, -.95, 320, 36), (720, -.16, 250, 19), (760, -2.95, 210, 15), (360, -1.9, 260, 28)]: branch(d, (X(y), y), a, L, w, r, 5)
    t = soft(np.asarray(im, 'f4') / 255, 2.6); t = t * (1 - .16 * step(.2, 1.3, noise(H, W, 30, 8, 3, .35, 3.))); bg = bg * (1 - t[..., None] * .25); fog = np.exp(-np.clip(1120 - yy, 0, None) / 190) * .62; bg = bg * (1 - fog[..., None]) + hexc('#55575A') * fog[..., None]
    # behind the stage: the wall, with the way out on the left and the great break in the middle
    W0_ = [(-80, -80), (2640, -80), (2640, 1520), (2150, 1520), (2110, 1240), (2170, 1010), (2090, 800), (2110, 640), (1960, 500), (1900, 400), (1700, 330), (1480, 300), (1300, 340), (1190, 440), (1120, 600), (1060, 700), (1090, 860), (1050, 1010), (1110, 1200), (1080, 1520), (-80, 1520)]; hole = fill([(206, 1100), (190, 900), (232, 730), (300, 636), (376, 620), (436, 716), (458, 880), (450, 1100)]); R = rock(W0_, 31, 104, minus=hole)
    door = fill([(120, 1100), (120, 560), (520, 560), (520, 1100)]); bg = put(bg, soft(door, 2), lerp(hexc('#A19D95'), hexc('#77756F'), step(560, 1050, yy)[..., None]) * (1 - .14 * step(-.2, 1.2, noise(H, W, 150, 15, 2))[..., None])); bg = paint(bg, R, .092, .185, 32, .24, 13, .30, ('#101216', '#2C2F35', '#8F8B84'))
    # an empty cage over the gap
    im = Image.new('L', (W, H), 0); cage(ImageDraw.Draw(im), 1292, 470, 176, 236, .13, 4); bg = paint(bg, dict(m=np.asarray(im) > 127), .05, .10, 61, .30, 5, 0, ('#0C0D11', '#2A2D33', '#8F8B84'))
    # two roots of the tree that have come through the wall, in front of it and behind everything else
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); limb(d, [(2230, 120, 56), (2120, 330, 44), (2150, 560, 36), (2080, 800, 30), (2120, 1120, 24)], 3); limb(d, [(2120, 330, 26), (1960, 430, 18), (1880, 620, 11), (1900, 760, 5), (1880, 830, 1)], 5); limb(d, [(1000, 60, 36), (1090, 260, 28), (1060, 420, 19), (1130, 560, 11), (1118, 700, 5), (1140, 780, 1)], 7); m = np.asarray(im) > 127; bg = paint(bg, dict(m=m), .06, .10, 60, .18, 10, 0, ('#0C0D11', '#2A2D33', '#8F8B84'))
    # the beam: light that hangs in the dust before the way out
    v = np.clip((xx - 330) / 900, 0, 1); beam = np.exp(-((yy - (830 + 170 * v)) / (190 + 60 * v)) ** 2) * step(200, 460, xx) * (1 - v) ** 1.6; bg = bg + beam[..., None] * hexc('#8A8781') * .15; halo = np.exp(-(((xx - 326) / 250) ** 2 + ((yy - 840) / 300) ** 2)); bg = bg + halo[..., None] * hexc('#8A8781') * .055
    # near: ceiling, sides, ledge, ground. Black, and nearly nothing on it
    lt, rt = 1036, 1092; TOP = [(-80, -80), (2640, -80), (2640, 420), (2470, 360), (2320, 230), (2080, 250), (1960, 170), (1700, 150), (1480, 96), (1260, 150), (1040, 110), (880, 210), (640, 250), (520, 350), (300, 400), (130, 500), (-80, 540)]
    top, side = rock(TOP, 51, 110), rock([(2640, 200), (2470, 330), (2430, 520), (2470, 690), (2410, 850), (2470, 1110), (2640, 1200)], 61, 90)
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); r = rng(37)                                    # roots from the ceiling, thin, crooked, most of them on one side
    for x, y, L, w, b in [(600, 190, 330, 12, .5), (622, 210, 170, 5, -.3), (560, 230, 220, 4, .2), (690, 170, 120, 4, .1), (930, 90, 170, 5, -.2), (2040, 170, 330, 15, -.45), (2056, 200, 210, 6, .3), (1990, 190, 150, 4, -.2), (2290, 160, 190, 7, .25), (1710, 90, 130, 4, .2)]:
        q = [(x, y, w * 1.5)]; a = np.pi / 2 + b * .5
        for i in range(6): a += r.normal(0, .34) - (a - np.pi / 2) * .35; q.append((q[-1][0] + np.cos(a) * L / 6, q[-1][1] + np.sin(a) * L / 6, w * (1 - (i + 1) / 6) ** .8 + .7))
        limb(d, q, int(r.integers(1e5)), .16)
        for j in (2, 3, 4):
            if r.random() < .6: a2 = np.pi / 2 + r.choice([-1, 1]) * r.uniform(.4, .9); u = q[j]; limb(d, [u, (u[0] + np.cos(a2) * L * .12, u[1] + np.sin(a2) * L * .12, u[2] * .5), (u[0] + np.cos(a2) * L * .16, u[1] + L * .26, .6)], int(r.integers(1e5)))
    hang = np.asarray(im) > 127; top = {**top, 'm': top['m'] | hang, 'f': top['f'] * ~hang[..., None], 'e': np.where(hang, 99, top['e']), 'e2': np.where(hang, 99, top['e2'])}
    ledge = rock([(2030, 690), (2640, 690), (2640, 900), (2470, 880), (2330, 800), (2190, 790), (2100, 740)], 71, 56, [(2034, 706), (2110, 698), (2300, 697), (2560, 694)]); left = rock([(-80, 1030), (1090, 1030), (1076, 1120), (1010, 1220), (1050, 1360), (1000, 1520), (-80, 1520)], 81, 92, [(0, 1050), (150, 1046), (430, 1040), (700, lt), (1030, lt), (1084, 1056)]); right = rock([(1384, 1090), (2640, 1070), (2640, 1520), (1500, 1520), (1470, 1370), (1530, 1290), (1430, 1190)], 91, 92, [(1392, 1112), (1440, rt), (1820, rt + 2), (2100, rt - 4), (2559, 1082)])
    for i, (R, rm) in enumerate(((top, .16), (side, .10), (ledge, .20), (left, .12), (right, .30))): bg = paint(bg, R, .028, .088, 200 + i, rm, 20)
    for i, (R, x0, x1) in enumerate(((ledge, 2034, 2559), (left, 0, 1084), (right, 1392, 2559))): bg = worn(bg, R, x0, x1, 120 + 7 * i)
    spill = np.exp(-(((xx - 430) / 330) ** 2)) * left['m'] * np.exp(-np.clip(yy - 1040, 0, None) / 16); bg = bg + spill[..., None] * hexc('#8A8781') * .30                       # and lies on the ground before it
    # bodies
    hk, sk, ik = .315, .335, .40; hi = actor('hero2', hero2, again); si = actor('scav', scav, again); fi = actor('ice', ice, again); own = {}
    a = np.maximum(si[..., 3:4], 1e-3); si = np.dstack([np.clip(si[..., :3] / a, 0, 1) ** .68 * a, si[..., 3]])                      # what wants to hurt him is pale: its shadows are lifted, not its lights
    def body(name, im, x, y, k): z = lay(np.zeros((H, W, 3)), np.dstack([im[..., 3:4]] * 3 + [im[..., 3]]), x, y, k)[..., 0]; own[name] = z > .6; lay(bg, im, x, y, k)
    body('frozen', fi, 2110, 699 - 522 * ik, ik); body('scavenger', si, 1040 - 1500 * sk + 6, lt + 3 - 926 * sk, sk); hx, hy = 1660, rt + 3 - 712 * hk
    for q, rr, c in ((.20, 150, '#ff8a2a'), (.10, 300, '#a63a0c')): g = np.exp(-(((xx - hx - 330 * hk) ** 2 + (yy - hy - 380 * hk) ** 2) / rr ** 2)) * q; bg = 1 - (1 - bg) * (1 - g[..., None] * hexc(c) * (.25 + .75 * np.clip(grey(bg) * 3, 0, 1))[..., None])      # his fire lights the air and the edge he stands on
    body('hero', hi, hx, hy, hk)
    return np.clip(bg, 0, 1), own

def check(path, own):                             # the rules of Docs/study/art.md B that a script can count: by the tool with a box, and by the body's own outline
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import study_values as v; w = v.whole(path); print(f"screen: middle {w['mid']:.1f} (5-15)  black {w['black']:.0f}% (<60)  restless {w['busy']:.2f} (<2.5)  brightest tenth from {w['b10']:.1f}")
    l = v.light(np.asarray(Image.open(path).convert('RGB'), 'f4'))
    for k, m in own.items():
        ys, xs = np.where(m); b = (xs.min(), ys.min(), xs.max(), ys.max()); q = v.body(path, b); near = nd.binary_dilation(m, iterations=70) & ~nd.binary_dilation(m, iterations=5); i, o = l[m], l[near]
        print(f"{k:10s} BOX middle {q['body']:.1f} / ring {q['ring']:.1f}, lightest tenth {q['body90']:.1f} / {q['ring90']:.1f}, ring restless {q['noise']:.2f} | BODY middle {np.median(i):.1f} / air beside it {np.median(o):.1f} = {np.median(i) - np.median(o):+.1f}, lightest tenth {np.quantile(i, .9):.1f} / {np.quantile(o, .9):.1f} = {np.quantile(i, .9) - np.quantile(o, .9):+.1f} | box {[int(x) for x in b]}, {b[3] - b[1]} high = {100 * (b[3] - b[1]) / H:.0f}%")

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'room.png'; im, boxes = draw('new' in sys.argv); save(im, out); check(out, boxes)
