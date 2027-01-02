# One family of letters, plates and frames: worn bone, iron, one ember. Kin to the key caps and the life bar.
#   python3 letters.py  -> title.png, letters*.png + letters.json, plates.png + plates.json        python3 look.py -> real3_before_after.png
import sys, os, json; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = {k: hx(v) for k, v in dict(k='0d0b11', p='15131a', q='2a2730', f='24222b', F='33303b', b='cbb891', w='f0e4c4', s='8d7a5f', d='5a4b3e', y='ffc94a', o='f07a1c', r='b5301c', h='fff4c4', e='2c1a14', E='43251a').items()}
# ---- the alphabet: 11 dots high, two dots for the strong stroke, one for the thin, a short foot; Q and the comma go two lower ----
def R(a, n, b): return [a] + [n[0]] * n[1] + b if isinstance(n, tuple) else [a] + n + b
G = {
'A': '....##..../....##..../...#.##.../...#.##.../...#.##.../..#...##../..#...##../..######../.#.....##./.#.....##./###...####',
'B': '#####.../.##..##./.##..##./.##..##./.##..##./.####.../.##..##./.##...##/.##...##/.##...##/######..',
'C': '..####.#/.##...##/##.....#/##....../##....../##....../##....../##....../##.....#/.##...##/..####..',
'D': '######.../.##..##../.##...##./.##...##./.##...##./.##...##./.##...##./.##...##./.##...##./.##..##../######...',
'E': '#######/.##...#/.##..../.##..../.##..#./.#####./.##..#./.##..../.##..../.##...#/#######',
'F': '#######/.##...#/.##..../.##..../.##..#./.#####./.##..#./.##..../.##..../.##..../####...',
'G': '..####.#./.##...##./##.....#./##......./##......./##......./##...####/##....##./##....##./.##...##./..####.#.',
'H': '####..####/.##....##./.##....##./.##....##./.##....##./.########./.##....##./.##....##./.##....##./.##....##./####..####',
'I': '####/' + '.##./' * 9 + '####',
'J': '..####/' + '...##./' * 8 + '#..##./.###..',
'K': '####.###/.##...#./.##..#../.##.#.../.####.../.##.##../.##.##../.##.##../.##..##./.##..##./####.###',
'L': '####.../' + '.##..../' * 7 + '.##...#/.##...#/#######',
'M': '###......###/.##......##./.###....###./.###....###./.#.##..#.##./.#.##..#.##./.#..###..##./.#..###..##./.#...#...##./.#...#...##./###..#..####',
'N': '###....###/.##.....#./.###....#./.####...#./.#.##...#./.#..##..#./.#...##.#./.#....###./.#....###./.#.....##./###.....#.',
'O': '..#####../.##...##./' + '##.....##/' * 7 + '.##...##./..#####..',
'P': '######../.##..##./.##...##/.##...##/.##...##/.##..##./.#####../.##...../.##...../.##...../####....',
'Q': '..#####../.##...##./' + '##.....##/' * 7 + '.##...##./..#####../.....##../......###',
'R': '######.../.##..##../.##...##./.##...##./.##..##../.#####.../.##.##.../.##.##.../.##..##../.##..##../####..###',
'S': '.####.#/##...##/##....#/##...../.###.../..####./....###/.....##/#....##/##...##/#.####.',
'T': '##########/#...##...#/#...##...#/' + '....##..../' * 7 + '...####...',
'U': '####...###/' + '.##.....#./' * 8 + '..##...#../...####...',
'V': '####...###/.##.....#./.##.....#./..##...#../..##...#../..##...#../...##.#.../...##.#.../....###.../....##..../.....#....',
'W': '####.####..###/.##...##....#./.##...##....#./.##..####...#./..##.#.##..#../..##.#.##..#../..##.#.##..#../...###..###.../...##...##..../...##...##..../....#....#....',
'X': '####..###/.##....#./..##..#../..##..#../...###.../....##.../...###.../..#..##../..#..##../.#....##./###..####',
'Y': '####...###/.##.....#./..##...#../..##...#../...##.#.../....###.../....##..../....##..../....##..../....##..../...####...',
'Z': '########/#....##./#....##./....##../....##../...##.../..##..../..##..../.##....#/.##....#/########',
'0': '..####../.##..##./' + '##....##/' * 7 + '.##..##./..####..', '1': '..##/.###/####/' + '..##/' * 7 + '.####',
'2': '.####../#...##./#....##/.....##/.....##/....##./...##../..##.../.##...#/##....#/#######', '3': '.####../#...##./....##./....##./...##../..###../....##./.....##/#....##/#...##./.####..',
'4': '.....##./....###./...#.##./...#.##./..#..##./.#...##./#....##./########/.....##./.....##./....####', '5': '.######/.#...../.#...../.#...../.####../.#..##./.....##/.....##/#....##/#...##./.####..',
'6': '...###./..##.../.##..../##...../#####../##..##./##...##/##...##/##...##/.##.##./..###..', '7': '#######/#....##/#....#./....##./....#../...##../...##../..##.../..##.../..##.../..##...',
'8': '.#####./##...##/##...##/##...##/.##.##./..###../.##.##./##...##/##...##/##...##/.#####.', '9': '..###../.##.##./##...##/##...##/##...##/.##..##/..#####/.....##/....##./...##../.###...',
'.': '../' * 9 + '##/##', ',': '../' * 9 + '##/##/.#/#.', ':': '../../../##/##/../../../../##/##', "'": '##/##/.#/#.' + '/..' * 7, '-': '...../' * 5 + '#####' + '/.....' * 5,
'!': '##/##/##/##/##/##/.#/.#/../##/##', '?': '.####./#...##/#...##/....##/...##./..##../..#.../..#.../....../..##../..##..', '(': '..#/.#./.#./#../#../#../#../#../.#./.#./..#', ')': '#../.#./.#./..#/..#/..#/..#/..#/.#./.#./#..',
'%': '.##...#/#..#..#/#..#.#./.##..#./....#../...#.../..#..../.#..##./.#.#..#/#..#..#/#...##.', '+': '...../...../...../..#../..#../#####/..#../..#../...../...../.....', '/': '....#/....#/...#./...#./...#./..#../..#../.#.../.#.../#..../#....'}
CAP, LOW, GAP, SPACE = 11, 2, 2, 5
KERN = {**{k: -2 for k in 'AV VA AT TA AY YA LT LV LY'.split()}, **{k: -1 for k in 'AW WA PA FA LW TO OT RT RV RY TC OV VO YO OY AU AO AC AG AQ DA OA LO LU DY'.split()}}
def glyph(c): r = G[c].split('/'); r = [l.ljust(max(map(len, r)), '.') for l in r]; assert len(r) in (11, 13), (c, len(r), r); a = np.zeros((13, len(r[0])), bool); a[:len(r)] = [[q == '#' for q in l] for l in r]; return a
def twice(a):                                               # two times as big, the slopes cut cleanly (scale2x)
    a = np.pad(a, 1); u, d, l, r = a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]; c = a[1:-1, 1:-1]; o = np.zeros((c.shape[0] * 2, c.shape[1] * 2), bool); ok = (u != d) & (l != r)
    for (y, x), p, q in (((0, 0), u, l), ((0, 1), u, r), ((1, 0), d, l), ((1, 1), d, r)): o[y::2, x::2] = np.where(ok & (p == q), p, c)
    return o
def large(c):                                               # the big capitals; A has strokes too steep to be doubled
    if c != 'A': return twice(glyph(c))
    q = Cut(20); q.stroke((9.6, 0), (3.2, 22), 2.2, 0, 2.2); q.stroke((9.4, 0), (16, 22), 4.6, 0, 2); q.poly([(8, 1), (8.8, -.6), (11, 1)]); q.poly([(5.6, 13.6), (13, 13.6), (13, 15.6), (5, 15.6)]); m = q.mask(); return m[4:30, 4:24]
INK = dict(bone='whbs', ember='hyyo', dim='ssdd', dark='kkkk')
def paint(a, ink='bone', k=1):                              # worn: light falls from above, the last dots of the foot lie in shade
    t, t2, m, lo = INK[ink]; h, w = a.shape; o = np.zeros((h + 2, w + 2, 4), 'u1'); b = np.pad(a, 1)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): o[np.roll(np.roll(b, dy, 0), dx, 1)] = P['k']
    y = np.arange(h + 2)[:, None] - 1; c = CAP * k; o[b] = P[t]; o[b & (y >= c * .55)] = P[m]; o[b & (y >= c - (1 if k == 1 else 2))] = P[lo if k > 1 or ink != 'bone' else m]
    if k > 1: right = b & ~np.roll(b, -1, 1) & (y > 1); o[right & (y < c * .55)] = P[m]; o[right & (y >= c * .55)] = P[lo]
    return o
def measure(t, k=1): x = 0; [x := x + (SPACE if c == ' ' else glyph(c).shape[1] + GAP + KERN.get(t[i:i + 2], 0)) for i, c in enumerate(t)]; return (x - GAP) * k
def text(im, t, x, y, ink='bone', k=1, centre=False):       # x, y: upper left dot of the capitals
    t = t.upper(); x -= measure(t, k) // 2 if centre else 0
    for i, c in enumerate(t):
        if c == ' ': x += SPACE * k; continue
        a = glyph(c); q = Image.fromarray(paint(large(c) if k == 2 else a, ink, k)); im.paste(q, (int(x) - 1, int(y) - 1), q); x += (a.shape[1] + GAP + KERN.get(t[i:i + 2], 0)) * k
def sheets():
    for k in (1, 2):
        ch = 15 * k if k == 1 else 28; cw = 16 if k == 1 else 30; cols = 12; n = list(G)
        for ink in ('bone', 'ember', 'dim'):
            o = np.zeros((-(-len(n) // cols) * ch, cols * cw, 4), 'u1')
            for i, c in enumerate(n): q = paint(large(c) if k == 2 else glyph(c), ink, k); o[i // cols * ch:i // cols * ch + q.shape[0], i % cols * cw:i % cols * cw + q.shape[1]] = q
            Image.fromarray(o).save(f'{H}/letters{"_big" if k == 2 else ""}{"" if ink == "bone" else "_" + ink}.png', optimize=True)
        json.dump(dict(cw=cw, ch=ch, cols=cols, cap=CAP * k, baseline=CAP * k + 1, outline=1, gap=GAP * k, space=SPACE * k, line=(18 if k == 1 else 32), about='the letter stands in the upper left of its cell with one dark dot round it; width counts without that dot. Next pen = pen + width + gap + kern. baseline: rows from the top of the cell to the line below the feet. Capitals only: turn the words to capitals.', glyphs=[dict(c=c, i=i, width=glyph(c).shape[1] * k) for i, c in enumerate(n)], kern=[dict(pair=p, by=v * k) for p, v in KERN.items()]), open(f'{H}/letters{"_big" if k == 2 else ""}.json', 'w'), indent=0)
# ---- the title: drawn at 28 dots, cut like a stone: every stroke has a lit side and a side in shade ----
TH = 28; Z = 8
class Cut:
    def __init__(s, w): s.w = w; s.im = Image.new('L', ((w + 8) * Z, (TH + 8) * Z)); s.d = ImageDraw.Draw(s.im)
    def poly(s, p, v=1): s.d.polygon([((x + 4) * Z, (y + 4) * Z) for x, y in p], fill=v)
    def stroke(s, a, b, w, fa=0, fb=0, fl=2.6, vert=True):  # from a to b; the ends open into a foot, fa and fb wide on either side
        a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 40); L = np.hypot(*(b - a)); q = a + (b - a) * t[:, None]; waist = w / 2 - .25 * np.sin(t * np.pi); up = waist + fa * np.clip(1 - t * L / fl, 0, 1) ** 1.6; dn = np.maximum(up, waist + fb * np.clip(1 - (1 - t) * L / fl, 0, 1) ** 1.6)
        s.poly([(x - u, y) for (x, y), u in zip(q, dn)] + [(x + u, y) for (x, y), u in zip(q[::-1], dn[::-1])])
    def mask(s): a = np.asarray(s.im).reshape(TH + 8, Z, s.w + 8, Z).sum((1, 3)); return a > Z * Z * .5
def curve(pts, n=14):
    P_ = np.array([pts[0]] + list(pts) + [pts[-1]], float); o = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P_[-1]])
def tube(c, pts):                                           # x, y, width
    q = curve(pts); d = np.gradient(q[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1) * q[:, 2:] / 2; c.poly(np.concatenate([q[:, :2] + n, (q[:, :2] - n)[::-1]]))
def cutA(): c = Cut(26); c.stroke((12.6, -1), (4, 28), 2.5, 0, 2.6); c.stroke((12.2, -1), (20.6, 28), 5.6, 0, 2.4); c.poly([(11, 2), (12.2, -2.4), (14, 2)]); c.poly([(7, 18), (17, 18), (17, 20), (6.6, 20)]); return c
def cutS(): c = Cut(18); tube(c, [(15, 6.6, 1.6), (13.2, 2.2, 2), (9, 1, 2.4), (4.4, 3.2, 4.2), (4, 8, 5.4), (9, 13.2, 6), (13.8, 18, 5.6), (13.6, 23.6, 4.4), (8.6, 27, 2.4), (3.6, 25.4, 2), (1.6, 20.6, 1.6)]); c.poly([(16, .2), (16, 8.4), (13.4, 4)]); c.poly([(.8, 27.8), (.8, 19), (3.6, 24)]); return c
def cutH(): c = Cut(25); c.stroke((5, 0), (5, 28), 5, 2.4, 2.4); c.stroke((20, 0), (20, 28), 5, 2.4, 2.4); c.poly([(6, 12.9), (19, 12.9), (19, 15), (6, 15)]); return c
def cutE(): c = Cut(20); c.stroke((5, 0), (5, 28), 5, 2.4, 2.4); c.poly([(5, 0), (17.6, 0), (18, 6.6), (16.6, 6), (15, 2.2), (5, 2.2)]); c.poly([(5, 12.9), (13, 12.9), (14.4, 9.8), (14.4, 18), (13, 15), (5, 15)]); c.poly([(5, 25.8), (15.4, 25.8), (17.8, 21), (19.2, 20.4), (18.6, 28), (5, 28)]); return c
def cutN(): c = Cut(27); c.stroke((5, 0), (5, 28), 2.6, 2.4, 2.8); c.stroke((22.4, 0), (22.4, 29.4), 2.6, 2.8, 0); c.poly([(1.2, 0), (7.4, 0), (23.7, 22.6), (23.7, 30), (22, 29.4), (3.8, 4)]); return c
def cutL(): c = Cut(19); c.stroke((5, 0), (5, 28), 5, 2.4, 2.4); c.poly([(5, 25.8), (14.4, 25.8), (17, 20.4), (18.4, 19.8), (17.8, 28), (5, 28)]); return c
def cutU(): c = Cut(26); c.stroke((5, 0), (5, 20), 5, 2.4, 0); c.stroke((21, 0), (21, 20), 2.6, 2.8, 0); tube(c, [(5, 17, 5), (5.4, 21.6, 5), (8.4, 25.6, 4), (13, 27, 2.8), (17.6, 25.6, 2.5), (20.4, 21.6, 2.6), (21, 17, 2.6)]); return c
def cutM(): c = Cut(31); c.stroke((5, 0), (4, 28), 2.6, 1.6, 2.8); c.stroke((25.4, 0), (26, 28), 5.2, 1.8, 2.4); c.poly([(2.4, 0), (7.6, 0), (16.6, 21), (15, 27), (4.4, 3)]); c.poly([(23, 0), (26, 0), (26, 3), (15.6, 27), (14.2, 24)]); return c
CHIPS = [(0, 3.5, 27.5, 1), (0, 22.8, 28, 1), (1, 16, 1, 1), (1, 1, 20, 1), (2, 7.5, 0, 1), (2, 22.8, 20, 1), (2, 2, 28, 1), (3, 2.5, 9, 1), (3, 18, 1, 0), (3, 10, 25, 0), (4, 2, 0, 1), (4, 23, 30, 1), (4, 14, 9, 1), (5, 8.5, 0, 2), (6, 2, 1, 0), (6, 8, 27, 1), (7, 1, 28, 1), (7, 28.4, 12, 1), (7, 14, 27, 1)]
PITS = [(0, 18, 22, 2), (1, 9, 13, 3), (2, 19, 23, 3), (4, 17, 18, 3), (6, 4, 11, 2), (7, 26, 20, 3)]
CRACKS = [(2, [(3, 16), (5, 18), (4, 21), (7, 24)]), (3, [(3, 3), (5, 6), (4, 9)]), (7, [(27, 3), (25, 7), (26, 11)]), (0, [(14, 13), (16, 15), (15, 18)])]
FIRE = [(6.4, 0), (4.6, 4), (6, 8), (4.2, 12), (5.6, 16), (4.4, 20), (6, 24)]
                                                # filled by hand below: letter, x, y, size
def title(ember=True):
    gap = [1, 2, 2, 2, 2, 1, 1]; ms = [f().mask() for f in (cutA, cutS, cutH, cutE, cutN, cutL, cutU, cutM)]; adv = [26, 18, 25, 20, 27, 19, 26, 31]; W = sum(adv) + sum(gap) + 8; a = np.zeros((TH + 8, W), bool); who = np.zeros((TH + 8, W), int); x = 0; X = []
    for i, m in enumerate(ms): a[:, x:x + m.shape[1]] |= m; who[:, x:x + m.shape[1]][m] = i + 1; X.append(x + 4); x += adv[i] + (gap + [0])[i]
    for i, cx, cy, r in CHIPS: yy, xx = np.mgrid[0:TH + 8, 0:W]; a &= ~((np.abs(xx - X[i] - cx) + np.abs(yy - 4 - cy)) <= r)
    big = np.kron(a, np.ones((6, 6))) > 0; D = nd.gaussian_filter(nd.distance_transform_edt(big), 2.2); gy, gx = np.gradient(D); f = lambda g: g.reshape(a.shape[0], 6, a.shape[1], 6).mean((1, 3)); gx, gy = f(gx), f(gy); lit = gx * .75 + gy * .65       # uphill from the left and from above = turned to the light
    lv = np.where(lit > .14, 3, np.where(lit < -.16, 1, 2)) * a; lv = np.where(a, lv, 0)
    for _ in range(2):                                      # clean facets: a dot goes with most of those round it
        n = np.stack([nd.convolve((lv == q).astype(int), np.ones((3, 3), int), mode='constant') for q in (1, 2, 3)]); best = n.argmax(0) + 1; own = np.take_along_axis(n, np.maximum(lv - 1, 0)[None], 0)[0]; lv = np.where(a & (own < 4), best, lv)
    o = np.zeros(a.shape + (4,), 'u1'); b = nd.binary_dilation(a, np.ones((3, 3))); o[b] = P['k']; o[np.roll(b, 1, 0) & ~b] = P['k']; yy, xx = np.mgrid[0:TH + 8, 0:W]
    for q, c in ((1, 'b'), (2, 'w'), (3, 'h')): o[a & (lv == q)] = P[c]
    o[a & (lv == 1) & (yy > 20)] = P['s']; o[a & (lv == 2) & (yy > 24)] = P['b']; o[a & (lv == 3) & (yy > 22)] = P['w']
    def put(i, x, y, c): X_, Y_ = int(round(X[i] + x)), int(round(y + 4)); (0 <= Y_ < TH + 8 and a[Y_, X_]) and o.__setitem__((Y_, X_), P[c])
    def walk(pts):
        seen = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) + 1)
            for t in np.linspace(0, 1, n + 1): q = (round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)); q in seen or seen.append(q)
        return seen
    for i, x, y, n in PITS: [put(i, x + dx, y + dy, 's') for dx, dy in ((0, 0), (1, 0), (0, 1))[:n]]
    for i, l in CRACKS: [put(i, x, y, 'd') for x, y in walk(l)]
    if ember:                                               # one letter has broken, and there is still fire in it
        l = walk(FIRE); [put(5, x + 1, y, 'o') for x, y in l if 2 < y < 20]; [put(5, x, y, 'r' if y > 21 else 'o' if y > 17 or y < 2 else 'y') for x, y in l]
        for x, y, c in ((7, -2, 'o'), (9, -4, 'y')): o[y + 4, int(X[5] + x)] = P[c]
    return o, a, X, who
# ---- plates and frames ----
def pic(rows): rows = rows.strip('\n').split('\n'); w = max(map(len, rows)); a = np.zeros((len(rows), w, 4), 'u1'); [a.__setitem__((y, x), P[c]) for y, r in enumerate(rows) for x, c in enumerate(r) if c in P]; return a
PL = 24
def plate(state):                                           # 27 wide: 12 of left end, 3 that repeat, 12 of right end; 24 high
    top, side, low, face, face2, riv, riv2 = dict(normal=('s', 'd', 'd', 'p', 'f', 's', 'd'), chosen=('y', 'o', 'r', 'e', 'E', 'h', 'o'), pressed=('o', 'r', 'r', 'k', 'e', 'y', 'r'), disabled=('q', 'q', 'q', 'p', 'p', 'q', 'q'))[state]
    w, h = 27, PL; o = np.zeros((h, w, 4), 'u1'); yy, xx = np.mgrid[0:h, 0:w]; dx = np.minimum(xx, w - 1 - xx); d0 = 1 if state == 'pressed' else 0; y0, y1 = 1 + d0, h - 3 + d0; dy = np.minimum(yy - y0, y1 - yy); ins = lambda n: (dx >= n) & (dy >= n) & ~((dx < 3 + n) & (dy < 3 + n))
    under = ins(0); under |= np.roll(under, 1, 0) if state != 'pressed' else False; o[under] = P['k']; r = ins(1) & ~ins(2); f = ins(2); o[r] = P[side]; o[r & (yy == y0 + 1)] = P[top]; o[r & (yy == y1 - 1)] = P[low]; o[f] = P[face]; o[f & (yy < y0 + (8 if state == 'chosen' else 4)) & (state != 'pressed')] = P[face2]; o[f & (yy > y1 - 5) & (state == 'pressed')] = P[face2]
    for x in (3, w - 4):
        for y in (y0 + 3, y1 - 3): o[y, x] = P[riv]                              # a nail in each corner
    return o
SKULL = ["""
...r.........
...or..r.....
..roo.ro.....
..oyoroo.....
..ohyyor.....
..kwwwwkk....
.kwwwwwwbkk..
.kwkkwwwwbbk.
.kbkkwwbbbbbk
.kkbbwbkkkbsk
..kkskk...ksk
....k......k.""", """
..r..........
..ro..r......
...oroo......
..royoo.r....
..oyhyor.....
..kwwwwkk....
.kwwwwwwbkk..
.kwkkwwwwbbk.
.kbkkwwbbbbbk
.kkbbwbkkkbsk
..kkskk...ksk
....k......k."""]
def frame():                                                # 51 x 51: corners 24, 3 that repeat. Iron, and in the corners a claw of bone that grows thin along it
    n = 51; c = 24; o = np.zeros((n, n, 4), 'u1'); yy, xx = np.mgrid[0:n, 0:n]; d = np.minimum(np.minimum(xx, n - 1 - xx), np.minimum(yy, n - 1 - yy)) - 2
    for v, q in ((0, 'k'), (1, 'd'), (2, 'q'), (3, 'k')): o[d == v] = P[q]
    o[d > 3] = P['p']; o[d == 6] = P['q']
    q = np.zeros((c, c), '<U1')
    for t in range(2, 21):                                  # along the upper arm
        w = 4 if t < 7 else 3 if t < 12 else 2 if t < 17 else 1
        for k in range(-1, w + 1): q[2 + k if k >= 0 else 1, t] = 'k' if k in (-1, w) else 'w' if k == 0 else 'b' if k < w - 1 or w < 3 else 's'
    q[2, 21] = 'k'; a = np.where(q != '', q, q.T); a[2:6, 2:6] = [list('wwwb'), list('wbbb'), list('wbbs'), list('bbss')]; a[1, 1:7] = 'k'; a[1:7, 1] = 'k'; a[6, 6] = 'k'; a[7, 6] = a[6, 7] = 'k'; a[0, 0:3] = list('wbk'); a[1, 0:3] = list('bbk'); a[2, 0:2] = list('kk'); a[1, 1] = 'b'; a[2, 2] = 'w'
    m = a != ''; col = np.zeros((c, c, 4), 'u1'); [col.__setitem__((y, x), P[a[y, x]]) for y, x in np.argwhere(m)]
    for fy in (0, 1):
        for fx in (0, 1): s_ = o[::-1 if fy else 1, ::-1 if fx else 1]; s_[:c, :c][m] = col[m]
    return o
def rule():                                                 # under a heading
    w = 121; o = np.zeros((7, w, 4), 'u1'); o[3, 6:-6] = P['d']; o[3, 20:-20] = P['s']; o[3, 38:-38] = P['b']; o[:, 57:64] = 0; o[:, 54:67] = pic("""
......k......
.....kok.....
k...koyrk...k
bsk.kyhok.ksb
k...koork...k
.....krk.....
......k......"""); return o
def grow(a, w, h, l, t, r, b):                              # by slices; what lies between is repeated
    ix = lambda n, N, p, q: np.r_[np.arange(p), p + np.arange(N - p - q) % (n - p - q), np.arange(n - q, n)]; return a[ix(a.shape[0], h, t, b)][:, ix(a.shape[1], w, l, r)]
def plates():
    S = {f'plate_{k}': (plate(k), [12, 0, 12, 0]) for k in ('normal', 'chosen', 'pressed', 'disabled')}; S.update(frame=(frame(), [24] * 4), mark_0=(pic(SKULL[0]), None), mark_1=(pic(SKULL[1]), None), rule=(rule(), None)); x = y = row = 0; items = []; W = 128; o = np.zeros((128, W, 4), 'u1')
    for n, (a, sl) in S.items():
        h, w = a.shape[:2]
        if x + w > W: x, y, row = 0, y + row + 1, 0
        o[y:y + h, x:x + w] = a; items.append(dict(name=n, x=x, y=y, w=w, h=h, **(dict(slice=sl) if sl else {}))); x += w + 1; row = max(row, h)
    Image.fromarray(o[:y + row]).save(f'{H}/plates.png', optimize=True); json.dump(dict(about='x, y from the upper left. slice: left, top, right, bottom; the middle is repeated (tiled) or stretched, it is flat. Plates are 24 high and only grow in width. mark_0, mark_1: the skull beside the chosen word, 180 ms each.', items=items), open(f'{H}/plates.json', 'w'), indent=0); return S
if __name__ == '__main__': sheets(); plates(); Image.fromarray(title()[0]).save(f'{H}/title.png')
