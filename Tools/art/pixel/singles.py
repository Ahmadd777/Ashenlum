# Pictures that are files of their own: the hearth, the boss gate, the traveller, walls that break, thorns, what is thrown.      py -3 singles.py
#   -> Assets/Sprites/Pixel/Things/One/<name>.png and Tools/art/pixel/sheets/Singles.json: which old file each one lies over, how many dots are one unit, where its foot point is.
from things import *
from PIL import Image, ImageDraw
ONE = f'{OUTT}/One'; LIST = []
def put(name, a, fx, fy, over=None, ppu=16.): os.makedirs(ONE, exist_ok=True); Image.fromarray(a).save(f'{ONE}/{name}.png', optimize=True); LIST.append(dict(name=name, over=over or '', ppu=ppu, px=fx / a.shape[1], py=1 - fy / a.shape[0]))
st = C('101118 1e212b 343945 545b67 818a92 bcc4c4')

def hearth(heat):                                        # two wings of stone round a bowl of ash, few feathers and big ones. heat 0..1: his fire climbs through them
    w, h, cx, by = 128, 84, 62, 79; sc = Image.new('L', (w * 4, h * 4)); lay = np.full((h, w), -1.); yy, xx = np.mgrid[0:h, 0:w]     # lay: a tone between 0 and 1, colours only at the end
    def shape(p): im = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in p], fill=255); return np.asarray(im.resize((w, h), Image.BOX)) > 127
    warm = np.zeros((h, w))
    def feather(s, u, tall):
        a = -np.pi / 2 + s * (.10 + 1.04 * u); l = tall * (1 - .52 * u); o = np.array([cx + s * (17 + 7 * u), by - 5 - 6 * (1 - u)]); m = o + l * .55 * np.array([np.cos(a + s * .16), np.sin(a + s * .16)]); t = m + l * .47 * np.array([np.cos(a - s * .20), np.sin(a - s * .20)]); q = 4.4 - 1.1 * u; e = (t - m) / np.hypot(*(t - m)); n = np.array([-e[1], e[0]]); k = shape([o - (q * .7, 0), m - n * q, t - n * q * .7 - e * 5, t, t + n * q * .7 - e * 6, m + n * q, o + (q * .7, 0)])
        d = (xx - m[0]) * n[0] + (yy - m[1]) * n[1]; lit = d * (1 if n[0] < 0 or n[1] < 0 else -1); lay[k] = .40; lay[k & (d * np.sign(-n[1] if abs(n[1]) > .3 else -n[0]) > q * .25)] = .60; r = k & ~np.roll(k, 1, 0); lay[r] = .74 if s < 0 else .62; b = k & ~(np.roll(k, -1, 0) & np.roll(k, -s, 1)); lay[b] = .16; inner = k & ~np.roll(k, s, 1); warm[k] = 0; warm[inner] = 1 - u * .8
    [feather(-1, u, 62) for u in np.linspace(1, 0, 7)]; [feather(1, u, 49) for u in np.linspace(1, 0, 7)]
    base = shape([(4, by + 3), (12, by - 2), (30, by - 5), (94, by - 5), (112, by - 2), (122, by + 3)]); lay[base] = .30; lay[base & ~np.roll(base, 1, 0)] = .58; lay[base & (yy >= by + 1)] = .12; warm[base] = 0
    for x in (20, 36, 88, 104): lay[by - 3:by + 1, x] = .10
    bowl = shape([(cx - 20, by - 12), (cx - 14, by - 1), (cx + 14, by - 1), (cx + 20, by - 12)]); lay[bowl] = .34; lay[bowl & (xx < cx - 8)] = .48; lay[bowl & (xx > cx + 7)] = .20; warm[bowl] = 0; lip = shape([(cx - 21, by - 14), (cx + 21, by - 14), (cx + 21, by - 10.6), (cx - 21, by - 10.6)]); lay[lip] = .62; lay[lip & (yy > by - 12)] = .26; ash = shape([(cx - 16, by - 14), (cx - 9, by - 16), (cx + 9, by - 16), (cx + 16, by - 14)]); lay[ash] = .5; warm[lip | ash] = 0
    P = C('0b0c12 191c24 2b303a 414854 5c656f 7f8990 a6adac c9ccc2'); a = np.zeros((h, w, 4), 'u1'); on = lay >= 0; a[on, :3] = P[np.clip((lay[on] * 8).astype(int), 0, 7)]; a[on, 3] = 255; far = np.hypot((xx - cx) / 56., (yy - by + 8) / 62.); f = heat * 1.25 - far
    if heat > 0:                                         # the sides that look at the fire catch it, the nearest first
        e = on & (warm > .15) & (f > 0); a[e & (f > 0), :3] = C('7c2a16')[0]; a[e & (f > .30), :3] = C('d0581c')[0]; a[e & (f > .62), :3] = C('ffb03c')[0]; a[ash & on, :3] = C('4a2a22 c23c16 ffb03c')[min(2, int(heat * 3))]; g = lip & (yy <= by - 13) & on; a[g, :3] = (a[g, :3] * (1 - .6 * heat) + C('ffb03c')[0] * .6 * heat).astype('u1')
    return a
for i in range(10): put(f'hearth_{i}', hearth(i / 9.), 62, 13, f'Assets/Sprites/World/checkpoint/Checkpoint000{i}.png')

def bossgate(k):                                         # black iron feathers that fall shut. 0, 1: coming down, 2: shut, 3: drawn up again
    d = Dots(32, 128); cx, top = 16, 6; l = (51, 82, 108, 0)[k]; off = 0 if k < 3 else -86; l = l or 108
    for i, (x, w, q) in enumerate(((-5.4, 3.4, .92), (5.4, 3.4, .95), (0, 4.2, 1.))): L_ = l * q; y0 = top + off; d.flat([(cx + x - w * .5, y0), (cx + x - w, y0 + L_ * .25), (cx + x - w * .9, y0 + L_ - 14), (cx + x, y0 + L_), (cx + x + w * .9, y0 + L_ - 14), (cx + x + w, y0 + L_ * .25), (cx + x + w * .5, y0)], 'iron', 2.4, amb=.04, add=-.10); d.crease([(cx + x, y0), (cx + x, y0 + L_ - 4)], .7, .3); [d.crease([(cx + x, y0 + j), (cx + x + s * w, y0 + j - 5)], .5, -.22) for j in range(12, int(L_) - 6, 9) for s in (-1, 1)]
    if k >= 2: [d.flat([(cx - 10, top + off + y), (cx + 10, top + off + y), (cx + 10, top + off + y + 5), (cx - 10, top + off + y + 5)], 'iron', 1.6, amb=.12) or d.bone((cx, top + off + y + 2.5), (cx, top + off + y + 2.5), 1.6, 1.6, 'fire', amb=.4) for y in (14, 52, 84)]
    return tint(d.done(), iron=C('08080d 12131b 20222e 363a4a 5d6478 9aa2b0'))
for i in range(4): put(f'bossgate_{i}', bossgate(i), 16 + 11.7, 6 + 58.7, f'Assets/Sprites/World/Gate/gate000{i}.png')

def traveller(k):                                        # an old bird on the road, everything he owns on his back
    d = Dots(64, 100); y = (0, .5, 1)[k]; x = 28; d.bone((52, 34), (46, 98), 1.3, 1.2, 'wood', amb=.12); d.tube([(52, 34), (54, 31), (57, 33), (57, 38)], 1.1, 'wood', amb=.14)
    [d.tube([(x + q, 78), (x + q * 1.2 + 1, 88), (x + q * 1.1, 97)], [2.2, 1.6, 1.3], 'bone', amb=.02, add=-.12) or d.flat([(x + q - 3, 99), (x + q, 96), (x + q + 7, 99)], 'bone', 1, amb=.05, add=-.1) for q in (-5, 5)]
    d.bone((13, 38 + y), (14, 50 + y), 9, 10, 'rag', amb=.08); d.crease([(5, 44 + y), (22, 47 + y)], .8, -.3); d.bone((8, 30 + y), (19, 29 + y), 3, 3, 'wood', amb=.14)
    d.flat([(20, 29 + y), (13, 52 + y), (9, 78), (14, 74), (17, 86), (22, 77), (27, 88), (32, 77), (37, 85), (40, 73), (44, 77), (41, 52 + y), (36, 30 + y)], 'cloak', 7, amb=.14); [d.crease([(q, 40 + y), (q - 2, 80)], .8, -.2) for q in (20, 27, 34)]; d.flat([(17, 34 + y), (28, 40 + y), (39, 33 + y), (37, 27 + y), (19, 27 + y)], 'rag', 3, amb=.12)
    d.bone((36, 42 + y), (45, 50 + y), 4, 3, 'cloak', amb=.18); d.bone((45, 50 + y), (49, 49 + y), 2.4, 2, 'bone', amb=.05, add=-.1)
    d.bone((29, 21 + y), (31, 22 + y), 8, 7.4, 'feather' if 'feather' in KEYS else 'ash', amb=.04, add=-.1); d.flat([(35, 19 + y), (43, 22 + y), (51, 31 + y), (42, 29 + y), (35, 28 + y)], 'bone', 2, amb=.12); d.bone((34, 21 + y), (34, 21 + y), 1.6, 1.6, 'fire', amb=.8, shade=0)
    d.flat([(8, 17 + y), (20, 13 + y), (21, 5 + y), (27, 0 + y), (25, 6 + y), (36, 12 + y), (52, 17 + y), (38, 18.6 + y), (22, 19 + y)], 'cloak', 3.4, amb=.18); d.crease([(20, 13 + y), (36, 13 + y)], 1, .22)
    ly = 40 + (0, 1, 0)[k]; d.flat([(54, ly), (60, ly), (61, ly + 3), (53, ly + 3)], 'iron', 1, amb=.2); d.flat([(54, ly + 3), (60, ly + 3), (60, ly + 11), (54, ly + 11)], 'fire', 1.6, amb=.75, shade=0); d.flat([(53, ly + 11), (61, ly + 11), (60, ly + 13), (54, ly + 13)], 'iron', 1, amb=.2); return tint(d.done(), cloak=C('0d0b14 1b1826 2f2a3e 4a4460 6f6886 a29bb0'))
for i in range(3): put(f'traveller_{i}', traveller(i), 26, 52, f'Assets/Sprites/NPC/npc000{i}.png')

def wall(k):                                             # an old wall with a light behind it: whole, cracked through, nearly gone
    T = themes.of('Start'); r = np.random.default_rng(4); m = np.zeros((130, 56), bool); m[2:126, 2:52] = True; H, W = m.shape; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum(xx - 2, 51 - xx); m &= e >= np.round(1.6 * noise(H, W, 9, r)); path = 62 + 7 * np.sin(np.arange(W) / 7.) + 3 * r.normal(0, 1, W).cumsum() / 4
    if k == 1: m &= ~(np.abs(yy - path[None]) < 2.4)
    if k == 2: m &= ~((np.abs(yy - path[None]) < 8 + .5 * np.abs(xx - 27)) | ((yy < 40) & (xx < 14 - yy * .2)) | ((yy > 92) & (xx > 40 + (126 - yy) * .3)))
    up, dn, lf, rt = run_from(m, 0), run_from(m, 0, True), run_from(m, 1), run_from(m, 1, True); e, sh = laid(17, 24)(m, up, dn, r); t = .40 + .15 * e + .09 * sh; t += .2 * ((lf >= 0) & (lf < 2)); t -= .2 * ((rt >= 0) & (rt < 2)); s = Sheet(W, H); s.c = np.zeros((H, W, 3)); s.al = np.zeros((H, W)); s.fill(m, C('12101a 221f2e 3a3548 5a5266 857b88 b8ab a8'.replace('b8ab a8', 'b8aba8')), t, .5); s.al = np.where(m, 1., 0); a = rgb(s); return crackle(a, np.random.default_rng(8), W, H, C('ffb03c f0761e'), (1, 2, 3)[k])
for i in range(3): put(f'wall_{i}', wall(i), 27 + 0, 2 + 124 * .55, f'Assets/Sprites/World/Wall/Wall000{i}.png', 53.4)

def briar():                                             # thorns as thick as an arm, tips red: never touch. Repeats downwards
    d = Dots(72, 384); y = np.linspace(0, 384, 97); r = np.random.default_rng(6)
    for i in range(4):
        n, a, p, th = (1, 2, 1, 2)[i], (17, 12, 20, 9)[i], (0, 1.6, 3.4, 5)[i], (5.4, 4.4, 4.8, 3.4)[i]; x = 36 + a * np.sin(y / 128 * 2 * np.pi * n + p); d.tube(list(zip(x, y)), th, 'moss', amb=.06, add=-.04 * i, shade=.24)
        for j in range(1, 96, 4): s = 1 if (j // 4 + i) % 2 else -1; b = v2(x[j] + s * th * .7, y[j]); d.flat([b - v2(0, 2.6), b + v2(s * 8, -4 if j % 8 else 4), b + v2(0, 2.6)], 'blood', 1.4, amb=.4, shade=0)
    return tint(d.done()[128:256], moss=C('0a1214 13211e 1f332a 304a38 4c6a48 7f9660'))
put('briar', briar(), 36, 64); put('spikes_start', tint(thorns(11, 64, 42, 'bone', np.random.default_rng(9), 19, 40, .16, 3.6, .14), bone=C('2a2436 4a4058 7a6c80 ae9ca0 dcc9b8 fff2d6')), 32, 42)
put('reedwall', tint(reeds(44, 146, 9, np.random.default_rng(12)), moss=C('10130f 1f2519 3b4430 5a6338 86893f b8b55a'), wood=C('0e0d10 1c1a1b 302b28 4c4438 6e6348 97895c')), 22, 145)

def crumbs(T, w, n, thick, seed):                        # a floor that falls in pieces, one after the other: every piece is a picture of the same size
    r = np.random.default_rng(seed); s, m, low = slab(T, w, r, thick, 0, None, 3); tufts(s, w, r, T, C('487a44 7aa152 b0c46a'), .8, 3, 8); strands(s, w, low, r, T, C('17352a 2a5538 487a44'), .5, 5, 16, 2, 2); a = rgb(s); H, W = a.shape[:2]; cut = np.linspace(L - 2, W - L + 2, n + 1); jag = 2.5 * np.sin(np.arange(H) / 2.3) + r.normal(0, 1, H); xx = np.arange(W)[None]; o = []
    for i in range(n):
        lo = cut[i] + jag[:, None] if i else -99 + 0 * jag[:, None]; hi = cut[i + 1] + jag[:, None] if i < n - 1 else 9999 + 0 * jag[:, None]; q = a.copy(); q[~((xx >= lo) & (xx < hi - 1))] = 0; o.append(q)
    return [o[i] for i in ([0, 4, 1, 3, 2] if n == 5 else range(n))], W / 2, UP
for w, th in ((3, 20), (23, 44)):
    for reg in ('Right', 'Mire'):
        ps, fx, fy = crumbs(themes.of(reg), w, 5, th, w); [put(f'crumb_{reg}_{w}_{i}', q, fx, fy) for i, q in enumerate(ps)]

def column(w):                                           # a column of the hall that lies across the depth: he walks on it
    W, H = w * U, 34; yy, xx = np.mgrid[0:H, 0:W]; T = themes.of('Finish'); r = np.random.default_rng(w); s = Sheet(W, H); s.c = np.zeros((H, W, 3)); s.al = np.zeros((H, W)); end = 10 + 6 * np.abs(((yy * 3) % 14) / 7. - 1) + 3 * noise(H, W, 5, r); m = (yy < 32) & (xx > end * .5) & (xx < W - end); m[:3] = xx[:3] >= 0; v = yy / 32.; fl = (np.sin(np.arcsin(np.clip(v * 2 - 1, -1, 1)) * 7) * .5 + .5); t = .74 - .62 * v + .16 * (fl - .5); ring = (xx % 112) < 9; t = np.where(ring, .82 - .55 * v + .2 * ((xx % 112) == 0) - .3 * ((xx % 112) == 8), t); t -= .35 * ((xx % 112) == 9); s.fill(m, T['rock'], t, .5); s.fill(m & (yy < 2), T['lip'], .95 - yy * .3, .3); s.al = np.where(m, 1., 0); return crackle(rgb(s), r, W, H, C('15110f 221b15'), max(2, w // 6))
put('column_27', column(27), 27 * 8, 0)
def halo(k):
    d = Dots(76, 76); x, y = 38, 40; t = np.linspace(0, 2 * np.pi, 49); gone = ((), ((3.5, 3.9),), ((3.3, 4.0), (5.2, 5.6), (.5, .9)))[k]; ok = lambda a: not any(p <= a % 6.283 <= q for p, q in gone)
    [d.bone((x + 21 * np.cos(a), y + 21 * np.sin(a)), (x + 21 * np.cos(b), y + 21 * np.sin(b)), 2., 2., 'bone', amb=.3, shade=0) for a, b in zip(t[:-1], t[1:]) if ok(a)]
    for i in range(8):
        a = i * np.pi / 4 - np.pi / 2; l = 15 if i == 0 else 9
        if ok(a): u, n = v2(np.cos(a), np.sin(a)), v2(-np.sin(a), np.cos(a)); c = v2(x, y); d.flat([c + u * 22 - n * 3, c + u * (22 + l), c + u * 22 + n * 3], 'bone', 1.4, amb=.4)
    return tint(d.done(), bone=C('2e2418 54422a 8a6c34 c49a54 f0cf86 fff6d2'))
for i in range(3): put(f'halo_{i}', halo(i), 38 + 16.5, 40 + 47, f'Assets/Sprites/Bosses/King/halo000{i}.png')

# what is thrown, what flies off
def feather(key, h=122):
    d = Dots(36, h); x = 18; d.flat([(x, 0), (x + 9, h * .22), (x + 13, h * .5), (x + 10, h * .74), (x + 2, h * .84), (x - 2, h * .84), (x - 10, h * .74), (x - 12, h * .5), (x - 8, h * .22)], key, 5, amb=.12); d.crease([(x, 3), (x, h)], 1, .3); [d.crease([(x, y), (x + s * 12, y - 9)], .7, -.22) for y in range(int(h * .2), int(h * .8), 9) for s in (-1, 1)]; d.bone((x, h * .8), (x, h - 2), 1.6, 1, 'bone', amb=.1); return d.done()
def shrunk(c, k): im = Image.fromarray(tint(c)); return np.asarray(im.resize((max(3, round(im.width * k)), max(3, round(im.height * k))), Image.NEAREST)).copy()
put('feather_black', tint(feather('cloak'), cloak=C('08080d 14141d 23242f 3a3c4a 646776 a0a2a8')), 18, 61, 'Assets/Sprites/Bosses/Secretery/feather.png'); put('feather_hero', tint(feather('rag'), rag=C('150e14 34191c 6b2f22 a85228 e08a3c ffc878')), 18, 61, 'Assets/Sprites/Player/feather.png')
def orb(R, key, spokes):
    n = int(R * 2 + 14); d = Dots(n, n); c = n / 2; [d.flat([(c + R * .8 * np.cos(a - .3), c + R * .8 * np.sin(a - .3)), (c + (R + 5) * np.cos(a), c + (R + 5) * np.sin(a)), (c + R * .8 * np.cos(a + .3), c + R * .8 * np.sin(a + .3))], key, 1.2, amb=.4, shade=0) for a in np.arange(spokes) * 2 * np.pi / max(1, spokes)]; d.bone((c, c), (c, c), R, R, key, amb=.22, shade=0); d.bone((c - R * .1, c - R * .1), (c - R * .1, c - R * .1), R * .55, R * .55, key, amb=.95, shade=0); return d.done(rim=0)
vio = C('2a1a44 4a2f74 7a54b0 b08ae0 dcc4fa ffffff'); put('shot_witch', tint(orb(9, 'moss', 7), moss=vio), 16, 16, ppu=80.); put('shot_thorn', tint(orb(4.4, 'blood', 5)), 11.4, 11.4, ppu=16 * .3)
put('shot_light', tint(orb(7, 'fire', 4)), 14, 14, ppu=80.)
def portal():                                            # a hole with a rim of violet feathers that turn into it
    n = 88; d = Dots(n, n); c = n / 2
    for ring, (R, l, m, add) in enumerate(((30, 11, 18, -.12), (25, 9, 14, .1))):
        for i in range(m): t = i * 2 * np.pi / m + ring * .2; u, v = v2(np.cos(t), np.sin(t)), v2(-np.sin(t), np.cos(t)); o = v2(c, c) + u * R; d.flat([tuple(o - v * 4.4), tuple(o + u * l * .7 - v * 1 + v * 5), tuple(o + u * l + v * 9), tuple(o + v * 5)], 'moss', 1.6, amb=.2, add=add, shade=.2)
    d.bone((c, c), (c, c), 28, 28, 'cloak', amb=-.4, add=-.5, shade=0); t = np.linspace(0, 9, 40); [d.crease([(c + (4 + q * 2.4) * np.cos(q + p), c + (4 + q * 2.4) * np.sin(q + p)) for q in t], 1., .34) for p in (0, 2.1, 4.2)]; return tint(d.done(), moss=vio, cloak=C('08060e 100c1c 1c1530 33255a 5a4590 9478cc'))
put('portal', portal(), 44, 44, ppu=64.)
def wave(): d = Dots(24, 40); d.flat([(1, 39), (4, 22), (12, 0), (18, 16), (23, 39)], 'bone', 5, amb=.3); d.flat([(6, 39), (9, 26), (13, 12), (17, 28), (19, 39)], 'bone', 2, amb=.8, shade=0); return tint(d.done())
put('wave', wave(), 12, 40 + (500 - 549) * .16, 'Assets/Sprites/Bosses/Secretery/Wave.png'); put('chip', tint(pebble(np.random.default_rng(1)), stone=st)[6:16, 2:14], 6, 5, 'Assets/Sprites/World/LumenRock/rock.png', 20.); put('ash', np.full((3, 3, 4), 255, 'u1'), 1.5, 1.5, 'Assets/Sprites/World/Background/AshParticle.png', 6.)
def puff(): d = Dots(44, 40); [d.bone((x, y), (x + 1, y), k, k, 'ash', amb=.3, shade=.1) for x, y, k in ((14, 24, 10), (28, 25, 11), (21, 16, 10), (33, 15, 7), (9, 15, 6))]; a = tint(d.done(), ash=C('8c9296 a4aaac bac0c0 ced2d0 e2e4e0 f6f6f0')); a[..., 3] = a[..., 3] // 255 * 200; return a
put('puff', puff(), 22, 20, 'Assets/Sprites/World/BackgroundScene2/topofWater.png', 8.)
FL = [flame(60, 78, 30, 69, 21, t, 8, 0, 3) for t in range(8)]
for i, c in enumerate(FL): put(f'fire_{i}', rgba(c), 30, 70, f'Assets/Resources/Player/Fire/frame000{i}.png', 28.)
json.dump(dict(items=LIST), open('Tools/art/pixel/sheets/Singles.json', 'w'), indent=0); print(len(LIST), 'pictures')
im = Image.new('RGB', (1900, 1500), (110, 100, 116)); x = y = h = 0
for i in LIST:
    p = Image.open(f"{ONE}/{i['name']}.png").convert('RGBA'); p = p.resize((p.width * 2, p.height * 2), 0)
    if x + p.width > 1900: x = 0; y += h + 6; h = 0
    im.paste(p, (x, y), p); x += p.width + 8; h = max(h, p.height)
im.crop((0, 0, 1900, y + h)).save('Temp/shots/peek.png')
