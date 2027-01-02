# What each region looks like: one shape word, one stone, one main colour, one light. Horizon and colour change together from region to region.
from airs import *
def grow(low, high, gap=16): return lambda s, solid, up, dn, lf, rt, r, T: garden(s, solid, up, dn, r, T, low, high, gap)

def emberfall():                                         # word: THE DEAD TREE. A pale plain of ash, trunks like towers, one light far up
    sk = C('56666a 6c7b78 869084 a3a78f bfbb9b d8cfab ebe2c2'); fog = C('b4b397')[0]
    def far():
        a = sheet(1920, ridge(1920, 330, 16, 0, 5, 300), C('8b9384 959c89'), fog, 300, 420, .8)
        def big(d, dx, r):
            trunk(d, dx, 700, 150, r, -10, 0, 2.6, .05)
            for y, an, l, t in ((70, -2.75, 420, 44), (120, -.40, 460, 48), (10, -2.1, 260, 30), (40, -.95, 280, 34), (215, -.12, 300, 24), (200, 3.1, 250, 22)): bough(d, dx, 700, y, an, l, t, r)
        b = sheet(1920, big, C('77827b 828c82 8f9789'), fog, 190, 400, .85, 5, 3, .7, 4); over(a, b); [glow(a, x, y, C('f6b45c')[0], k) for x, y, k in ((704, 42, 4), (640, 96, 2), (770, 120, 2))]; return a
    def mid():
        ends = []; f = lambda d, dx, r: [trunk(d, dx, x, w, r, t, b, 1.6, .10, ends) for x, w, t, b in ((90, 26, -10, 3), (260, 15, -10, 2), (560, 34, -10, 4), (690, 13, -10, 2), (1010, 22, -10, 3), (1120, 12, -10, 2))]; s = sheet(1280, f, C('55646a 607072 6e7e7b'), fog, 170, 390, .9, 5, 2, .66, 8); return s
    def near():
        f = lambda d, dx, r: [trunk(d, dx, x, w, r, -10, b, 1.4, .06) for x, w, b in ((180, 46, 2), (860, 62, 2), (1330, 30, 3))]; return sheet(1500, f, C('36424b 3f4d54 4d5c60'), fog, 230, 410, .85, 5, 2, .7, 21)
    f2 = C('46505a')[0]
    def hollow(): return sky(C('1c232d 222b36 2a3540 33404a 3d4a53'), (380, 210, 60, .5, C('44525a')[0]), 420, .20, 640, 3, 1)
    def arcs(w, n, k, seed, cols, top): 
        def f(d, dx, r):
            for i in range(n):
                x = w * (i + r.uniform(.2, .8)) / n; q = r.choice((-1, 1)); a = x; pts = [(x + q * 90 * np.sin(t * 1.5), -12 + t * r.uniform(330, 470)) for t in np.linspace(0, 1, 14)]
                for j, (p, g) in enumerate(zip(pts[:-1], pts[1:])): kk = k * (1 - .06 * j); d.line(P2([p, g], dx), fill=255, width=int(kk * 2)); d.ellipse([2 * (g[0] + dx) - kk, 2 * g[1] - kk, 2 * (g[0] + dx) + kk, 2 * g[1] + kk], fill=255)
                for j in (4, 7, 9): limbs(d, pts[j][0] + dx, pts[j][1], np.pi / 2 + r.uniform(-.8, .8), 90, k * .45, r, [], 2, .3)
        return sheet(w, f, cols, f2, 240, 420, .8, 5, 2, .7, seed)
    g = C('6b7264 878b75 a5a489')
    return dict(moved=((True, 147.9, 148.4, 141.5), (False, 156.3, 156.7, 160.5)), dim=.84, rock=C('0b0c12 13151d 1d222b 2a3139 3b444b 545d5e 767c74'), lip=C('5e6764 8b8f80 b9b79c e2dcbd'), fog=C('aaaa90')[0], stone=cells(26, 17, .42, 10), jag=5, haze=(.62, 105.), under=['The Climb', 'The Under-root', 'The Hollow Root', 'The Old Road'], seed=3, drift=[('e9e2c4', 70, -.7, -.9, 1), ('5a666a', 26, -1.3, -1.2, 2)], bone=C('3f4448 5d6260 85866f aba88b d3ccaa ece5c6'),
        grow=grow([(.30, grass(g, 3, 9)), (.05, thing(pebble, 'rock')), (.018, thing(boulder, 'rock', 6)), (.020, thing(stump, C('0d0f15 171a22 252b33 38414a 4f5a5f 6a7572'), 7)), (.012, thing(swords)), (.010, thing(ribs, 'bone')), (.008, thing(skull, 'bone'))], [(.16, hang(C('2a3139 3b444b 4a5353'), 8, 44)), (.016, thing(nest, C('10131a 1b2028 2b323a 414a50 5b6563 7d8478'), 5, 0, True))]),
        back=dict(open=[(1, lambda: sky(sk, (320, 150, 24, .5, C('f7f0d6')[0]), 330, .10)), (.90, far), (.72, mid)], under=[(1, hollow), (.80, lambda: arcs(1280, 6, 20, 5, C('222c37 28333e 323e48'), 0)), (.55, lambda: arcs(1500, 4, 34, 9, C('161c25 1b222c 27303a'), 0))]))

W = np.array
def start():                                             # word: NEST TOWN. Pots with pointed roofs, heaped up on poles, in a violet evening
    fog = C('7b6f86')[0]; amber = C('f4a94c')[0]
    def far():
        lit = []
        def f(d, dx, r):
            for cx, base in ((260, 250), (820, 270), (1330, 235)):
                for j in range(5):
                    for i in range(6 - j): x, y, k = cx + (i - (5 - j) / 2) * 52 + r.uniform(-8, 8), base + 40 - j * 44 + r.uniform(-6, 6), r.uniform(17, 26); house(d, dx, x, y, k, False); lit.append((x, y + k * .8)) if r.random() < .4 else 0
                box(d, dx, cx - 120, base + 40, cx + 120, HB)
        s = sheet(1600, f, C('6a5f78 73677f 7d7087'), fog, 230, 400, .9, 9, 2, .72, 6); [glow(s, int(x) % 1590 + 4, int(y), amber, 2) for x, y in lit[:len(lit) // 2]]; return s
    def mid():
        def f(d, dx, r):
            for x, top, k in ((120, 120, 30), (430, 190, 22), (640, 90, 34), (1000, 150, 26), (1180, 70, 20)): box(d, dx, x - 4, top, x + 4, HB); house(d, dx, x, top, k); line(d, dx, [(x - 34, top + 90), (x, top + 70), (x + 34, top + 90)], 2.5)
            for a, b, y in ((120, 430, 215), (640, 1000, 200)): line(d, dx, [(a + (b - a) * t, y + 26 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 16)], 1.6)
        return sheet(1360, f, C('463f5c 50486a 5d5476'), fog, 200, 400, .88, 9, 2, .7, 5)
    def near():
        def f(d, dx, r):
            for x, w in ((160, 34), (900, 40)): box(d, dx, x - w / 2, -10, x + w / 2, HB); poly(d, dx, [(x + w / 2, 40), (x + w / 2 + 120, -10), (x + w / 2 + 150, -10), (x + w / 2, 66)]); box(d, dx, x - w / 2 - 5, 300, x + w / 2 + 5, 312)
        return sheet(1480, f, C('2a2740 332f4a 403b58'), fog, 250, 420, .8, 9, 2, .7, 5)
    f2 = C('3a3a52')[0]
    def vault(w, xs, wd, y0, cols, seed, up=230): 
        def f(d, dx, r):
            box(d, dx, -dx, -5, w + dx, HB)
            for x in xs: arch(d, dx, x, y0 + r.uniform(-10, 10), wd * r.uniform(.8, 1.15))
        return sheet(w, f, cols, f2, up, 420, .75, 9, 2, .9, seed)
    return dict(rock=C('0b0a12 14121e 1e1b2b 2b273a 3b364b 544d61 776f7e'), lip=C('5e566d 8a7f8b b7a8a3 e4d2b9'), fog=C('6f6680')[0], stone=laid(15, 30), jag=5, haze=(.55, 105.), seed=5, bone=C('3a3545 5b5260 857a80 b0a39b d6c8b2 efe4cb'), drift=[('d8c8c0', 50, -.6, -.8, 1), ('f4a94c', 8, .3, .7, 1)],
        under=['Spikes', 'MireRoad', 'Checkpoint', 'Spike', 'BigBoy', 'AfterLow', 'Parkour', 'TheWalk', 'Connector', 'AfterHigh', 'Preperation', 'Littlekour'],
        grow=grow([(.22, grass(C('4a4560 665d78 8b7f8c'), 3, 9)), (.05, thing(pebble, 'rock')), (.02, thing(boulder, 'rock', 6)), (.010, thing(swords)), (.008, thing(skull, 'bone'))], [(.07, hang(C('2b273a 3b364b'), 8, 36)), (.05, chain(C('1e1b2b 544d61'), 16, 60)), (.014, thing(banner, C('140c14 2a1620 45202a 632c30 85433a a9674e'), 5, 0, True)), (.016, thing(nest, C('12101a 201c2b 332d40 4b4458 675e6e 8b8088'), 5, 0, True))]),
        back=dict(open=[(1, lambda: sky(C('3a3a58 4c4668 635578 7f6683 a07d8a c39a90 e0bd9c'), (180, 236, 20, .3, C('f3d9b0')[0]), 300, .10, 640, 4)), (.90, far), (.72, mid), (.45, near)],
            under=[(1, lambda: sky(C('17172a 1d1d33 25253d 2e2d47 383650'), (330, 230, 70, .35, C('383650')[0]), 420, .16, 640, 9)), (.80, lambda: vault(1200, (90, 260, 420, 640, 800, 1000, 1130), 105, 110, C('1f1f35 26263e 2f2e49'), 3)), (.55, lambda: vault(1500, (170, 560, 880, 1290), 210, 70, C('131324 18182b 212136'), 7, 260))]))

def right():                                             # word: ROUND CROWNS. A garden that went on growing over what was built, gold light from above
    fog = C('8fa67a')[0]; f2 = C('3f6459')[0]
    def far(): return sheet(1700, lambda d, dx, r: [([crown(d, dx, x, y, k, r), line(d, dx, [(x, y), (x + 6, HB)], k * .10)]) for x, y, k in ((120, 170, 110), (420, 230, 70), (760, 140, 140), (1090, 220, 80), (1380, 160, 120), (1600, 240, 60))], C('6d9071 799b76 8bab7e'), fog, 210, 390, .9, 9, 3, .8, 3, 34, 5)
    def mid():
        def f(d, dx, r):
            for x, w, top in ((160, 120, 96), (330, 90, 150), (860, 140, 80)):
                box(d, dx, x - w / 2 - 14, top, x + w / 2 + 14, HB); disc(d, dx, x, top + 6, w / 2 + 14, 255, 34); arch(d, dx, x, top + 14, w)
            for x, y, k in ((60, 120, 50), (250, 110, 60), (760, 96, 60), (960, 90, 56), (1140, 200, 46)): crown(d, dx, x, y, k, r, 6)
            for x in (40, 250, 420, 780, 950): [line(d, dx, [(x + q * 9, 110), (x + q * 9 + 3, 110 + r.uniform(40, 130))], 1.3) for q in range(-2, 4)]
        return sheet(1300, f, C('3f6656 4a735c 5c8566'), fog, 200, 400, .88, 9, 2, .75, 8, 34, 3)
    def near(): return sheet(1500, lambda d, dx, r: [([trunk(d, dx, x, w, r, -10, 0, 1.8, .14), crown(d, dx, x, -10, w * 2.4, r, 8), [line(d, dx, [(x + q * 26, 40), (x + q * 26 + 4, 60 + r.uniform(20, 130))], 1.6) for q in range(-3, 4)]]) for x, w in ((220, 48), (980, 60))], C('1f3b38 274641 34564b'), fog, 240, 415, .82, 9, 2, .72, 4)
    def cave(w, n, k, cols, seed): 
        def f(d, dx, r):
            for i in range(n): x = w * (i + r.uniform(.2, .8)) / n; h = r.uniform(80, 230) * k; q = h * .28; poly(d, dx, [(x - q, -5), (x + q, -5), (x + q * .3, h * .6), (x + r.uniform(-4, 4), h), (x - q * .35, h * .55)]); x += r.uniform(-60, 60); h = r.uniform(60, 170) * k; poly(d, dx, [(x - q * 1.3, HB), (x - q * .3, HB - h * .6), (x, HB - h), (x + q * .4, HB - h * .5), (x + q * 1.4, HB)])
        return sheet(w, f, cols, f2, 240, 420, .8, 9, 2, .72, seed)
    lf = C('2f5a3c 4b7d45 7aa152 b0c46a')
    return dict(rock=C('080f12 0e191b 162527 213533 2f4a42 466553 6b8a66'), lip=C('3f7044 659248 97b957 d4dd8a'), fog=C('86a07a')[0], stone=cells(24, 19, .42, 6), jag=6, haze=(.55, 100.), seed=7, bone=C('2c3a36 4a5a4c 74826a a3ab88 cfd0a6 ecebc8'), drift=[('eef0b4', 46, .3, .25, 1), ('9cc06a', 14, -.8, -.7, 2)],
        under=['LeftofPk', 'Left', 'Right', 'Pk', 'BottomPk', 'LeapOfFaith', 'BreakTheSruface', 'StaringDown', 'LeftShroom', 'RightShroom', 'UnlockX', 'Peace', 'UnderPrize', 'PrizeUnder', 'ThePrize', 'Link', 'DownLook', 'Connector', 'AbilityUp'],
        grow=grow([(.75, grass(lf, 4, 13, 7)), (.05, thing(pebble, 'rock')), (.02, thing(boulder, 'rock', 6)), (.05, thing(fern, C('0e1f1a 17352a 2a5538 487a44 7aa152 b0c46a'), 6)), (.03, thing(bloom, C('1a2c26 2a5538 487a44 b0c46a f0e08a fff6c8'), 5))], [(.42, hang(lf, 10, 60, 3, 2)), (.02, thing(cage, C('0a1012 15211f 263633 3d514a 5e7566 8ca188'), 4, 0, True))]),
        back=dict(open=[(1, lambda: sky(C('6f9a88 86ac8c a2bf90 bfcf98 d8dda4 eceabb'), (330, 90, 40, .55, C('f8f6d2')[0]), 330, .08, 640, 6, 5, -1)), (.90, far), (.72, mid), (.45, near)],
            under=[(1, lambda: sky(C('112429 17302f 1f3d3a 2a4d46 386052'), (300, 240, 80, .5, C('386052')[0]), 430, .14, 640, 2)), (.80, lambda: cave(1200, 9, .8, C('1b3a38 22453f 2c5349'), 5)), (.55, lambda: cave(1500, 6, 1.25, C('0f2427 142d2e 1c3a38'), 11))]))

def mire():                                              # word: STILTS. Trees that stand on their roots, reeds with heavy heads, a sick moon
    fog = C('7c8050')[0]; f2 = C('4a4c40')[0]
    def far(): return sheet(1600, lambda d, dx, r: [([legs(d, dx, x, y, k, r), trunk_up(d, dx, x, y, k * .3, r)]) for x, y, k in ((130, 270, 70), (420, 300, 50), (760, 255, 90), (1080, 295, 55), (1360, 265, 80))], C('5e6248 686c4e 757a56'), fog, 230, 400, .9, 9, 2, .75, 3)
    def mid():
        def f(d, dx, r):
            for c in (110, 380, 700, 1010, 1230):
                for i in range(int(r.integers(6, 12))): x = c + r.normal(0, 38); h = r.uniform(130, 280); b = r.uniform(-20, 26); line(d, dx, [(x + b * t * t, HB - h * t) for t in np.linspace(0, 1, 8)], 1.5); line(d, dx, [(x + b, HB - h - 14), (x + b, HB - h + 12)], 4)
            for x, y, k in ((560, 210, 24), (900, 180, 20)): line(d, dx, [(x, -5), (x, y)], 1); disc(d, dx, x, y + k, k * .8, 255, k * 1.2)
        s = sheet(1360, f, C('3c4236 464c3c 545a44'), fog, 220, 410, .88, 9, 1, .8, 9); [glow(s, x, y, C('d6dc7a')[0], 3) for x, y in ((560, 236), (900, 202))]; return s
    def near(): return sheet(1500, lambda d, dx, r: [([legs(d, dx, x, y, k, r, 6), trunk(d, dx, x, k * .55, r, -10, 2, 0, .12)]) for x, y, k in ((250, 210, 110), (1050, 180, 130))], C('1c2226 242b2c 313933'), fog, 260, 420, .8, 9, 2, .72, 12)
    def sacs(w, n, k, cols, seed):
        def f(d, dx, r):
            for i in range(n): x = w * (i + r.uniform(.2, .8)) / n; y = r.uniform(60, 220); q = r.uniform(16, 34) * k; line(d, dx, [(x, -5), (x + 3, y)], 2 * k); disc(d, dx, x + 3, y + q, q * .72, 255, q * 1.15); [line(d, dx, [(x + o * q, y + q * 1.6), (x + o * q * 1.3, y + q * 1.6 + r.uniform(20, 60))], 1.2) for o in (-.4, 0, .4)]
            for i in range(n): x = w * (i + r.uniform(.2, .8)) / n; legs(d, dx, x, r.uniform(280, 340), 40 * k, r, 4)
        return sheet(w, f, cols, f2, 240, 420, .8, 9, 2, .74, seed)
    g = C('3b4430 5a6338 86893f b8b55a')
    return dict(rock=C('0a0c0e 121617 1c2322 29312c 3a4338 55593f 7b7848'), lip=C('4c5a34 6f7a3a 9ea04c d3cd78'), fog=C('75794f')[0], stone=layers(13, 14, 46), jag=6, haze=(.60, 95.), seed=9, bone=C('34362c 565643 82805c aeaa7a d6d09c f0ebc4'), drift=[('d6dc7a', 36, .35, .3, 1), ('57603c', 20, -.5, .15, 2)],
        under=['Lamp Well', 'Cellar', 'Root Gallery', 'Ashfall Road', 'Larder', 'Spore Hall', 'Thorn Nook', 'Under the House', 'Broken Causeway', 'Dash Gate', 'Behind the Well'],
        grow=grow([(.55, grass(g, 6, 20, 5)), (.05, thing(reed, C('10130f 1f2519 3b4430 5a6338 86893f b8b55a'), 6)), (.04, thing(cap, C('150f16 2c1c2a 4c2f40 7a4c52 b0815f e2c48a'), 6)), (.02, thing(boulder, 'rock', 6)), (.008, thing(skull, 'bone')), (.008, thing(ribs, 'bone'))], [(.34, hang(g, 10, 54, 3, 1)), (.03, thing(sac, C('14160f 262a1a 454a28 737438 aba850 e6e08a'), 5, 0, True))]),
        back=dict(open=[(1, lambda: sky(C('2c3338 3d443f 525845 6b6f4c 878753 a5a05f c4bb74'), (420, 120, 30, .5, C('ebe6a6')[0]), 340, .12, 640, 7)), (.90, far), (.72, mid), (.45, near)],
            under=[(1, lambda: sky(C('171a1f 1f2325 292d2a 353930 444735'), (360, 260, 80, .4, C('444735')[0]), 430, .16, 640, 8)), (.80, lambda: sacs(1200, 8, .9, C('252a28 2d322d 383d33'), 4)), (.55, lambda: sacs(1500, 5, 1.5, C('13171a 191e1f 232826'), 6))]))

def cinder():                                            # word: CHIMNEYS AND WHEELS. The light comes from below
    fog = C('a8492c')[0]; f2 = C('6e2f26')[0]
    def far():
        def f(d, dx, r):
            for x in range(40, 1600, 92): w = r.uniform(22, 48); t = r.uniform(70, 250); poly(d, dx, [(x - w * .5, HB), (x - w * .36, t), (x + w * .36, t), (x + w * .5, HB)]); box(d, dx, x - w * .46, t, x + w * .46, t + 7); box(d, dx, x - 46, t + 120, x + 50, HB)
        return sheet(1600, f, C('6e2c26 7d332a 923d2e'), fog, 240, 420, .85, 9, 2, .75, 3)
    def mid():
        def f(d, dx, r):
            for x, y, k in ((190, 170, 74), (310, 250, 44), (820, 130, 92), (1090, 260, 60)): cog(d, dx, x, y, k)
            for x in (20, 480, 980, 1240): box(d, dx, x - 6, -5, x + 6, HB); [line(d, dx, [(x - 6, y), (x - 40, y - 34)], 2.4) for y in (120, 260)]
            box(d, dx, -dx, 300, 1360 + dx, 308); [line(d, dx, [(x, 308), (x + 34, 336), (x + 68, 308)], 1.6) for x in range(0, 1360, 68)]; box(d, dx, -dx, 335, 1360 + dx, 341)
        return sheet(1360, f, C('461d20 522225 662b2a'), fog, 230, 420, .8, 9, 2, .8, 4)
    def near():
        def f(d, dx, r):
            for x, w in ((140, 40), (200, 22), (900, 52)): box(d, dx, x - w / 2, -5, x + w / 2, HB); [box(d, dx, x - w / 2 - 4, y, x + w / 2 + 4, y + 9) for y in (60, 190, 320)]
            line(d, dx, [(160, 130), (420, 130), (420, -5)], 11); [disc(d, dx, x, y, 14) for x, y in ((420, 130),)]
        return sheet(1500, f, C('1c1218 26171d 361f24'), fog, 270, 430, .75, 9, 3, .7, 4)
    def tanks(w, n, k, cols, seed):
        def f(d, dx, r):
            for i in range(n):
                x = w * (i + r.uniform(.3, .7)) / n; q = r.uniform(34, 58) * k; y = r.uniform(130, 240); disc(d, dx, x, y, q, 255, q * .5); box(d, dx, x - q, y, x + q, HB); [box(d, dx, x - q - 3, y + o, x + q + 3, y + o + 5) for o in (30, 110, 190)]; line(d, dx, [(x + q * .5, y), (x + q * .5, y - 60), (x + q * 1.9, y - 60), (x + q * 1.9, HB)], 5 * k)
        return sheet(w, f, cols, f2, 230, 430, .75, 9, 3, .72, seed)
    return dict(rock=C('0a080c 140f14 20171c 302126 472e2e 6b4438 9c6647'), lip=C('5b3a33 8a5540 bd7f52 f0bb78'), fog=C('8f4630')[0], stone=plates(26, 42), blocks=.04, jag=3, haze=(.48, 95.), seed=11, bone=C('33232a 5a3f3f 8d6a58 bb9574 e0c295 f6e5c0'), drift=[('ff9a3c', 40, .4, 1.6, 1), ('ffe08a', 12, .6, 2.3, 1), ('4a3436', 24, -.8, .5, 2)],
        under=['Igniter Room', 'Grave of the Fists', 'Cold Gate', 'Slag Vault', 'Grub Tunnels', 'Hot Flue', 'Bat Flue', 'Ember Vault', 'Last Rest', 'The Climb'],
        grow=grow([(.05, thing(pebble, C('0a080c 1d1216 3a1f1e 6b3324 b0562c f0a04a'))), (.05, thing(scrap, C('0c090d 1c1519 34242a 543a38 7d5648 b07e5c'), 6)), (.02, thing(boulder, 'rock', 6))], [(.12, chain(C('20171c 6b4438'), 14, 80)), (.02, thing(hook, C('0c090d 1c1519 34242a 543a38 7d5648 b07e5c'), 4, 0, True)), (.04, hang(C('302126 472e2e'), 10, 50, 2))]),
        back=dict(open=[(1, lambda: sky(C('241720 3a1c23 592427 80302a ad452c d8692f f2a044'), None, 420, .12, 640, 5)), (.90, far), (.72, mid), (.45, near)],
            under=[(1, lambda: sky(C('1a1118 25161c 341c21 482524 5f2f29'), None, 440, .12, 640, 6)), (.80, lambda: tanks(1200, 6, .9, C('361c21 412326 502b2b'), 4)), (.55, lambda: tanks(1500, 4, 1.5, C('170f15 1f141a 2c1c21'), 8))]))

def spires():                                            # word: NEEDLES. Pale daylight over cloud; whoever walks here is dark before white
    fog = C('d3dde0')[0]; f2 = C('7f97a6')[0]
    def far(): return sheet(1700, lambda d, dx, r: [needle(d, dx, x, w, t, r) for x, w, t in ((90, 46, 90), (190, 30, 190), (520, 70, 30), (640, 36, 170), (980, 54, 110), (1090, 28, 220), (1420, 64, 60), (1530, 34, 180))], C('a3b9c4 b0c4cc c2d2d6'), fog, 170, 340, .95, 9, 2, .62, 3)
    def mid():
        def f(d, dx, r):
            for x, w, t in ((200, 92, 40), (760, 110, -20), (1180, 66, 130)): needle(d, dx, x, w, t, r, 6); [arch(d, dx, x, y, w * .26, 0, y + 44) for y in (190, 280)]
            for a, b, y in ((246, 420, 200), (815, 960, 150)): box(d, dx, a, y, b, y + 9); [arch(d, dx, x, y + 6, 30, 255, y + 34) for x in ()]; [poly(d, dx, [(x, y + 9), (x + 16, y + 9), (x + 2, y + 32)]) for x in range(a, b - 20, 42)]
        return sheet(1400, f, C('7892a4 869fae 9bb2bc'), fog, 200, 370, .92, 9, 2, .62, 4)
    def near():
        def f(d, dx, r):
            for x, w, t in ((180, 54, -10), (1000, 62, -10)): pillar(d, dx, x, w, t, 0); [box(d, dx, x - w / 2 - 5, y, x + w / 2 + 5, y + 8) for y in (70, 230, 380)]
            pillar(d, dx, 640, 46, 210, 0, 10, 26)
        return sheet(1500, f, C('4c6478 587186 6d879a'), fog, 230, 410, .88, 9, 3, .64, 4)
    def ribs_(w, n, k, cols, seed):
        def f(d, dx, r):
            for i in range(n): x = w * (i + .5) / n; box(d, dx, x - 7 * k, -5, x + 7 * k, HB); [line(d, dx, [(x + (w / n) * t, y + 34 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 12)], 3.4 * k) for y in range(int(r.integers(0, 40)), HB, 92)]
        return sheet(w, f, cols, f2, 230, 420, .75, 9, 2, .66, seed)
    return dict(rock=C('0f1520 182130 233042 324358 495e74 728a9c a9bdc8'), lip=C('8ca4b4 b9cad3 dde8ea ffffff'), fog=C('c6d3d8')[0], stone=layers(20, 6, 34), jag=5, haze=(.55, 90.), seed=13, bone=C('4a5a6a 74889a a0b2be c6d3d8 e4ecec ffffff'), drift=[('ffffff', 46, -2.6, -.5, 1), ('eef4f5', 16, -3.6, -.3, 2)],
        under=['The Lungs', 'High Rest', 'Wind Rest', 'Archive Door', 'Hollow Door', 'Sky Vault'],
        grow=grow([(.20, grass(C('728a9c a9bdc8 dde8ea'), 3, 8)), (.05, thing(pebble, 'rock')), (.02, thing(boulder, 'rock', 6)), (.012, thing(statue, C('131b28 22304 2 3a4e62 5f788c 93a9b6 d0dcdf'.replace('22304 2', '223042')), 3))], [(.10, hang(C('495e74 728a9c'), 6, 26)), (.022, thing(banner, C('10141f 1c2740 2c3f66 45608c 7490b0 b2c6d6'), 5, 0, True)), (.03, chain(C('233042 728a9c'), 14, 50))]),
        back=dict(open=[(1, lambda: sky(C('7fa6be 98b9ca b4cdd6 cfdfe1 e6eeea f7f6ea'), (500, 130, 26, .3, C('ffffff')[0]), 300, .14, 640, 8)), (.92, far), (.74, mid), (.45, near)],
            under=[(1, lambda: sky(C('2c3f54 385068 48637c 5c7990 7690a4'), (320, 200, 70, .4, C('7690a4')[0]), 420, .12, 640, 9)), (.80, lambda: ribs_(1200, 7, .9, C('435c74 4e6880 607b92'), 4)), (.55, lambda: ribs_(1500, 4, 1.7, C('223348 2b3e55 3a5069'), 5))]))

def archive():                                           # word: SHELVES. Walls of books to the roof, brown ink, small gold lamps
    fog = C('5b4a4c')[0]; f2 = C('274a52')[0]; gold = C('f2c060')[0]
    def rack(d, dx, x, w, top, r, k=1.):
        box(d, dx, x, top, x + w, HB); y = top + 8
        while y < HB:
            h = 26 * k; box(d, dx, x + 4, y, x + w - 4, y + h, 0); q = x + 5
            while q < x + w - 9: b = r.uniform(3, 7) * k; t = r.uniform(.05, .45) * h; box(d, dx, q, y + t, q + b - 1.4, y + h) if r.random() < .84 else 0; q += b
            y += h + 5 * k
    def far(cols=C('4a3a42 54434a 625054'), fg=None, seed=3): return sheet(1500, lambda d, dx, r: [box(d, dx, -dx, -5, 1500 + dx, HB)] + [arch(d, dx, x, 40, 84) for x in range(75, 1500, 150)] + [(box(d, dx, x - 2, 40, x + 2, HB), [box(d, dx, x - 44, y, x + 44, y + 3) for y in range(110, HB, 52)]) for x in range(75, 1500, 150)], cols, fog if fg is None else fg, 220, 410, .85, 9, 2, .9, seed)
    def mid(cols=C('33272f 3e3037 4d3d41'), fg=None, seed=5):
        def f(d, dx, r):
            for x, w, t in ((40, 170, 20), (230, 120, 110), (560, 210, -10), (900, 130, 70), (1040, 190, 0)): rack(d, dx, x, w, t, r)
            ladder(d, dx, 372, 100, HB, 11, 26); ladder(d, dx, 800, 40, HB, 11, -22)
        s = sheet(1360, f, cols, fog if fg is None else fg, 230, 420, .85, 9, 1, .92, seed); return s
    def near(cols=C('1b151d 231b23 32272c'), fg=None):
        def f(d, dx, r):
            for x in (210, 1020): pillar(d, dx, x, 50, -10, 0); [box(d, dx, x - 32, y, x + 32, y + 10) for y in (30, 350)]; [line(d, dx, [(x + q * 8, 40), (x + q * 8, 350)], .8, 0) for q in (-2, 0, 2)]
            for x in (610, 1330): line(d, dx, [(x, -5), (x, 90)], 1); line(d, dx, [(x - 36, 96), (x - 24, 108), (x + 24, 108), (x + 36, 96)], 2.2); [box(d, dx, x + q - 1.5, 84, x + q + 1.5, 98) for q in (-36, -12, 12, 36)]
        s = sheet(1500, f, cols, fog if fg is None else fg, 260, 430, .8, 9, 2, .7, 6)
        if fg is None: [glow(s, x + q, 81, gold, 2) for x in (610, 1330) for q in (-36, -12, 12, 36)]
        return s
    return dict(rock=C('0c090e 15101 6 201820 2f232a 45343a 6a5150 977a68'.replace('15101 6', '151016')), lip=C('6a5150 9a7a62 c9a87c f1dcae'), fog=C('6b5654')[0], stone=shelves(24), blocks=.05, deep=52., jag=3, haze=(.46, 95.), seed=15, bone=C('33262c 57434a 87706a b39c84 dcc7a0 f5e8c6'), drift=[('f1dcae', 44, .15, -.18, 1), ('1a1420', 12, .3, .3, 2)],
        under=['The Well', 'The Drowned Aisle', 'The Catalogue', 'Lake Door', 'The Forgotten Shelf'],
        grow=grow([(.10, thing(books, C('0c090e 241a22 47303a 7a4a44 b08058 ecd6a4'), 7)), (.03, thing(candles, C('241a22 5b4a4c a08a78 e6d3a8 ffb84e fff3c0'), 5)), (.04, thing(pages, 'bone', 5)), (.008, thing(skull, 'bone'))], [(.06, chain(C('201820 6a5150'), 12, 60)), (.022, thing(banner, C('0c0a12 1a1424 2c2140 443260 6a5080 9c80a4'), 5, 0, True)), (.05, hang(C('2f232a 45343a'), 8, 40, 2))]),
        back=dict(open=[(1, lambda: sky(C('2c2230 3b2d39 4e3b42 66504e 83695c a2876d'), (330, 180, 70, .4, C('a2876d')[0]), 420, .10, 640, 4)), (.90, far), (.72, mid), (.45, near)],
            under=[(1, lambda: sky(C('12242c 183038 203e46 2b4f55 3a6366'), (300, 260, 80, .4, C('3a6366')[0]), 430, .12, 640, 5)), (.80, lambda: far(C('1b363e 214048 2b4c53'), f2, 7)), (.60, lambda: mid(C('12262e 172e36 203a42'), f2, 9)), (.40, lambda: near(C('0a171d 0f1e25 172a31'), f2))]))

def lake():                                              # word: THE LINE. Water without a wave: everything stands on its own picture
    fog = C('8fa9c4')[0]; f2 = C('33506e')[0]; L = 268
    def mirror(s, k=.72):                                # what is under the line is what is over it, paler and cut by still strips
        for y in range(L + 1, HB):
            q = 2 * L - y
            if q >= 0: sh = int(round(1.6 * np.sin(y * .9))) if (y - L) % 7 < 3 else 0; s.a[y] = np.roll(s.a[q], sh); s.c[y] = np.roll(s.c[q], sh, 0) * k + fog * (1 - k)
        return s
    def far(): return mirror(sheet(1600, lambda d, dx, r: [poly(d, dx, [(x - w, L), (x - w * .4, L - h * .55), (x - w * .1, L - h), (x + w * .15, L - h * .8), (x + w * .5, L - h * .35), (x + w, L)]) for x, w, h in ((160, 150, 120), (420, 100, 60), (760, 190, 170), (1080, 120, 80), (1400, 160, 130))], C('5f7ea2 6c8aac 80a0bc'), None, 0, 1, 0, 9, 2, .64, 3))
    def mid():
        def f(d, dx, r):
            for x, w, t in ((150, 26, 100), (260, 26, 60), (370, 26, 150), (800, 30, 80), (930, 30, 190), (1200, 24, 120)): pillar(d, dx, x, w, t, 6 if t < 110 else 0, 10, 0 if t < 110 else 14); box(d, dx, x - w * .7, L - 8, x + w * .7, L)
            box(d, dx, 138, 52, 276, 60)
            box(d, dx, -dx, L + 1, 1400 + dx, HB, 0)
        return mirror(sheet(1400, f, C('3d5a80 48668c 5c7da0'), fog, 220, 420, .5, 9, 2, .64, 4), .62)
    def near():
        def f(d, dx, r):
            for x, lean in ((240, 26), (1010, -40)): line(d, dx, [(x, HB), (x + lean, -5)], 8); [line(d, dx, [(x + lean * (1 - y / HB) - w, y + 6), (x + lean * (1 - y / HB) + w, y - 6)], 3.4) for y, w in ((60, 86), (150, 62))]; [line(d, dx, [(x + lean * .85 + q * 70, 58), (x + q * 20, 330)], .9) for q in (-1, 1)]
        return sheet(1500, f, C('1d2c4a 263756 344a6c'), fog, 250, 420, .82, 9, 2, .64, 4)
    def hull(w, n, k, cols, seed):
        def f(d, dx, r):
            for i in range(n): x = w * (i + .5) / n; line(d, dx, [(x + 60 * k * np.sin(t * 2.4), -5 + t * (HB + 10)) for t in np.linspace(0, 1, 14)], 7 * k)
            [box(d, dx, -dx, y, w + dx, y + 5 * k) for y in (70, 190, 320)]
        return sheet(w, f, cols, f2, 230, 420, .78, 9, 2, .66, seed)
    return dict(rock=C('080c18 0f1526 182238 25334e 384c6a 58729 0 8eaac0'.replace('58729 0', '587290')), lip=C('5f7c9c 93b0c6 c6dae2 f6fdff'), fog=C('86a2be')[0], stone=laid(24, 52), blocks=.04, jag=3, haze=(.55, 90.), seed=17, bone=C('2e3c58 50658a 8097b4 adc2d2 d4e2e8 f8ffff'), drift=[('eaf6fa', 40, .12, .22, 1), ('c6dae2', 10, .5, 0, 2)],
        under=['The Hold', 'The Glass Stair', 'Before the Mirror', 'Mire Door', 'The Balcony'],
        grow=grow([(.10, grass(C('384c6a 587290 8eaac0'), 3, 9)), (.05, thing(crystal, C('16223a 2c4468 4d709a 86aac8 c6e2ee ffffff'), 7)), (.04, thing(pebble, 'rock')), (.012, thing(statue, C('0d1322 1c2840 344866 587290 8eaac0 d4e6ee'), 3)), (.008, thing(swords))], [(.10, hang(C('25334e 384c6a 587290'), 8, 34)), (.05, thing(crystal, C('16223a 2c4468 4d709a 86aac8 c6e2ee ffffff'), 7, 0, True, True)), (.03, chain(C('182238 587290'), 14, 60))]),
        back=dict(open=[(1, lambda: mirrored_sky(sky(C('1e3258 2c4870 42648c 6285a8 8ca9c2 b8cdd8 e0eae6'), (440, 130, 34, .5, C('ffffff')[0]), 290, .10, 640, 9), L)), (.92, far), (.74, mid), (.45, near)],
            under=[(1, lambda: sky(C('0f1a34 162544 1f3356 2c456a 3d5a80'), (320, 230, 80, .4, C('3d5a80')[0]), 430, .12, 640, 4)), (.80, lambda: hull(1200, 9, .8, C('1c2f50 243a5e 31496e'), 4)), (.55, lambda: hull(1500, 5, 1.5, C('0d1630 131f3c 1d2c4c'), 5))]))
def mirrored_sky(s, L):
    for y in range(L, HB): s.c[y] = s.c[max(0, 2 * L - y)] * .86 + C('6f8fb0')[0] * .14
    s.c[L:L + 1] = C('f2fafa')[0]; return s

def ascent():                                            # word: INSIDE THE TREE. Heartwood in great curves, embers in the cracks, night red as coal
    fog = C('7c3f3c')[0]; f2 = C('5a2c34')[0]
    def rings(w, n, k, cols, seed, fg, up=240):
        def f(d, dx, r):
            for i in range(n):
                x = w * (i + r.uniform(.3, .7)) / n; q = r.choice((-1, 1)); line(d, dx, [(x + q * 130 * k * np.sin(t * 2.9 + .2), -10 + t * (HB + 20)) for t in np.linspace(0, 1, 18)], r.uniform(9, 17) * k)
                line(d, dx, [(x - q * 60 * k * np.sin(t * 2.4), -10 + t * (HB + 20)) for t in np.linspace(0, 1, 14)], r.uniform(4, 8) * k)
        return sheet(w, f, cols, fg, up, 420, .82, 9, 3, .7, seed)
    def far():
        s = rings(1600, 7, 1.1, C('54303a 613840 724448'), 3, fog); r = np.random.default_rng(2); [glow(s, int(r.integers(10, 1590)), int(r.integers(40, 300)), C('ff9a4a')[0], 2) for _ in range(12)]; return s
    return dict(rock=C('0c070c 170d13 24141b 371f25 543032 80493f b57659'), lip=C('7a4438 ad6a48 df9e62 ffdc9c'), fog=C('6c3838')[0], stone=roots(19), blocks=.05, jag=7, haze=(.52, 95.), seed=19, bone=C('38242a 62424 2 97705e c49e7c e6cb9e fbecc8'.replace('62424 2', '624242')), drift=[('ffb45a', 40, .3, 1.1, 1), ('ffe6a8', 12, .2, 1.8, 1), ('4c2a30', 18, -.6, .6, 2)],
        under=['What Was There', 'The Pocket', 'What Was Dark', 'The Landing'],
        grow=grow([(.14, grass(C('543032 80493f b57659'), 3, 9)), (.04, thing(pebble, 'rock')), (.012, thing(boulder, 'rock', 6)), (.012, thing(ribs, 'bone')), (.012, thing(swords)), (.012, thing(skull, 'bone')), (.02, thing(candles, C('241318 5b3436 a0705c e6c394 ffb84e fff3c0'), 5))], [(.22, hang(C('371f25 543032 80493f'), 10, 60)), (.04, chain(C('24141b 80493f'), 14, 70)), (.012, thing(nest, C('120a0e 24141b 40252a 67403c 93624e c49068'), 5, 0, True))]),
        back=dict(open=[(1, lambda: sky(C('1c1220 2f1a28 4a2430 6c3236 94483c c06a44 e89a58'), (320, 210, 40, .4, C('ffd890')[0]), 400, .12, 640, 5)), (.90, far), (.72, lambda: rings(1360, 5, 1.3, C('381e28 43252e 543036'), 5, fog)), (.45, lambda: rings(1500, 3, 2., C('1a0f16 24151c 341f25'), 8, fog, 270))],
            under=[(1, lambda: sky(C('150d16 21131d 301a24 43242b 583034'), (320, 230, 80, .4, C('583034')[0]), 430, .12, 640, 6)), (.80, lambda: rings(1200, 6, 1., C('331b26 3e222b 4d2d33'), 9, f2)), (.55, lambda: rings(1500, 4, 1.8, C('140b12 1c1118 291a20'), 11, f2))]))

def finish():                                            # word: THE GOLD GATE. Black pillars before a sun that fills the sky
    fog = C('eebc6a')[0]
    def row(w, xs, wd, t, cols, seed, up, cap=8, most=.9):
        def f(d, dx, r):
            for i, x in enumerate(xs): b = 0 if i % 3 != 1 else 24; pillar(d, dx, x, wd, t + (r.uniform(40, 130) if b else 0), cap, 10, b); box(d, dx, x - wd * .7, 392, x + wd * .7, HB); [line(d, dx, [(x + q * wd * .22, t + 40), (x + q * wd * .22, 392)], .8, 0) for q in ((-1, 0, 1) if wd > 24 else ())]
            for a, b in zip(xs[:-1], xs[1:]):
                if r.random() < .6 and b - a < 260: line(d, dx, [(a + (b - a) * u, t + 4 - 22 * np.sin(np.pi * u)) for u in np.linspace(0, 1, 12)], wd * .22)
        return sheet(w, f, cols, fog, up, 410, most, 9, 2, .62, seed)
    return dict(rock=C('0b090c 15110f 221b15 35291c 54412a 866a40 c09c5c'), lip=C('8a6a3e c49a54 f0cf86 fff6d2'), fog=C('e0b468')[0], stone=laid(26, 58), blocks=.04, jag=3, haze=(.55, 95.), seed=21, bone=C('4a3a2c 7a6248 ab8f66 d6bb88 f2dfb0 fffbe6'), drift=[('fff6d2', 60, .3, .5, 1), ('ffd27a', 16, .5, .9, 2)], under=[],
        grow=grow([(.08, grass(C('54412a 866a40 c09c5c'), 3, 8)), (.04, thing(pebble, 'rock')), (.012, thing(boulder, 'rock', 6)), (.016, thing(statue, C('120f0e 251d17 44362 4 74593a b08c54 f0d08a'.replace('44362 4', '443624')), 3)), (.02, thing(candles, C('241a12 5b4630 a08050 e6cb90 ffb84e fff3c0'), 5))], [(.10, chain(C('221b15 866a40'), 14, 70)), (.016, thing(banner, C('1a0c0a 3a1410 641f16 963420 c85a2c f09a4a'), 5, 0, True))]),
        back=dict(open=[(1, lambda: sky(C('5a3424 86502c b87434 dc9a44 f2c062 fbe08e fff4c4'), (320, 190, 92, .75, C('fffbe4')[0]), 380, .08, 640, 5)), (.90, lambda: row(1500, list(range(60, 1500, 125)), 20, 120, C('b9803c c88f46 dba558'), 3, 200)), (.72, lambda: row(1360, (110, 290, 470, 860, 1040), 34, 60, C('74502a 845d32 9f743e'), 4, 220)), (.45, lambda: row(1500, (220, 980), 60, -40, C('2e2218 3a2b1e 503c28'), 5, 260, 0, .82))]))

def shop():                                              # a warm room full of things that belonged to somebody
    f = C('6a4830')[0]
    def jars(d, dx, r):
        for y in (110, 170, 230, 290):
            box(d, dx, -dx, y, 1300 + dx, y + 5); x = 10
            while x < 1290: k = r.uniform(7, 14); (disc(d, dx, x, y - k * .9, k * .7, 255, k * .9), box(d, dx, x - k * .3, y - k * 2.2, x + k * .3, y - k)) if r.random() < .7 else box(d, dx, x - k * .6, y - k * 1.5, x + k * .6, y); x += k * r.uniform(1.8, 3.4)
    return dict(rock=C('0c080a 171011 251919 382522 543830 7c5642 ab7f5a'), lip=C('7c5642 ad7f56 d9ae76 fbe3ae'), fog=C('7a5438')[0], stone=laid(12, 70), jag=2, haze=(.42, 90.), seed=23, bone=C('38262 4 624a40 957460 c2a27e e6cfa0 fbf0cc'.replace('38262 4', '382624')), drift=[('fbe3ae', 26, .1, .12, 1)], under=[],
        grow=grow([(.04, thing(books, C('0c090e 241a22 47303a 7a4a44 b08058 ecd6a4'), 7)), (.04, thing(candles, C('241318 5b3436 a0705c e6c394 ffb84e fff3c0'), 5))], [(.10, chain(C('251919 7c5642'), 10, 40)), (.05, hang(C('382522 543830'), 8, 26, 2))]),
        back=dict(open=[(1, lambda: sky(C('2a1a18 3c251f 543428 704732 8f5f40 ae7c52'), (320, 210, 70, .5, C('ae7c52')[0]), 430, .08, 640, 5)), (.85, lambda: sheet(1300, jars, C('4e3226 5b3b2c 6e4a36'), f, 260, 430, .6, 9, 1, .9, 4)), (.5, lambda: sheet(1400, lambda d, dx, r: [(pillar(d, dx, x, 34, -10, 0), line(d, dx, [(x + 17, 40), (x + 90, -10)], 6)) for x in (120, 820)], C('1f1312 2a1a18 3a2621'), f, 280, 430, .6, 9, 2, .7, 4))]))
def of(name): return dict(Emberfall=emberfall, Start=start, Right=right, Mire=mire, CinderWorks=cinder, Spires=spires, DimArchive=archive, MirrorLake=lake, Ascent=ascent, Finish=finish, Shop=shop)[name]()
