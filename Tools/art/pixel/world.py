# Draws a whole region in dots from its shape (Temp/geo/<Scene>.json, written by PixelGeo.cs).      py -3 world.py Emberfall [ground] [back]
#   ground: the rock with everything that grows on it, and in the air the haze that hangs over every floor, cut into squares of 512 dots (32 units)
#   back:   four sheets that repeat sideways and slide past each other: sky, far, mid, near
# What a region looks like stands in themes.py. Tops are never moved: where he stands is where the picture ends.
import sys, os, json
from room import *
from stones import *
OUT = 'Assets/Sprites/Pixel/World'; U = 16; SQ = 512
def load(name):                                          # True is solid; row 0 is the highest; x0, y1: the upper left corner in units
    d = json.load(open(f'Temp/geo/{name}.json', encoding='utf-8-sig')); m = max((a for a in d['maps'] if a['solid']), key=lambda a: len(a['rows']) * len(a['rows'][0])); g = np.array([[c == '#' for c in r] for r in m['rows'][::-1]]); x0, y1 = m['x'], m['y'] + len(m['rows'])
    air = [r['box'] for r in d['rooms']] or [[x0, m['y'], x0 + g.shape[1], y1]]; a = int(np.floor(min(b[0] for b in air) - 22 - x0)); b = int(np.ceil(max(b[2] for b in air) + 22 - x0)); t = int(np.floor(y1 - max(b[3] for b in air) - 14)); e = int(np.ceil(y1 - min(b[1] for b in air) + 14))
    big = np.ones((e - t, b - a), bool); ya, xa = max(0, t), max(0, a); yb, xb = min(g.shape[0], e), min(g.shape[1], b); big[ya - t:yb - t, xa - a:xb - a] = g[ya:yb, xa:xb]
    for q in d.get('doors', []):                         # a way out does not end in a wall: it runs on, and DoorSign.cs hangs the view of the next region into it
        X, Y = lambda v: int(round(v - x0 - a)), lambda v: int(round(y1 - t - v))
        if q['down']: big[max(0, Y(q['box'][3]) - 1):big.shape[0] - 1, X(q['box'][0]):X(q['box'][2])] = False; continue
        u, v = sorted((X(q['inner']) + int(q['inward']), X(q['inner'] - q['inward'] * 21))); big[Y(min(q['roof'], q['floor'] + 16)):Y(q['floor']), max(1, u):min(v, big.shape[1] - 1)] = False
    return d, big, x0 + a, y1 - t
def run_from(m, axis, back=False):                       # for every solid dot: how many solid dots lie before it in this direction (0: it touches the air)
    q = m if not back else np.flip(m, axis); n = q.shape[axis]; i = np.arange(n).reshape((-1, 1) if axis == 0 else (1, -1)); last = np.maximum.accumulate(np.where(~q, i, -999), axis); o = np.where(q, i - last - 1, -1); return o if not back else np.flip(o, axis)
def lift(m):                                             # for every dot of air: how high it hangs over the next floor
    h = m.shape[0]; i = np.arange(h)[:, None]; nxt = np.minimum.accumulate(np.where(m, i, 9999)[::-1], 0)[::-1]; return np.where(m, -1, nxt - i)
def broad(h, w, s, r, oct=3): return noise(h, w, s, r, oct)

def ground(name, T):
    d, G, X0, Y1 = load(name); T = {**T, 'x0': X0}; m = np.kron(G, np.ones((U, U), bool)); H, W = m.shape; r = np.random.default_rng(T.get('seed', 3)); yy, xx = np.mgrid[0:H, 0:W]
    up, dn, lf, rt = run_from(m, 0), run_from(m, 0, True), run_from(m, 1), run_from(m, 1, True)
    up0 = up; j = T.get('jag', 4); n1 = broad(H, W, 26, r); n2 = broad(H, W, 9, r); cut = np.round((n1 * .7 + n2 * .3 - .30) * 2.2 * j / 2) * 2      # the sides and the roof are broken, never the floor
    solid = m & ~(((lf < cut) | (rt < cut)) & (up > 5)) & ~((dn < cut * 1.3) & (up > 20)); up, dn, lf, rt = run_from(solid, 0), run_from(solid, 0, True), run_from(solid, 1), run_from(solid, 1, True)
    D = nd.distance_transform_edt(solid); e, sh = T['stone'](solid, up, dn, r); deep = T.get('deep', 46.)
    k = np.clip(1 - D / deep, 0, 1) ** .8; patch = np.clip((n1 - .42) * 5, 0, 1) * .7 + .3       # drawn at the rim and in patches, one flat dark colour inside
    t = .05 + k * (.52 + (T.get('blocks', .05) * sh + .13 * e) * patch + .22 * (n1 - .5) + .08 * (n2 - .5)); t += .20 * ((lf >= 0) & (lf < 2) & (up > 1)); t -= .18 * ((rt >= 0) & (rt < 3)); t -= .22 * ((dn >= 0) & (dn < 3))
    s = Sheet(W, H); s.fill(solid, T['rock'], t, .5); lip = 3 + np.round(2.6 * broad(1, W, 7, r)[0])[None]; g = solid & (up0 < lip); s.fill(g, T['lip'], 1.02 - up / 5.2 + .25 * (n2 - .5), .3)
    a = np.where(solid, 1., 0.)                          # the air: light haze over the floor, shade under the roof
    li = lift(solid).astype('f4'); li = np.where(li > 4000, 4000, li); k = T.get('haze', (.78, 120.)); f = np.where(solid, 0, k[0] * np.exp(-np.clip(li / k[1], 0, 99) ** 1.35)); f = nd.gaussian_filter1d(f, 26, axis=1, mode='nearest') / np.maximum(.35, nd.gaussian_filter1d((~solid).astype('f4'), 26, axis=1, mode='nearest')); wob = .82 + .36 * broad(H, W, 70, r); f = np.clip(f * wob, 0, k[0]); f = bands(f / max(k[0], .01), 7, 1.) / 6. * k[0]
    A = nd.distance_transform_edt(~solid); q = T.get('shade', (.42, 30.)); above = np.minimum(nd.uniform_filter1d(np.where(solid, 1., 0.), 41, axis=0, origin=20), 1.); shd = q[0] * np.clip(1 - A / q[1], 0, 1) ** 1.2 * np.clip(li / 60., 0, 1); shd = bands(shd / max(q[0], .01), 6, 1.) / 5. * q[0]
    air = ~solid; al = f + shd * (1 - f); col = (T['fog'] * f[..., None] + T['rock'][0] * (shd * (1 - f))[..., None]) / np.maximum(al, 1e-4)[..., None]; s.c[air] = col[air]; a[air] = al[air]
    s.al = a; T['grow'](s, solid, up, dn, lf, rt, r, T); return s, solid, X0, Y1, d
def dot(s, x, y, c, k=1.):
    if 0 <= x < s.w and 0 <= y < s.h: s.c[y, x] = c; s.al[y, x] = k
def paste(s, c, x, y, ramp=None, k=1.):                  # a drawing from puppet.py, laid on the ground sheet
    h, w = c.shape; y0, x0, y1, x1 = max(0, -y), max(0, -x), min(h, s.h - y), min(w, s.w - x)
    if y1 <= y0 or x1 <= x0: return
    s.put(c, x, y, ramp, k); q = c[y0:y1, x0:x1] >= 0; s.al[y + y0:y + y1, x + x0:x + x1][q] = 1.
def floors(solid, up, least=20):                         # every flat piece of floor: x from, x to, y
    o = []; top = up == 0; top[:2] = False
    for y in np.nonzero(top.any(1))[0]:
        x = np.nonzero(top[y])[0]; cutp = np.nonzero(np.diff(x) > 1)[0] + 1
        for p in np.split(x, cutp):
            if len(p) >= least: o.append((int(p[0]), int(p[-1]) + 1, int(y)))
    return o
def roofs(solid, dn, least=20):
    o = []; low = dn == 0; low[-2:] = False
    for y in np.nonzero(low.any(1))[0]:
        x = np.nonzero(low[y])[0]
        for p in np.split(x, np.nonzero(np.diff(x) > 1)[0] + 1):
            if len(p) >= least: o.append((int(p[0]), int(p[-1]) + 1, int(y) + 1))
    return o
def garden(s, solid, up, dn, r, T, low=(), high=(), gap=16):       # what stands on the floors and hangs from the roofs, in clumps with bare stretches between them
    fl, ro = floors(solid, up, 24), roofs(solid, dn, 24); li = lift(solid)
    for rows, stock in ((fl, low), (ro, high)):
        for a, b, y in rows:
            cl = np.random.default_rng(y * 7 + a).random((b - a) // 90 + 2)
            for x in range(a + 6, b - 5, gap):
                k = 2.1 if cl[(x - a) // 90] > .55 else .45
                for ch, f in stock:
                    if r.random() < ch * k:
                        q = x + int(r.integers(-5, 6)); u = T['x0'] + q / U
                        for roof, lo, hi, to in T.get('moved', ()):                     # one thing that stood in the way of something the game needs to show
                            if roof == (rows is ro) and lo <= u <= hi: q = round((to - T['x0']) * U)
                        f(s, q, y, r, T)
                        if 'SHOW' in os.environ: print('roof' if rows is ro else 'floor', round(u, 2), y)
def save_ground(name, s, X0, Y1):
    o = f'{OUT}/{name}'; os.makedirs(o, exist_ok=True); [os.remove(f'{o}/{f}') for f in os.listdir(o) if f.startswith('g_') and f.endswith('.png')]; P = np.dstack([np.clip(np.round(s.c), 0, 255), np.round(s.al * 255)]).astype('u1'); black = np.array([*T0['rock'][0], 255], 'u1'); lst, blk = [], []
    for y in range(0, s.h, SQ):
        for x in range(0, s.w, SQ):
            p = P[y:y + SQ, x:x + SQ]; at = [round(X0 + x / U, 3), round(Y1 - (y + p.shape[0]) / U, 3), p.shape[1] / U, p.shape[0] / U]
            if (p == black).all(): blk.append(at); continue
            n = f'g_{x // SQ:02d}_{y // SQ:02d}'; Image.fromarray(p).save(f'{o}/{n}.png', optimize=True); lst.append(dict(name=n, at=at))
    return lst, blk

# the sheets behind: they repeat, so whatever leaves on the right comes in on the left
def wrapnoise(h, w, s, r, oct=3):
    o = np.zeros((h, w)); a = 1.; t = 0
    for i in range(oct): k = max(1, round(w / s)); g = r.random((int(h / s) + 3, k)); g = np.concatenate([g, g[:, :1]], 1); y = np.arange(h) / s; x = np.arange(w) * k / w; o += a * nd.map_coordinates(g, np.meshgrid(y, x, indexing='ij'), order=1); t += a; a *= .5; s = max(2, s // 2)
    return o / t
def wrapmask(w, h, f, pad=400):                          # f(d, dx) draws with every x moved by dx
    im = Image.new('L', ((w + 2 * pad) * 2, h * 2)); f(ImageDraw.Draw(im), pad); m = np.asarray(im.resize((w + 2 * pad, h), Image.BOX)) > 120; o = m[:, pad:pad + w].copy(); o[:, w - pad:] |= m[:, :pad]; o[:, :pad] |= m[:, w + pad:]; return o
def wacross(m): w = m.shape[1]; u, k = across(np.concatenate([m, m, m], 1)); return u[:, w:2 * w], k[:, w:2 * w]

def wipe(name, s, X0, Y1):                               # where a place is drawn (places.py) the common ground steps back
    f = f'Tools/art/pixel/places_{name}.json'
    for p in json.load(open(f))['places'] if os.path.exists(f) else []: x, y, w, h = p['clear']; x, y = int(round((x - X0) * U)), int(round((Y1 - y - h) * U)); s.al[max(0, y):y + int(h * U), max(0, x):x + int(w * U)] = 0.; s.c[max(0, y):y + int(h * U), max(0, x):x + int(w * U)] = 0.
def dim(p, i, k):                                        # the sky steps back behind the fire; the sheets in front of it lose the teeth on their edges
    a = np.asarray(Image.open(p).convert('RGBA')).astype('f4').copy(); a = nd.median_filter(a, (9, 3, 1), mode='wrap') if i == 1 else a; a[..., :3] *= np.array([k * .98, k, k * 1.03]); Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(p, optimize=True)
if __name__ == '__main__':
    import themes
    name = sys.argv[1]; T0 = themes.of(name); do = sys.argv[2:] or ['ground', 'back']; o = f'{OUT}/{name}'; os.makedirs(o, exist_ok=True); p = f'Tools/art/pixel/world_{name}.json'; book = json.load(open(p)) if os.path.exists(p) else {}
    if 'ground' in do: s, solid, X0, Y1, d = ground(name, T0); wipe(name, s, X0, Y1); lst, blk = save_ground(name, s, X0, Y1); book.update(squares=lst, black=blk, box=[X0, Y1 - s.h / U, X0 + s.w / U, Y1], dark=[int(v) for v in T0['rock'][0]], drift=[dict(colour=c, count=n, x=x, y=y, size=k) for c, n, x, y, k in T0.get('drift', [])]); print(name, 'ground', s.w, s.h, len(lst), 'squares', len(blk), 'black', flush=True)
    if 'back' in do:
        book['back'] = []; book['under'] = T0.get('under', []); [os.remove(f'{o}/{f}') for f in os.listdir(o) if f.startswith('back_') and f.endswith('.png')]
        for st, sheets in T0['back'].items():             # a region has more than one kind of air: 'open' and what its rooms under the earth look at
            for i, (follow, f) in enumerate(sheets): q = f(); n = f'back_{st}_{i}'; q.save(f'{o}/{n}.png'); dim(f'{o}/{n}.png', i, T0.get('dim', 1.)); book['back'].append(dict(name=n, set=st, follow=follow, w=q.w, h=q.h))
            print(name, 'air', st, len(sheets), flush=True)
    json.dump(book, open(p, 'w'))
