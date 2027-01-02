# The great bird that lay down and was never woken (x 147), and how it wakes. Its first picture is the one in the game, dot for dot; the same shapes as `sleeper` in Tools/art/pixel/things.py, with strings to pull.
#   python3 sleeper_flow.py        -> people/SleepingBird.png, .json, Clips_sleeper.json, the checks
#   python3 sleeper_flow.py look   -> /tmp/t/sb.png
import sys, os, json; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..')); sys.path[:0] = [HERE, f'{ROOT}/Tools/art/pixel']
import numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd
real = os.makedirs; os.makedirs = lambda *a, **k: None; import puppet as P, sleeper_keys as SK; os.makedirs = real
W, H0, TOP = 105, 65, 17; H = H0 + TOP; N = P.N; S = P.S; SRC = Image.open(f'{HERE}/src/EmberfallScenery.png').convert('RGBA'); OLD = np.array(SRC.crop((50, SRC.height - 31 - 65, 155, SRC.height - 31)))
C = lambda s: np.array([[int(q[i:i + 2], 16) for i in (0, 2, 4)] for q in s.split()], 'u1')
WARM = dict(wing=C('241a20 40262a 6e3b30 a15f3c b97a46 cf9452'), body=C('241a20 3a2a2e 634a44 957458 c8a77c ecd8ae'), neck=C('2a2026 4c3a3c 83695c b59a7c dcc6a0 f8ecd0'), crest=C('4a1c1c 7a2a20 b04426 dc6c2c f39c40 ffd070'), bone=C('2a1c1a 5a3a22 92602c c98a3a eeb852 ffe49a'))
# rows of feathers across the wing, tail first so that the next row lies on it: (tip, which way it points, width, length). They come with the colour: stone has none
ROWS = [[((17, 47.6), 140), ((20, 52.6), 150), ((26, 56.6), 165)], [((32, 36.8), 155), ((32.6, 42.6), 152), ((36, 48.4), 156), ((42, 53.4), 165), ((49, 57.4), 175)], [((48, 31.2), 172), ((47.6, 36.8), 162), ((50, 42.6), 158), ((55, 48.), 162), ((61, 52.6), 170)]]
def feathers(L):                                            # 0 nothing, 1 the flat of a feather, 2 the shadow under its tip, 3 the pale flat edge of the tip
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for row in ROWS:
        for (x, y), a in row[::-1]:
            a = np.deg2rad(a); ux, uy = np.cos(a), np.sin(a); x, y = L((x, y), float(np.clip((74 - x) / 62, .1, 1))); f = lambda o, l, w: [(round(x + o * ux + b * ux - c * uy), round(y + o * uy + b * uy + c * ux)) for b, c in ((-l, -w), (-3, -w), (-.8, -w * .62), (0, 0), (-.8, w * .62), (-3, w), (-l, w))]
            d.polygon(f(1, 9, 3.4), fill=2); d.polygon(f(0, 9, 3.4), fill=3); d.polygon(f(-2, 7, 3.), fill=1)
    q = np.array(im)
    for v in (2, 3, 1, 2, 3):                               # single dots left over between two feathers take what lies round them
        lab, n = nd.label(q == v, np.ones((3, 3))); z = np.bincount(lab.ravel())
        for y, x in np.argwhere((lab > 0) & (z[lab] < 4)): b = np.bincount(q[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].ravel(), minlength=4); b[v] = 0; q[y, x] = b.argmax()
    return q
EDGE = C('f0903c ffc860 fff0b8'); EYE, PUP = C('ffb83c')[0], C('1a1418')[0]
SLEEP = [(76, 50), (88, 47), (95, 38), (93, 26), (84, 19), (74, 19), (66, 24)]; BREATH = [(76, 49), (88, 45), (96, 35), (93, 22.6), (84, 15.6), (74, 16), (66, 21)]
MID = [(76, 49), (88, 44), (92, 32), (88, 19), (79, 9), (70, 5), (62, 7)]; UP = [(76, 49), (86, 43), (88, 31), (83, 20), (76, 10), (72, .5), (67, -7)]; EAST = [(76, 49), (86, 43), (88, 31), (84, 20), (78, 10), (76, .5), (79, -7)]
def bird(neck=SLEEP, ang=0., d=1, breath=0., wing=0., crest=0., eye='shut', col=0., glow=0., gape=0., plain=False):       # ang: turns the head (beak up is plus); d: -1 looks the other way; wing: lifts off the floor; col: how far the colour has run, 0..1; glow: how bright its edge
    D = P.Dots(W, H); y = lambda p: (p[0], p[1] + TOP); tag = {}
    def part(k, f): a = D.n; f(); [tag.__setitem__(i, k) for i in range(a + 1, D.n + 1)]
    up = lambda p, k=1.: (p[0], p[1] + TOP - breath * k)
    part('floor', lambda: D.flat([y(q) for q in ((0, 62), (20, 56), (60, 54), (96, 58), (104, 65), (0, 65))], 'ash', 3, amb=.02, add=-.2))
    part('body', lambda: D.bone(up((38, 50), .4), up((66, 46), .6), 13 + breath * .3, 17 + breath * .5, 'ash', amb=.12))
    L = lambda p, k: (p[0] - wing * .25 * k, p[1] + TOP - breath * (1. if p[1] < 50 else .3) - wing * k)
    part('wing', lambda: D.flat([L(*q) for q in (((70, 34), .2), ((52, 31), .5), ((30, 38), .8), ((8, 55), 1), ((2, 62), 1), ((22, 58), .7), ((44, 60), .4), ((66, 58), .1), ((76, 48), 0))], 'ash', 8, amb=.14))
    plain or [D.crease([L((66 - i * 9, 36 + i * 3), .4), L((56 - i * 11, 46 + i * 2.6), .5), L((34 - i * 9, 57 + i), .7)], .8, -.28) for i in range(4)]; plain or [D.crease([L((60 - i * 8, 33 + i * 3.4), .5), L((48 - i * 9, 40 + i * 3.6), .6)], .7, .16) for i in range(4)]
    n = [y(q) for q in neck]; hx, hy = n[-1]; a = np.deg2rad(ang); co, si = np.cos(a), np.sin(a)
    t = lambda p: (hx + d * (co * (p[0] - 66) - si * (p[1] - 24)), hy + si * (p[0] - 66) + co * (p[1] - 24))      # the head as it lies on its back, hung on the end of the neck
    part('neck', lambda: D.tube(n, [6.4 - i * .5 for i in range(7)], 'ash', amb=.14)); part('head', lambda: D.bone(t((66, 24)), t((61, 26)), 5, 4, 'ash', amb=.16))
    if gape: part('bone', lambda: D.flat([t(q) for q in ((61, 29), (52, 34 + gape * 4), (50, 37 + gape * 5), (57, 34 + gape * 2), (62, 31))], 'bone', 1.2, amb=-.1, add=-.25))
    part('bone', lambda: D.flat([t(q) for q in ((60, 24), (50, 30), (46, 35), (54, 33), (62, 30))], 'bone', 1.6, amb=.1, add=-.1))
    eye == 'shut' and D.crease([t((61, 25)), t((65, 26))], .6, -.6)
    (ux, uy), (vx, vy) = n[4], n[5]; l = np.hypot(vx - ux, vy - uy); ux, uy = (vx - ux) / l, (vy - uy) / l; nx, ny = -uy * d, ux * d; m_ = lambda p: (vx - (p[0] - 74) * ux - (p[1] - 19) * nx, vy - (p[0] - 74) * uy - (p[1] - 19) * ny)      # the crest sits on the nape and goes where the neck goes
    part('crest', lambda: [D.flat([m_((70 + i * 3 + e[0], 16 + e[1])) for e in ((0, 0), (3 + crest * (2 - i), -8 + i * 2 - crest * 3), (5, 0))], 'ash', 1, amb=.1) for i in range(3)])
    c = D.done(); im = np.zeros((H, W, 4), 'u1'); on = c >= 0; im[on, 3] = 255; key, sh = c // N, c % N
    if plain: return sh
    ash = P.KEYS.index('ash'); cold = {**{i: COLD[i] for i in range(N)}}
    for i in range(N): im[on & (key == ash) & (sh == i), :3] = COLD[i]; im[on & (key != ash) & (sh == i), :3] = P.TABLE[P.KEYS.index('bone'), i]
    if col > 0:
        part_ = D.part.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S); own = np.zeros((H, W), 'i4')
        for Y, X in zip(*np.nonzero(on)): b = np.bincount(part_[Y, X]); b[0] = 0; own[Y, X] = b.argmax()
        q = feathers(L); sh = bird(neck, ang, d, breath, wing, crest, eye, col, glow, gape, True); wing_ = next(i for i, k in tag.items() if k == 'wing'); out = (q > 0) & ~on & (np.arange(H)[:, None] < TOP + 54) & nd.binary_dilation(own == wing_, np.ones((3, 3)), 1); own[out] = wing_; sh[out] = 4; m = own == wing_; sh[m & (q == 2)] -= 1; sh[m & (q == 3)] += 1; sh = np.clip(sh, 0, 5)
        yy, xx = np.mgrid[0:H, 0:W]; rag = np.array([0, 3, 1, 4, 2, 5, 1, 3, 0, 4, 2])[((yy + TOP) // 3 + xx // 9) % 11] * .011; way = np.full((H, W), 9.)
        q = np.array(n); seg = np.argmin(np.stack([np.hypot(xx - u, yy - v) for u, v in [n[i] * np.array(1 - k) + n[i + 1] * np.array(k) if 0 else (n[i][0] * (1 - k) + n[i + 1][0] * k, n[i][1] * (1 - k) + n[i + 1][1] * k) for i in range(6) for k in (0, .25, .5, .75)]]), 0) / 23.
        for i, k in tag.items():
            m = own == i; way[m] = {'floor': 9., 'wing': 0, 'body': 0, 'neck': 0, 'head': .93, 'bone': .97, 'crest': .9}[k]
            if k in ('wing', 'body'): way[m] = np.clip((xx[m] - (yy[m] - TOP - 48) * .7) / 80., 0, 1) * .55
            if k == 'neck': way[m] = .5 + seg[m] * .42
            if k != 'floor':
                w = m & (way + rag < col * 1.05); im[w, :3] = WARM['neck' if k == 'head' else k][sh[w]]; im[w, 3] = 255
                e = m & ~w & (way + rag < col * 1.05 + .03 * (glow > 0)) | w & (way + rag > col * 1.05 - .03 * glow) & (col < 1); e &= im[..., 3] > 0; lab, _ = nd.label(e, np.ones((3, 3))); e &= np.bincount(lab.ravel())[lab] > 2; im[e, :3] = EDGE[np.clip(sh[e] // 2, 0, 2)]
    if eye != 'shut':
        ex, ey = t((62.4, 24.6)); X, Y = int(round(ex)), int(round(ey)); im[Y - 1:Y + 2, X - 1:X + 2, :3] = PUP; im[Y - 1:Y + 1, X - 1 if d > 0 else X:X + 1 if d > 0 else X + 2, :3] = EYE if eye == 'open' else C('fff0b8')[0]; im[Y, X, :3] = PUP if eye == 'open' else EYE
    return im
COLD = C('1a171d 2e2a30 48424a 6a6262 938981 bfb5a3')
def L(a, b, t): return [L(x, y, t) for x, y in zip(a, b)] if isinstance(a, (list, tuple)) else a + (b - a) * t if isinstance(a, (int, float)) and isinstance(b, (int, float)) else (a if t < .5 else b)
E = dict(go=lambda t: t * t * (3 - 2 * t), out=lambda t: 1 - (1 - t) ** 2, in_=lambda t: t * t)
class Film:
    def __init__(s, **p): s.p, s.fr, s.ev = dict(neck=SLEEP, ang=0., d=1, breath=0., wing=0., crest=0., eye='shut', col=0., glow=0., gape=0.), [], []; s.p.update(p)
    def t(s): return sum(m for _, m in s.fr)
    def hold(s, ms, **k): s.p.update(k); s.fr.append((dict(s.p), ms)); return s
    def to(s, n, ms, ease='go', **k): a = dict(s.p); b = {**a, **k}; [s.fr.append(({q: L(a[q], b[q], E[ease](i / n)) if i < n else b[q] for q in b}, ms)) for i in range(1, n + 1)]; s.p = b; return s
    def on(s, sound, note=''): s.ev.append(dict(ms=s.t(), frame=len(s.fr), sound=sound, note=note)); return s
def scene():
    # asleep it is stone: not one dot moves. So its first breath is the event
    a = Film(col=0.).on('BirdGive', 'a breath out, sparks cross from him to the bird; the music steps back 9 dB until 2.2').hold(420).hold(90, col=.02, glow=1.).hold(90, col=.06).on('BirdFeathers', 'feathers like dry leaves, then one very deep breath in')
    a.to(8, 60, 'go', neck=BREATH, breath=2.4, col=.62, glow=1.).to(5, 64, 'go', neck=L(SLEEP, BREATH, .35), breath=.8, col=1.).on('', 'from here to 2.2 nothing but the wind')
    a.hold(150, glow=0.).hold(90, eye='open').to(3, 60, 'in_', neck=L(BREATH, MID, .55), ang=14., crest=.3, breath=1.).to(4, 60, 'out', neck=UP, ang=-6., crest=.6, breath=1.2); a.hold(0) if 0 else a.to(1, 80, ang=-16., breath=.6)        # up, and down to him
    a.hold(2200 - a.t(), crest=.2).on('FlameCatch', 'his flame jumps to its bigger size, his blade turns orange').hold(90, eye='lit', ang=-10., crest=1.).hold(100, crest=.8).hold(120, crest=.4).to(2, 130, eye='open', ang=-16., crest=.2, breath=0.).hold(3000 - a.t() - 180).hold(90, eye='shut').hold(90, wing=-1., breath=1.).on('BirdSparks', 'twenty sparks jump out from under the wing')
    for w, b in ((7., 1.6), (2., 1.), (8., 1.6), (3., 1.), (6., 1.2), (1.5, .6), (3.5, .6)): a.hold(70, wing=w, breath=b, crest=1. if w > 5 else .6, eye='open' if w < 7 else 'shut')
    a.to(3, 80, 'out', wing=0., breath=0., crest=.2, eye='open'); a.hold(4000 - a.t())
    b = Film(neck=UP, ang=-16., crest=.2, eye='open', col=1.)
    def breathe(f, n0, hold, k=1.): f.to(4, 150, 'go', breath=1.6 * k, neck=[(x, y - 1.2 * k * i / 6) for i, (x, y) in enumerate(n0)]).hold(260).to(5, 170, 'go', breath=0., neck=n0).hold(hold)
    breathe(b, UP, 900); b.hold(90, eye='shut').hold(500, eye='open'); breathe(b, UP, 500, .8)
    b.on('', 'it looks to the roots, x 164: that is where he must go').to(2, 70, ang=4., neck=L(UP, EAST, .4), crest=.5).hold(70, d=-1, neck=L(UP, EAST, .7)).to(2, 70, neck=EAST, ang=-12.).hold(700); breathe(b, EAST, 500, .8); b.hold(90, eye='shut').hold(600, eye='open').to(2, 70, ang=4., neck=L(EAST, UP, .4)).hold(70, d=1, neck=L(EAST, UP, .7)).to(2, 70, neck=UP, ang=-16., crest=.2).hold(1300).hold(80, eye='shut').hold(110, eye='open').hold(80, eye='shut').hold(900, eye='open')
    return dict(sleep=(Film().hold(1000), True), wake=(a, False), awake=(b, True))
DIMA = '/mnt/project-files/studio-art/sleeper'               # <- the one line: where ديما's sheet lies (SleepingBird.png + .json). Every picture in it replaces mine of that name; sleep_0..7 and twitch_0..2 come from her. When it is away, the copy in src/dima is taken
BREATH_AT = (4, 5, 6, 7, 0, 1, 2, 3); BREATH_MS = (380, 430, 450, 440, 800, 500, 550, 850)      # her sleep_4..7 breathe out (the puff): 1.7. sleep_0 lies still .8, sleep_1..3 in 1.6, held .3. 4.4 s, begins with the breath out
TWITCH_MS = (90, 210, 150)
def hers():
    import shutil; loc = f'{HERE}/src/dima/SleepingBird'; f = f'{DIMA}/SleepingBird'
    if os.path.exists(f + '.json'): os.makedirs(f'{HERE}/src/dima', exist_ok=True); [shutil.copyfile(f + e, loc + e) for e in ('.png', '.json')]; [shutil.copyfile(f'{DIMA}/{e}', f'{HERE}/src/dima/{e}') for e in ('keys.png', 'keys.json', 'palette.json') if os.path.exists(f'{DIMA}/{e}')]
    j = json.load(open(loc + '.json')); im = np.array(Image.open(loc + '.png').convert('RGBA')); assert (j['cw'], j['ch']) == (W, H), 'her cells are not ours'; im[im[..., 3] == 0] = 0; return {n: im[i // j['cols'] * H:i // j['cols'] * H + H, i % j['cols'] * W:i % j['cols'] * W + W].copy() for i, n in enumerate(j['names'])}
GOLD = {c.tobytes() for v in WARM.values() for c in v} | {c.tobytes() for c in EDGE}
KY = SK.Keys(DIMA if os.path.exists(DIMA + '/keys.json') else f'{HERE}/src/dima')
def onhers(a, base):                                        # behind the colour mine, before it hers: the nearest dot of mine that is not the slab says which
    warm = np.array([[x.tobytes() in GOLD for x in r] for r in a[..., :3]]) & (a[..., 3] > 0); slab = np.argwhere(KY.k['key_listen'][..., 3] > 0); yy, xx = np.mgrid[0:H, 0:W]; body = (a[..., 3] > 0) & ~((yy > TOP + 50) & ~warm); idx = nd.distance_transform_edt(~body, return_distances=False, return_indices=True); near = warm[idx[0], idx[1]]; fx = np.where(warm & (xx < 84), xx, -1).max(1); last = max([fx[r] for r in range(TOP + 40, H) if fx[r] >= 0] or [-1]); f_ = np.array([fx[r] if fx[r] >= 0 else last for r in range(H)]); near = np.where((xx < 84) & ~warm & (yy > TOP + 50), xx <= f_[:, None], near); xt = np.where(warm & (xx < 78) & (yy < TOP + 42), xx, -1).max(); near |= (a[..., 3] == 0) & (yy < TOP + 40) & (xx <= xt + 1) & (xx < 79); o = np.where((near | warm)[..., None], a, base)
    lab, n = nd.label(o[..., 3] > 0, np.ones((3, 3))); z = np.bincount(lab.ravel()); z[0] = 99; o[z[lab] < 12] = 0; o[o[..., 3] == 0] = 0; return o
TURN = [(76, 49), (88, 45), (92, 34), (90, 23), (84, 13), (77, 6), (74, 1)]; HEARD = [(x, y - TOP) for x, y in [(76, 66), (86.5, 61), (88, 52), (87, 43), (82.5, 33), (77.5, 23), (78, 10)]]; HANG = -4.
def heard():                                                # the blows on the roots reach her; he stands to her right. Only ember, eye and head wake: body and neck stay asleep, the colour is for the kneel
    k = KY; e, h, l, i_ = (k.k[n] for n in ('key_eye', 'key_half', 'key_listen', 'key_listen_in')); m = SK.mix; E_, H_, L_ = SK.EYE, SK.HALF, SK.LISTEN
    stir = [(e, 110), (SK.ember(e, 1), 50), (k.put(SK.dim(k.half, .35), m(E_, H_, .36), 'L', 16), 40), (k.put(SK.dim(k.half, .7), m(E_, H_, .72), 'L', 6), 40), (h, 70), (k.put(k.half, m(H_, L_, .3), 'L', -4, .92), 40), (k.put(k.body, m(H_, L_, .56), 'L', -10, .66), 35), (k.put(k.body, m(H_, L_, .8), 'R', -6, .68), 35), (k.put(k.body_in, L_, 'R', -6, up=-3), 60), (k.put(k.body_in, L_, 'R', -3, up=-1), 60), (l, 110), (SK.ember(l, 1), 60), (i_, 90)]
    low = k.put(k.body, L_, 'R', 5); again = [(SK.ember(k.put(k.body_in, L_, 'R', -8, up=-4), 1), 60), (k.put(k.body_in, L_, 'R', -5, up=-2), 90), (SK.ember(l, 1), 110), (l, 110), (SK.ember(l, 1), 60), (i_, 70)]
    listen = [(i_, 420), (SK.ember(i_, -1), 430), (SK.ember(l, 1), 450), (l, 650), (SK.lid(l), 90), (l, 160), (low, 300), (l, 500), (SK.ember(l, 1), 400), (SK.ember(i_, -1), 400), (i_, 600)]
    return dict(stir=(stir, False, [(0, 'SleeperStir', 'the eye opens')]), stir_again=(again, False, [(0, 'SleeperStir', 'softer: she has heard it already')]), listen=(listen, True, [(0, 'SleeperBreath', 'out 1.7, still .8, in 1.6, held .3: the clock of her sleep')]))
def wakes():                                                # the same 4.0 s from either start, and to either side. The left side from the sleep is the old `wake`, untouched
    base = dict(neck=HEARD, ang=HANG, d=-1, crest=.3, eye='open'); out = {}
    for name, was, right in (('wake_right', 0, 1), ('wake_heard', 1, 0), ('wake_heard_right', 1, 1)):
        a = Film(**(base if was else {})).on('BirdGive', 'a breath out, sparks cross from him to the bird; the music steps back 9 dB until 2.2'); END, TW = (EAST, -12.) if right else (UP, -16.)
        if was:
            a.hold(420, breath=1.2).hold(90, col=.02, glow=1., breath=0.).hold(90, col=.06).on('BirdFeathers', 'feathers like dry leaves, then one very deep breath in')
            a.to(8, 60, 'go', neck=[(x, y - 1.6 * i / 6) for i, (x, y) in enumerate(HEARD)], breath=2.4, col=.62).to(5, 64, 'go', neck=HEARD, breath=.8, col=1.).on('', 'from here to 2.2 nothing but the wind').hold(120, glow=0., crest=.3).hold(70, eye='shut').hold(70, eye='open')
            if right: a.to(5, 64, 'out', neck=[(x, y - 2. * i / 6) for i, (x, y) in enumerate(EAST)], ang=-4., crest=.6, breath=1.2).to(2, 80, neck=EAST, ang=TW, breath=.6)
            else: a.to(2, 60, 'in_', neck=L(HEARD, TURN, .5), ang=4., crest=.5).hold(60, d=1, neck=L(HEARD, UP, .6), ang=8.).to(3, 60, 'out', neck=UP, ang=-6., crest=.6, breath=1.2).to(2, 80, ang=TW, breath=.6)
        else:
            a.hold(420).hold(90, col=.02, glow=1.).hold(90, col=.06).on('BirdFeathers', 'feathers like dry leaves, then one very deep breath in').to(8, 60, 'go', neck=BREATH, breath=2.4, col=.62).to(5, 64, 'go', neck=L(SLEEP, BREATH, .35), breath=.8, col=1.).on('', 'from here to 2.2 nothing but the wind')
            a.hold(120, glow=0.).hold(80, eye='open').to(3, 60, 'in_', neck=L(BREATH, MID, .55), ang=14., crest=.3, breath=1.).to(2, 60, 'out', neck=TURN, ang=4., crest=.6).hold(60, d=-1, neck=L(TURN, EAST, .6), ang=6.).hold(60, neck=EAST, ang=-5., breath=1.2).hold(70, ang=TW, breath=.6)
        a.hold(2200 - a.t(), crest=.2).on('FlameCatch', 'his flame jumps to its bigger size, his blade turns orange').hold(90, eye='lit', ang=TW + 6, crest=1.).hold(100, crest=.8).hold(120, crest=.4).to(2, 130, eye='open', ang=TW, crest=.2 if not right else .5, breath=0.).hold(3000 - a.t() - 180).hold(90, eye='shut').hold(90, wing=-1., breath=1.).on('BirdSparks', 'twenty sparks jump out from under the wing')
        for w, b in ((7., 1.6), (2., 1.), (8., 1.6), (3., 1.), (6., 1.2), (1.5, .6), (3.5, .6)): a.hold(70, wing=w, breath=b, crest=1. if w > 5 else .6, eye='open' if w < 7 else 'shut')
        a.to(3, 80, 'out', wing=0., breath=0., crest=.5 if right else .2, eye='open').hold(4000 - a.t()); out[name] = (a, False)
    return out
def one(p): a = bird(**p); a[a[..., 3] == 0] = 0; return a
def put_out(save=True):
    first = bird()[TOP:]; old = OLD.copy(); old[old[..., 3] == 0] = 0; first[first[..., 3] == 0] = 0; print('my shapes at rest against the picture in the game, dots that differ:', int((first != old).any(2).sum()))
    full = np.zeros((H, W, 4), 'u1'); full[TOP:] = old; names, pics, seen, book = ['sleeper'], [full], {full.tobytes(): 'sleeper'}, []
    D_ = hers(); print('from ديما:', len(D_), 'pictures')
    import multiprocessing as mp; ALL = {**scene(), **wakes()}; todo = {json.dumps(p): p for f, _ in ALL.values() for p, ms in f.fr if ms > 0}
    with mp.get_context('fork').Pool(4) as pool: made = dict(zip(todo, pool.map(one, todo.values(), 4)))
    for cl, (f, loop) in ALL.items():
        if cl == 'wake_right':
            for c2, (L_, loop2, ev) in heard().items():
                fr = []
                for k, (a, ms) in enumerate(L_):
                    a = a.copy(); a[a[..., 3] == 0] = 0; b = a.tobytes()
                    if b not in seen: seen[b] = f'{c2}_{k}'; names.append(f'{c2}_{k}'); pics.append(a)
                    fr.append((seen[b], ms))
                book.append(dict(sheet='SleepingBird', clip='SleepingBird/' + c2, loop=loop2, ms=sum(m for _, m in fr), frames=[n for n, _ in fr], time=[m for _, m in fr], events=[dict(ms=m, sound=q, note=t) for m, q, t in ev]))
        fr, k = [], 0
        for p, ms in f.fr:
            if ms <= 0: continue
            a = made[json.dumps(p)]; a = onhers(a, KY.k['key_listen_in' if p['breath'] > 1. else 'key_listen']) if 'heard' in cl and p['col'] < 1 else a; b = a.tobytes()
            if b not in seen: seen[b] = f'{cl}_{k}'; names.append(f'{cl}_{k}'); pics.append(a); k += 1
            fr.append([seen[b], int(round(ms))])
        l = []; [l.append(q[:]) if not l or l[-1][0] != q[0] else l[-1].__setitem__(1, l[-1][1] + q[1]) for q in fr]
        book.append(dict(sheet='SleepingBird', clip='SleepingBird/' + cl, loop=loop, ms=sum(q[1] for q in l), frames=[q[0] for q in l], time=[q[1] for q in l], events=[dict(ms=e['ms'], sound=e['sound'], note=e['note']) for e in f.ev]))
    rows = {c['clip'].split('/')[1]: c for c in book}; pics = [D_.pop(n) if n in D_ else a for n, a in zip(names, pics)]; new = [n for n in D_ if n.startswith(('sleep_', 'twitch_'))]; print('   hers that nobody asked for:', [n for n in D_ if n not in new]); names += new; pics += [D_[n] for n in new]
    if 'sleep_7' in names: rows['sleep'].update(ms=4400, frames=[f'sleep_{i}' for i in BREATH_AT], time=list(BREATH_MS), events=[dict(ms=0, sound='SleeperBreath', note='the breath goes out')])
    if 'twitch_2' in names: book.append(dict(sheet='SleepingBird', clip='SleepingBird/twitch', loop=False, ms=sum(TWITCH_MS), frames=[f'twitch_{i}' for i in range(3)], time=list(TWITCH_MS), events=[]))
    cols = 8; o = np.zeros((-(-len(names) // cols) * H, cols * W, 4), 'u1')
    for i, a in enumerate(pics): o[i // cols * H:i // cols * H + H, i % cols * W:i % cols * W + W] = a
    Image.fromarray(o).save(f'{HERE}/SleepingBird.png', optimize=True); json.dump(dict(cw=W, ch=H, cols=cols, pivot=[.5, 0], about='pivot: middle of the lower edge, as the old sprite `sleeper`. The cell is 17 dots higher, for the neck', names=names), open(f'{HERE}/SleepingBird.json', 'w')); json.dump(dict(clips=book), open(f'{HERE}/Clips_sleeper.json', 'w'), indent=0)
    loose, rim = {}, []
    for n, a in zip(names, pics):
        z = np.bincount(nd.label(a[..., 3] > 0, np.ones((3, 3)))[0].ravel())[1:]; (z < 6).any() and loose.update({n: z[z < 6].tolist()}); (a[0, :, 3].any() or a[TOP:-3, -1, 3].any()) and rim.append(n)
    print(len(names), 'pictures', (W, H), '| loose dots:', loose, '| touch the top or right rim:', rim, '| floor rows the same everywhere:', len({pics[i][-3:, 84:, 3].tobytes() for i in range(len(pics))}) == 1); [print(' ', c['clip'], c['ms'], 'ms', len(c['frames']), 'steps', [(e['ms'], e['sound']) for e in c['events']]) for c in book]; return names, pics
if __name__ == '__main__':
    n, p = put_out()
    if 'look' in sys.argv: k = 3; c = 6; o = Image.new('RGB', (c * W, H * -(-len(p) // c)), (118, 128, 120)); [o.paste(Image.fromarray(a), (i % c * W, i // c * H), Image.fromarray(a)) for i, a in enumerate(p)]; o.resize((o.width * k, o.height * k), 0).save('/tmp/t/sb.png'); print(o.size)
