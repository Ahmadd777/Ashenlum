# THE ROOT GATE beside the sleeping bird: a root on the floor that leads to her, the heat that runs along it, the gate hot, and dull dust for a blow on the shut gate.   -> roots/
import sys; sys.dont_write_bytecode = True
from view import *; from scipy import ndimage as nd
OUT = f'{ART}/roots'; SHEET = '/root/bird/EmberfallScenery.png'; BIRD = '/mnt/project-files/studio-art/sleeper/SleepingBird'; hx = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
COLD = '13151d 1d222b 2a3139 3b444b 545d5e 767c74'.split(); CHAR = '100a0c 1e1113 2e1b1a 432720 5a3526 754830'.split(); RED, ORA, YEL, WHI = 'b5301c f07a1c ffc94a fff4c4'.split(); TONE = {tuple(hx(c)): i for i, c in enumerate(COLD)}
def tones(im): a = np.asarray(im.convert('RGBA')); t = np.full(a.shape[:2], -1); [t.__setitem__((a[..., 3] > 0) & (a[..., :3] == c).all(2), i) for c, i in TONE.items()]; assert (t >= 0).sum() == (a[..., 3] > 0).sum(); return t
def paint(t, pal): a = np.zeros((*t.shape, 4), 'u1'); [a.__setitem__(t == i, [*hx(c), 255]) for i, c in enumerate(pal)]; return Image.fromarray(a)
def dot(im, m, c): a = np.asarray(im).copy(); a[m] = [*hx(c), 255]; return Image.fromarray(a)
def cracks(t, along, per, breath, seed, share=.5):        # the cracks follow the ridge of every strand, in pieces; the middle of a piece is the hottest
    R = lambda m, dx, dy: np.roll(np.roll(m, dx, 1), dy, 0); ridge = (t == 3) & ((R(t, -1, 0) == 2) if per == 96 else (R(t, 0, -1) == 2)); w3 = lambda m, k: nd.uniform_filter(m.astype(float), k, mode='wrap') * k * k; ridge &= w3(ridge, 5) < 7.5; wr = np.pad(ridge, 24, mode='wrap') if per == 96 else np.pad(ridge, 24); lw, nw = nd.label(wr, np.ones((3, 3))); ridge = np.isin(lw, 1 + np.flatnonzero(nd.sum(wr, lw, range(1, nw + 1)) > 5))[24:-24, 24:-24]; lb, n = nd.label(nd.binary_dilation(ridge, np.ones((3, 3)))); r = np.random.default_rng(seed); ph = r.random(n + 1)[lb]; q = r.random(per); k = np.round(per / 26); s = np.sin(2 * np.pi * (k * along / per + ph)) + .45 * np.sin(2 * np.pi * (2 * k * along / per + ph * 3)); c = np.quantile(s[ridge], 1 - share) - breath * .22
    im = paint(t, CHAR); L = lambda v: ridge & (s > c + v); wide = lambda m, lo=1: (R(m, 1, 0) | R(m, 0, 1)) & (t >= lo) & ~m; a, b, d = L(0), L(.42 - .25 * breath), L(1. - .6 * breath); im = dot(im, wide(b), RED); im = dot(im, a, RED); im = dot(im, b, ORA); im = dot(im, d, YEL); im = dot(im, wide(d) & (s > c + 1.1 - .5 * breath), ORA); return im
def strand(t, pts, ws):                                  # one root: bands of tone from its lit upper side to its dark under side, as on the gate
    p = np.array(pts, float); u = np.linspace(0, 1, len(p)); v = np.linspace(0, 1, 500); from_ = lambda y: __import__('scipy.interpolate', fromlist=['x']).PchipInterpolator(u, y)(v); x, y, w = from_(p[:, 0]), from_(p[:, 1]), np.interp(v, np.linspace(0, 1, len(ws)), ws); nx, ny = -np.gradient(y), np.gradient(x); f = np.hypot(nx, ny); nx, ny = nx / f, ny / f; fl = np.where(ny + .5 * nx < 0, -1, 1); nx, ny = nx * fl, ny * fl
    Y, X = np.mgrid[:t.shape[0], :t.shape[1]]; d = np.hypot(X[..., None] - x, Y[..., None] - y); k = d.argmin(2); m = d.min(2) <= w[k] / 2; s = ((X - x[k]) * nx[k] + (Y - y[k]) * ny[k]) / np.maximum(1, w[k]) + .5; z = np.clip(5 - np.floor(s * 6), 0, 5).astype(int); z = np.where((w[k] < 3) & (z > 3), 4, z); t[m] = z[m]
RX, RW, RH, RB = 148.5, 116, 20, 2                        # the floor root: left edge in units, size, dots under the floor line
def floor_root():
    t = np.full((RH, RW), -1); f = RH - RB - 1
    strand(t, [(115, f - 1), (104, f - 3), (92, f - 1), (84, f + 1)], [4, 6, 5, 2]); strand(t, [(96, 1), (92, 7), (86, f - 6), (77, f - 2), (66, f + 1)], [5, 6, 5, 4, 2]); strand(t, [(72, f - 1), (64, f - 5), (55, f - 2), (47, f + 1)], [2, 3, 3, 2]); strand(t, [(106, 6), (100, f - 5), (88, f - 3), (74, f - 2), (60, f - 1), (46, f - 2), (34, f - 4), (24, f - 6), (14, f - 9), (6, f - 11)], [6, 8, 9, 8, 8, 7, 7, 6, 5, 4]); strand(t, [(82, f - 7), (72, f - 5), (62, f), (52, f)], [2, 3, 3, 2]); strand(t, [(52, f - 1), (43, f - 6), (34, f - 7), (26, f - 3), (18, f - 3), (12, f - 2)], [2, 3, 3, 3, 3, 2]); strand(t, [(20, f - 8), (13, f - 6), (7, f - 7)], [3, 2, 2])
    return t
def heat(t, p):                                          # the heat has come as far as p, from the right. Whole colour, its dark under side stays so it reads on the pale sky
    X = np.mgrid[:t.shape[0], :t.shape[1]][1] + 2 * np.sin(np.arange(t.shape[0]) * 1.9)[:, None] - p; o = np.asarray(paint(t, COLD)).copy()
    for a, b, pal in ((-4, 0, (COLD[0], COLD[1], CHAR[2], RED, RED, ORA)), (0, 20, (CHAR[0], RED, ORA, YEL, WHI, WHI)), (20, 38, (CHAR[0], CHAR[2], RED, ORA, YEL, YEL)), (38, 58, (CHAR[0], CHAR[1], CHAR[3], RED, ORA, ORA)), (58, 76, (COLD[0], CHAR[1], CHAR[2], CHAR[3], RED, CHAR[5]))): z = np.asarray(paint(t, pal)); m = (X >= a) & (X < b); o[m] = z[m]
    return Image.fromarray(o)
def dust(k):                                             # two soft lumps that sink and fall apart, and three crumbs of bark. No light in it
    w, h = 30, 26; Y, X = np.mgrid[:h, :w]; t = np.full((h, w), -1); L = {0: ((24, 11, 4), (21, 13, 3), (25, 15, 3)), 1: ((20, 11, 5), (14, 13, 3.4), (22, 16, 4), (16, 8, 2.4)), 2: ((17, 13, 4), (9, 14, 2.6), (21, 18, 3.3), (12, 9, 1.6)), 3: ((15, 16, 2.2), (6, 16, 1.5), (20, 20, 1.8))}[k]
    for cx, cy, r in L: m = np.hypot(X - cx, (Y - cy) * 1.15) <= r; t[m] = 1; t[m & (np.hypot(X - cx + .9, (Y - cy + 1.3) * 1.15) <= r * .78)] = 2
    for i, (x, y) in enumerate({0: ((19, 9), (22, 18)), 1: ((11, 8), (15, 19), (24, 21)), 2: ((6, 13), (12, 22), (25, 24)), 3: ((4, 21), (11, 25), (26, 25))}[k]): t[y:y + 1 + (i == 0), x:x + 2] = 0
    return paint(t, ('3b444b', '7d8179', 'a3a598'))
GOLD = tones(Image.open(SHEET).convert('RGBA').crop((0, 0, 48, 96))); ROOT_ = floor_root(); yy96 = np.mgrid[:96, :48][0]; xxr = np.mgrid[:RH, :RW][1]
def pictures():
    P = {'gate_cold': paint(GOLD, COLD), 'root_cold': paint(ROOT_, COLD)}
    for b in (0, 1): P[f'gate_hot_{b}'] = cracks(GOLD, yy96, 96, b, 4); P[f'root_hot_{b}'] = cracks(ROOT_, xxr, RW, b, 9, .6)
    for k, p in enumerate((84, 54, 24, 2)): P[f'root_heat_{k}'] = heat(ROOT_, p)
    for k in range(4): P[f'dust_{k}'] = dust(k)
    return P
# ---- the real screen 6_awake, emptied: its camera looks at x 147.94; floor at row 303
FX = lambda x: round(305 + (x - 147) * D); FLOOR = 303; HOME = dict(house=151.6, swords=156.3)
def stage():
    r = np.asarray(Image.open('/root/real2/Docs/Studio/Test/real_screens_2/6_awake.png').convert('RGB'))[::2, ::2].astype(int); eye = (148.025, 1.75); v, vl = (np.asarray(ember(True, eye, (-900, -900), light=l)).astype(int) for l in (False, True)); o = r.copy(); cut = lambda x0, y0, x1, y1: (slice(y0, y1), slice(x0, x1)); diff = np.abs(r - v).sum(2) >= 12; lay = {}
    for n, (x0, y0, x1, y1) in dict(house=(360, 29, 398, 95), swords=(441, 276, 467, 306)).items(): s = cut(x0, y0, x1, y1); ref = v[s] if n == 'house' else r[y0:y1, x0 + 30:x1 + 30]; lum = r[s].sum(2) / 3; m = diff[s] & (lum < 105) if n == 'house' else np.abs(r[s] - ref).sum(2) > 60; m = nd.binary_opening(nd.binary_closing(m), np.ones((1, 2))) | m & (n == 'house'); l, c = nd.label(m, np.ones((3, 3))); m = np.isin(l, 1 + np.flatnonzero(nd.sum(m, l, range(1, c + 1)) > 12)); z = np.zeros((*m.shape, 4), 'u1'); z[..., :3] = r[s]; z[..., 3] = m * 255; lay[n] = (Image.fromarray(z), x0, y0); d = nd.binary_dilation(m, np.ones((3, 3))); o[s] = np.where(d[..., None], ref, o[s])
    for s in (cut(556, 41, 612, 304), cut(322, 208, 368, 304)): o[s] = v[s]
    s = cut(240, 205, 326, 304); warm = (r[s][..., 0] - r[s][..., 2] > 45) & (r[s][..., 0] - r[s][..., 1] > 12) | (r[s].sum(2) < 230) | (r[s].min(2) > 200); warm = nd.binary_dilation(nd.binary_fill_holes(nd.binary_closing(warm, np.ones((3, 3)), 2)), np.ones((3, 3))); o[s] = np.where(warm[..., None], v[s], o[s]); s = cut(226, 60, 266, 166); o[s] = vl[s]; return Image.fromarray(o.astype('u1')).convert('RGBA'), lay
_b = Image.open(BIRD + '.png').convert('RGBA'); _n = json.load(open(BIRD + '.json'))['names']
def bird(k): i = _n.index(k); return _b.crop((i % 8 * 105, i // 8 * 82, i % 8 * 105 + 105, i // 8 * 82 + 82))
def hero(name='idle_0'): it = next(i for i in js('Tools/art/pixel/Hero.json')['items'] if i['name'] == name); im = load(f'{ROOT}/Assets/Resources/Pixel/Hero.png').crop((it['x'], it['y'], it['x'] + it['w'], it['y'] + it['h'])); return im, it
def put(v, im, x, y): v.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def scene(P, S, gate='gate_cold', root='root_cold', b='sleep_0', hx_=152.7, hn='idle_0', dst=None, move=True, front=False, house=None, flip=False):
    v, lay = S[0].copy(), S[1]; h = house if house is not None else (HOME['house'] if not move else 141.5); im, x, y = lay['house']; put(v, im, x + round((h - HOME['house']) * D), y); im, x, y = lay['swords']; put(v, im, x + round(((160.5 if move else HOME['swords']) - HOME['swords']) * D), y)
    g = Image.new('RGBA', (48, 280)); [g.paste(P[gate], (0, k)) for k in range(0, 280, 96)]; gx = FX(154) - 24; gy = FLOOR + 1 - 280; roof = S[0].crop((gx, 0, gx + 48, 29)); G = lambda: put(v, g.crop((0, 29 - gy, 48, 280)), gx, 29)
    front or G(); put(v, bird(b), FX(147) - 52, FLOOR + 1 - 82 + 1); root and put(v, P[root], FX(RX), FLOOR + 1 + RB - RH)
    if hn: (im, it), (q, iq) = hero(hn), hero(); base = q.getbbox()[3] - round(q.height * (1 - iq['py'])); px = round(it['px'] * it['w']); im, px = (im.transpose(0), it['w'] - px) if flip else (im, px); put(v, im, FX(hx_) - px, FLOOR + 1 - base - round(it['h'] * (1 - it['py'])))
    front and G()
    if dst is not None: put(v, P[f'dust_{dst}'], FX(154.5) - 26, FLOOR + 1 - 32 - 13)
    return v.convert('RGB')
if __name__ == '__main__':
    P = pictures(); [i.save(f'{OUT}/{n}.png', optimize=True) for n, i in P.items() if n != 'gate_cold']; S = stage(); S[0].save('/tmp/s/stage.png')
    HEAT = [f'root_heat_{k}' for k in range(4)]; F = []; add = lambda ms, **q: F.append((ms, q)); IDLE = [f'idle_{k}' for k in range(6)]; SL = [f'sleep_{k}' for k in range(8)]
    [add(120, hn=IDLE[k % 6], b=SL[k % 8]) for k in range(7)]
    for rep in (0, 1):
        [add(50, hn=f'strike_{k}', b='sleep_0') for k in range(3)]
        for k in range(4): add(50, hn=f'strike_{min(6, 3 + k)}', b='sleep_0', root=HEAT[k], dst=k // 1)
        [add(ms, hn='idle_0', b=b) for ms, b in ((90, 'twitch_0'), (110, 'twitch_1'), (120, 'twitch_2'), (110, 'twitch_1'), (90, 'twitch_0'))]; [add(120, hn=IDLE[k % 6], b=SL[k % 8]) for k in range(6)]
    [add(70, hn=f'run_{k}', b='sleep_0', hx_=152.7 - .3 * (k + 1), flip=True) for k in range(6)]; W0 = dict(hx_=150.8, flip=True)
    [add(70, hn='idle_0', b=f'wake_{k}', root='root_cold' if k < 18 else HEAT[3 - min(3, (k - 18) // 2)] if k < 26 else 'root_hot_1', gate='gate_cold' if k < 26 else 'gate_hot_1', **W0) for k in range(41)]
    for k in range(4): [add(150, hn=IDLE[j % 6], b=f'awake_{(k * 4 + j) % 34}', root=f'root_hot_{k % 2}', gate=f'gate_hot_{k % 2}', **W0) for j in range(4)]
    im = [scene(P, S, **q).crop((232, 130, 472, 320)).resize((720, 570), 0) for _, q in F]; im[0].save(f'{OUT}/roots.gif', save_all=True, append_images=im[1:], duration=[m for m, _ in F], loop=0); o = Image.new('RGB', (1448, 1150)); [o.paste(im[k], (j % 2 * 728, j // 2 * 578)) for j, k in enumerate((10, 11, 12, 13))]; o.save('/tmp/s/g.png')
    L = [scene(P, S, move=False, root=None), scene(P, S), scene(P, S, root=HEAT[2], dst=2, hn='strike_5'), scene(P, S, 'gate_hot_1', 'root_hot_1', 'awake_0', **W0)]; o = Image.new('RGB', (1288, 1160), (190, 185, 145)); [o.paste(i, (k % 2 * 648, k // 2 * 368)) for k, i in enumerate(L)]
    [o.paste(q := P[n].resize((348, 60), 0), (10 + k % 2 * 360, 746 + k // 2 * 72), q) for k, n in enumerate(['root_cold', *HEAT, 'root_hot_0', 'root_hot_1'])]; [o.paste(q := P[f'dust_{k}'].resize((90, 78), 0), (10 + k * 100, 1050), q) for k in range(4)]; [o.paste(q := P[n].resize((192, 384), 0), (720 + k * 192, 750), q) for k, n in enumerate(('gate_cold', 'gate_hot_0', 'gate_hot_1'))]; o.save(f'{OUT}/roots_look.png', optimize=True)
    u = lambda x, y: [round(x, 4), round(y, 4)]; json.dump({'units': '16 dots = 1 unit', 'at': 'lower left corner in the scene', 'gate': {'files': ['gate_hot_0', 'gate_hot_1'], 'size_dots': [48, 96], 'pivot': [0.49479166, 1], 'tiled': True, 'ms': 900, 'instead_of': 'the tint on sprite roots'}, 'root': {'cold': 'root_cold', 'hot': ['root_hot_0', 'root_hot_1'], 'hot_ms': 900, 'size_dots': [RW, RH], 'at': u(RX, -6 - RB / D), 'order': 'in front of gate and bird, behind him'}, 'heat': {'files': HEAT, 'ms': 50, 'at': u(RX, -6 - RB / D), 'then': 'root_cold; the bird twitches'}, 'dust': {'files': [f'dust_{k}' for k in range(4)], 'ms': 60, 'size_dots': [30, 26], 'pivot': u(26 / 30, 13 / 26), 'place': 'pivot at x 154.5, 2 units over the floor; in front of the gate and of him, over his beak'}, 'move': {'bird_house_x': 141.5, 'swords_x': 160.5, 'gate_order': 'behind him'}}, open(f'{OUT}/roots.json', 'w'), indent=1)
