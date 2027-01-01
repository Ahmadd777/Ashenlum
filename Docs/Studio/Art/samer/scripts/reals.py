# What the real screens showed: the lit house behind the hearth, the fall, ropes that ended in the air, too many equal ropes.   python3 reals.py   -> Town/*.png
# Run after town.py and branch.py. It starts from the pictures they write.
import os, sys, json; sys.dont_write_bytecode = True
import town as T; from dots import *
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(HERE); OUT = f'{ART}/Town'; D = 16
FAR, FARL = hx('55323e'), hx('7c4c4e')                    # ropes nobody uses: the colours of the town behind
H = T.HOUSE
def rgba(n): return np.asarray(Image.open(f'{OUT}/{n}.png').convert('RGBA')).copy()
def out(a, n): a[a[..., 3] == 0] = 0; Image.fromarray(a).save(f'{OUT}/{n}.png', optimize=True)
def quiet(a, xs, up=230):                                # the ropes of a house: two dots wide, far colours. What he stands on stays as it is
    m = a[..., 3] > 0; body = nd.binary_dilation(nd.binary_opening(m, np.ones((5, 5))), np.ones((3, 3))); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; q = m & ~body & (yy < up - 16); a[q, :3] = FAR
    for x in xs:
        end = next(y for y in range(a.shape[0]) if body[y, x] and m[y, x - 6] and m[y, x + 6]); a[:end, x - 1, 3] = 0; a[:end, x - 1:x + 3][~m[:end, x - 1:x + 3]] = 0; a[:end, x:x + 2] = (*FAR, 255); k = np.arange(end) % 6 < 3; a[:end, x][k] = (*FARL, 255)
    return a
# ---- 1: THE LIT HOUSE. The stone wings of the hearth stand before it, 75 dots high. So the roof goes up by UP, the wall behind them is calm and light, and the one lit window looks out between the wing tips
UP = 48; WX, WY = 83, 169
def lit_house():
    T.OUT = '/tmp/s/lit'; os.makedirs(T.OUT, exist_ok=True); T.house('house_lit', 'wicker', 45, 58, 128, lit=True); old = np.asarray(Image.open('/tmp/s/lit/house_lit.png').convert('RGBA')); T.OUT = OUT
    pal = {hx(c): i for i, c in enumerate(H)}; o = A([[pal[tuple(p[:3])] if p[3] else -1 for p in r] for r in old]); s = Dots(152, 290, H, None, False); x, y = s.xx, s.yy; mid, up = 76, 230; u = (x - mid) / 45.
    s.a[up:] = o[up:]; post = (y < up) & (y >= up - 15) & ((x < 18) | (x > 133)); s.a[post] = o[post]
    for a, b in (((12, up), (mid, 0)), ((14, up + 2), (mid, 0)), ((138, up + 2), (mid, 0))): s.line([a, b], 1, 1, (y < up) & (s.a < 0))
    b = 186; P = [(mid - 57.6, b + 3), (mid - 22.5, 157), (mid, 138), (mid + 22.5, 157), (mid + 57.6, b + 3)]; roof = (s.M(P) | ((y >= b + 2) & (y < b + 16) & (np.abs(x - mid) < 57))) & (o >= 0) & (y < 201); straw = roof & ((y < b + 4) | (np.abs(u) > .99) | ~nd.binary_dilation(o == 0, np.ones((9, 1))) | (o != 0))
    wall = (np.abs(x - mid) < 45) & (y >= b - UP) & (y < up); s.put(wall, 4); s.put(wall & (u > .80), 3); s.put(wall & (u > .93), 2)
    # laid straw: only where no wing stands before it, and only long quiet lines
    bow = np.round(5 * (1 - u ** 2))
    for j, yy in enumerate(range(b - UP - 4, up, 12)): g = wall & (y - yy - bow == 0) & ((u < -.72 + .1 * (j % 3)) | (u > .62 - .08 * (j % 2))); s.put(g, 3); s.put(g & (u > .80), 2)
    for r, c in ((31, 5),): s.put(wall & (np.hypot(x - WX, (y - WY) * .92) < r), c)
    # the window: a ring of wood, and she who is still awake
    d = np.hypot(x - WX, y - WY); s.put(d < 18, 2); s.put((d < 18) & (d > 16) & (x + y < WX + WY), 6); hole = d < 15.4; s.put(hole, 10); s.put(hole & (y < WY + 4) & (np.abs(x - WX + 2) < 12), 11); s.put(hole & (np.abs(x - WX - 9) < 1), 2); s.put(hole & (np.abs(y - WY + 5) < 1), 2)
    q = s.M(sp([(WX - 9, WY + 17), (WX - 7, WY + 6), (WX - 2, WY + 2), (WX + 4, WY + 7), (WX + 6, WY + 17)], 6)) & hole; s.put(q, 1); s.put(s.O(WX - 3, WY - 1, 4.4, 4.6) & hole, 1); s.poly([(WX - 6, WY - 2), (WX - 11, WY + 3), (WX - 4, WY + 2)], 1, hole)
    k = (np.abs(x - WX) < 20) & (y >= WY + 16) & (y < WY + 20); s.put(k, 3); s.put(k & (y == WY + 16), 6); s.put(k & (y == WY + 19), 1)
    # the roof, as it was, lifted; under it one clear shadow
    r2 = s.move(roof, 0, -UP); eave = s.move(r2, 0, 3) & wall & ~r2 & (y > b - UP) & (y < b - UP + 20) & ~(hole | (d < 18)); s.put(eave, 1); sh = r2; v = np.roll(o, -UP, 0); keep = sh & ~((v == 0) & (y > b - UP + 3)) ; s.a[keep] = v[keep]; gone = sh & ~keep; s.put(gone, 1)
    s.put(post & (s.a == 1), 2); s.clean(4, 1)
    a = np.asarray(s.image()).copy(); return quiet(a, (mid,))
def houses():
    for n, xs in (('house_torn', (72,)), ('house_wicker', (76,)), ('house_clay', (68,))): out(quiet(rgba(n), xs), n)
    out(lit_house(), 'house_lit')
    a = quiet(rgba('market'), (84, 214)); a[:26] = 0; s = Dots(296, 290, H, None, False); Y = 20                # the two houses of the market hang from one yoke, and the yoke from one rope
    m = s.M(sp([(66, Y + 3), (100, Y), (148, Y - 2), (196, Y), (230, Y + 3)], 8) + sp([(230, Y + 7), (196, Y + 6), (148, Y + 5), (100, Y + 6), (66, Y + 7)], 8)); s.put(m, 2); s.put(m & ~s.move(m, 0, 1), 4); s.put(m & ~s.move(m, 0, -1), 1); s.put(m & (s.xx % 31 < 1) & (s.yy % 3 > 0), 1)
    for x in (84, 148, 214): q = (np.abs(s.xx - x) < 4) & nd.binary_dilation(m, np.ones((3, 1))); s.put(q, 3); s.put(q & (s.xx % 3 == 0), 1)
    b = np.asarray(s.image()); z = np.zeros_like(a); d = Image.new('1', (296, 290)); g = ImageDraw.Draw(d); [g.line(p, fill=1) for p in (((148, 0), (84, Y)), ((148, 0), (214, Y)))]; z[np.asarray(d)] = (*FAR, 255); z[:Y, 148:150] = (*FAR, 255); z[:Y, 148][np.arange(Y) % 6 < 3] = (*FARL, 255); z[Y:] = 0
    for x in (84, 214): a[Y:28, x:x + 2] = (*FAR, 255)
    for x0, x1 in ((14, 84), (282, 214)): [a.__setitem__((yy, round(x1 + (x0 - x1) * yy / 232.)), (*FAR, 255)) for yy in range(Y + 4, 28)]
    for l in (z, b): k = l[..., 3] > 0; a[k] = l[k]
    out(a, 'market')
# ---- 2: THE FALL. d: units under the middle line of the picture (throat.py: above = 36)
def fall():
    import branch as B
    im = np.asarray(Image.open('/root/real/cur/Assets/Sprites/Pixel/Places/Throats/Emberfall_Town.png').convert('RGBA')) if os.path.exists('/root/real/cur') else np.asarray(Image.open(f'{B.ROOT}/Assets/Sprites/Pixel/Places/Throats/Emberfall_Town.png').convert('RGBA'))
    h, w_ = im.shape[:2]; PAL = ['07060a'] + '10161a 1b252b 2d3c43 435860 3a2622 64362a 96502f c4713c'.split() + B.BK; s = Dots(w_, h, PAL, 0, False); d = s.yy / D - 36 + .5 / D; X = lambda v: (v + 24) * D; Y = lambda v: (v + 36) * D; B.w.size(w_, h); noise = B.w.noise; cl = lambda q: .55 * noise(23, 2, q) + .3 * noise(9, 2, q + 1) + .15 * noise(4, 1, q + 2); un = lambda n: (n - n.min()) / (n.max() - n.min()); rise = lambda a, b: np.clip((d - a) / (b - a), 0, 1)
    # roots that reached into the shaft and found nothing. Under each lies a thin light from below: nobody knows yet of what
    R = ((-1, -35.4, 9, -2.6, -27.0, 15, 1), (1, -34.2, 10, 3.4, -29.4, 9, 2), (1, -31.8, 11, 1.3, -22.0, 16, 3), (-1, -30.2, 8, -3.0, -24.6, 7, 4), (-1, -28.0, 11, -1.1, -18.6, 14, 5), (1, -26.2, 8, 3.2, -20.6, 7, 6), (1, -24.0, 10, 2.0, -17.3, 10, 7), (-1, -22.6, 8, -3.3, -17.8, 6, 8))
    broken = un(cl(31)); far = np.abs(s.xx - X(0)) / D + 2.6 * (broken - .5)
    for i, (sd, y0, x0, x1, y1, wd, seed) in enumerate(R):
        r = np.random.default_rng(seed); L = y1 - y0; n_ = 9; q = []
        for j in range(n_):
            f = j / (n_ - 1); cx = sd * x0 * (1 - f) ** 1.7 + x1 * (1 - (1 - f) ** 1.7); cy = y0 + L * f ** 1.5; w0 = .42 * (0 < j < n_ - 1); q.append((X(cx + r.uniform(-w0, w0)), Y(cy + r.uniform(-w0, w0) * .7)))
        main = sp(q, 8); n = len(main); m = s.S(main, [wd, wd * .8, wd * .62, wd * .42, wd * .28, 1.7]); hair = np.zeros_like(m)
        for f in np.linspace(.3, .88, 3 + (wd > 9) * 2): a = main[int(n * f)]; g = (1 if r.random() > .45 else -1) * r.uniform(.3, 1.3); l = r.uniform(.9, 2.6) * (1.2 - f * .5); e = (a[0] + g * D, min(Y(-17.1), a[1] + l * D)); hair |= s.S(sp([a, (a[0] + g * D * .7, a[1] + l * D * .3), e], 8), [max(1.7, wd * .25 * (1.1 - f)), 1.7, 1])
        m = (m | hair) & (s.yy < Y(-17)); body = 3 if i in (0, 2) else 2; s.put(nd.binary_dilation(m, np.ones((3, 3))) & (far < 7), 0); s.put(m, body); s.put(m & ~s.move(m, 0, 2) & ~hair & (far < 6), body + 1); s.put(m & (far > 6.0), 2); s.put(m & (far > 7.2), 1); s.put(m & (far > 8.6), 0)
        rim = m & ~s.move(m, 0, -1) & (far < 6.4); s.put(rim, 5); wob = .5 * np.sin(s.xx / 9.); [s.put(rim & (d + wob > a), c) for a, c in ((-31, 6), (-26.5, 7), (-21.5, 8))]; lo = m & ~s.move(m, 0, -3) & ~rim & ~hair & (far < 5) & (d > -25); s.put(lo, 6)
    s.put(d > -17, 0)
    # the wood. First single warm dots, then the plates of the bark, then the edge of the hole
    k0 = len(PAL) - len(B.BK); top = 44 * D; wood = np.zeros((h, w_), 'i2'); t, _ = B.bark(round(16.5 * D - w_ / 2), (72 - 134) * D + top, np.ones((h - top, w_), bool), False); wood[top:] = t; n2 = un(cl(11)); yy = (d - 26) * D; hw = 4 - np.clip((d - 18) / 7.5, 0, 1); e = np.abs((s.xx + .5) / D - 24 - .5 * np.sin(yy / 19.) * rise(18, 22)); hole = e < hw
    on = (n2 < rise(10.2, 19.5) ** .8 * 1.05) & (d > 10); l, n = nd.label(on); on &= np.bincount(l.ravel())[l] > 14
    q = on & ~hole; s.a[q] = k0 + np.minimum(wood[q], 8); early = q & (d < 15.5); s.put(early & (wood >= 2) & (wood < 7), k0 + 3); r = np.random.default_rng(4)
    for i in range(46): a, b = r.uniform(0, w_), Y(10.1 + 5 * r.random() ** .8); z = (np.abs(s.xx - a) < 1.2) & (np.abs(s.yy - b) < .8) & ~hole & (d > 10); s.put(z, k0 + (4 if i % 3 else 5))
    s.put(on & hole, k0 + 16)                            # as dark as the way in branch_0 begins: the light comes up that one
    rim = ~hole & (e < hw + 2.2 / D); s.put(rim & (n2 < rise(11.5, 17.5) * 1.02), k0 + 4); s.put(rim & (n2 < rise(17, 23) * 1.02), k0 + 5)
    # somebody's tray at the side of the hole, half behind the wood, and its rope
    tr = np.asarray(Image.open(f'{OUT}/tray.png').convert('RGBA')); tl = tr[..., :3].astype(float) @ A([.299, .587, .114]) / 2.55; cx = round(X(3.5)); ty = round(Y(11)); m = np.zeros((h, w_), bool); z = np.zeros((h, w_)); m[ty:ty + 80, cx - 26:cx + 26] = tr[..., 3] > 0; z[ty:ty + 80, cx - 26:cx + 26] = tl; m &= hole; s.put(m, k0 + 12); s.put(m & (z > 15), k0 + 4); s.put(m & (z > 46), k0 + 5); s.put(m & (z > 64), k0 + 6)
    line = (np.abs(s.xx - cx + .5) < 1) & (d > 10) & (d <= 11.05) & hole; s.put(line, k0 + 4); s.put(line & (d < 10.5) & (s.yy % 4 < 2), 0)
    x = X(-2.4); z = (np.abs(s.xx - x) < 1.1) & (d > 11) & (d < 16); s.put(z, k0 + 12); s.put(z & (s.yy % 6 < 3) & (s.xx < x), k0 + 5); s.put(z & (d < 12) & (s.yy % 4 < 2), 0); q = (np.abs(s.xx - x) < 3) & (np.abs(d - 15.9) < .22); s.put(q, k0 + 5); [s.line([(x, Y(16.05)), (x + a, Y(16.05) + 7)], k0 + 4, 1) for a in (-3, 0, 3)]
    s.put((d > -17) & (d < 10), 0); a = np.asarray(s.image()).copy(); op = (im[..., 3] > 0) | ((s.a > 0) & (d < -17)); a[~op] = 0; os.makedirs(f'{OUT}/throats', exist_ok=True); out(a, 'throats/Emberfall_Town')
# ---- 3 and 4: THE ROPES. und() of town.py with 66.2 in place of 64.2: now every top lies behind the bark
HATCH = (113.6, 117.4); und = lambda x: 69.9 if 133 < x < 171 else 60.8 if HATCH[0] < x < HATCH[1] else float(np.interp(x, (96, 104), (66.2, 58.2)))
STAND = ((121.5, 40.5), (116., 45.5), (122., 50.5), (115.5, 55.5), (100.2, 57.), (80.5, 9.), (45.5, 20.), (50.5, 25.), (46.3, 29.8), (26.5, 38), (22.3, 27.), (134.6, 55.8), (169.4, 55.8))
def ropes():
    book = json.load(open('/root/real/cur/Tools/art/pixel/place_Town.json')); P = []; BELL = {54, 55.8, 76, 98.5, 28.5}
    for p in book['pieces']:
        if not p['file'].startswith('hang_'): continue
        x, y = p['at'][0] + 1 / D, p['at'][1]; house = any(abs(x - c) < .01 and abs(y - t) < .01 for c, t in ((36.5, 27.375), (66.5, 28.875), (88.5, 48.375), (62, 50.375), (36, 47.375), (113, 50.875))); deco = house or any(abs(x - b) < .01 for b in BELL); P.append((p['file'], x, y, deco))
    P += [(None, 56.06, 41., True), (None, 108.06, 48., True), (None, 78.6, 44., False)]                  # the free ends of two washing lines, and the left rope of the lift, which ended beside its wheel
    L_ = lambda x, y: int((und(x) - y) * D + 1e-6); D_ = {L_(x, y) for _, x, y, d in P if d}; U = {L_(x, y) for _, x, y, d in P if not d}; assert not D_ & U, D_ & U; rows = []
    for f, x, y, deco in P:
        L = L_(x, y); i = np.arange(L); a = np.zeros((L, 3, 4), 'u1')
        if deco: a[:, 1:] = (*FAR, 255); a[i % 6 < 3, 1] = (*FARL, 255)
        else: a[:] = (*hx(H[0]), 255); a[i % 6 < 4, 0, :3] = hx(H[3]); a[i % 6 >= 4, 0, :3] = hx(H[1]); a[(i + 3) % 6 < 2, 1, :3] = hx(H[2])
        out(a, f'hang_{L}'); rows.append(dict(was=f, file=f'hang_{L}', at=[round(x - 1 / D, 4), y], order=-9, follow=0., used=not deco))
    a = rgba('bell'); m = (a[..., 3] > 0) & (np.arange(94)[:, None] < 68); a[m, :3] = FAR; out(a, 'bell')
    n = rgba('near_dark') ; dark = []
    for i, (x, y, h) in enumerate(((26.5, 45.875, 384), (68.5, 42.875, 440), (106.5, 19.875, 736)), 1): a = np.concatenate([np.repeat(n[:1], h - 226, 0), n]); out(a, f'near_dark_{i}'); dark.append(dict(was='near_dark', file=f'near_dark_{i}', at=[x, y], order=50, follow=-.16))
    json.dump(dict(ropes=rows, near=dark, roof=dict(name='roof house_lit 62.0', add=[0, UP / D])), open(f'{OUT}/ropes.json', 'w'), indent=1); return rows
if __name__ == '__main__': T.OUT = OUT; T.houses(); T.market(); houses(); fall(); [print(r) for r in ropes()]
