# THE SHROUD EATER (Scavenger). It wears the burial cloth of the one it ate last; what is left of him still hangs out of it.
#   python3 scavenger.py        -> Scavenger.png, Scavenger.json        python3 scavenger.py key n -> looks/scav_n.png, the key poses in the game
import sys; from kit import *
W, H, OX, OY, Q = 160, 104, 54, 94, .63       # Q: dots for one unit of the shapes below
INK, K, F, G = '0b0a10', '19151f', '302935', '5a6674'               # feathers
L1, L2, L3 = 'd9ccab', 'a08e76', '64545a'                         # linen
B1, B2 = '842428', '4c1622'                                    # old blood
R1, R2 = 'bd6a58', '86393a'                                    # bare skin
H1, H2 = 'f2e4bc', '8f7458'                                    # beak and bones
S1, S2 = '9a8078', '5c4a50'                                    # legs
HS = 1.2; EYE = 'ff6a2e'
def leg(p, hip, foot, lift, near):
    c, d = (S1, S2) if near else (S2, K); f = (foot, lift); k = ((hip[0] + f[0]) / 2 - 5, (hip[1] + lift) / 2 + 1.5)
    p.tube([hip, k], 13, 6, F if near else K); p.blob([(k[0] - 4, k[1] + 5), (k[0] + 4, k[1] + 4), (k[0] + 2, k[1] - 2, 1), (k[0], k[1]), (k[0] - 3, k[1] - 3, 1)], F if near else K); p.tube([k, (f[0] - 1, f[1] + 2)], 4, 3, c)
    if near: p.tube([(k[0] + 1.5, k[1]), (f[0] + .5, f[1] + 2)], 1.4, 1.2, d)
    a = -25 if lift > 2 else 0; t = at(f, a)
    for q in (((-1, 2.4), (4, 3), (8, 2), (10, -.5, 1), (7, .4), (3, -.5)), ((0, 2), (-4, 1.5), (-6, -.5, 1), (-2, -.5))): p.blob([t(z) for z in q], c)
    near and [p.dot(*t(z), INK) for z in ((9, 1), (10, 0), (4, 0))]
def fan_(p, T, w, back, far=False):                       # the wings that were under the cloth: ragged, black, far too big
    was = p.a.copy(); p.a[:] = ''; s = T((4, 37)) if not far else T((13, 37)); b = (165 - 62 * w) - far * 30 + back; z = (.55 + .45 * min(w, 1)) * .82; el = at(s, b + 28)((11 * z, 0)); wr = at(el, b - 12)((15 * z, 0)); c, c2 = (K, K) if far else (F, K)
    p.blob([s, el, wr, at(wr, b + 70)((13 * z, 0)), at(el, b + 88)((15 * z, 0)), at(s, b + 80)((6, 0))], c2)
    for i in (2, 1, 0): o = tuple(el[k] + (wr[k] - el[k]) * (.15 + .33 * i) for k in (0, 1)); t = at(o, b + 112 - 9 * i); l = (16 + 2 * (i % 2)) * z; p.blob([t(q) for q in ((-3, -3.5), (l * .6, -3), (l, .5, 1), (l * .6, 3), (-3, 3))], c if i % 2 else c2); far or p.line([t((3, -2)), t((l - 2, 0))], G)
    for i in range(5)[::-1]:
        t = at(wr, b - 2 + i * 21); l = (27, 25, 21, 20, 15)[i] * z; p.blob([t(q) for q in ((-4, -2.5), (l * .5, -3.4), (l * .8, -2.4), (l, .4, 1), (l * .72, 2.6), (l * .4, 2.6), (-3, 2.5))], c if i % 2 == 0 else c2); far or p.line([t((1, -1.6)), t((l * .55, -2.4)), t((l - 2, -.6))], G)
    p.tube([s, el, wr], 8, 4.5, c); far or p.tube([at(s, 0)((1, 2)), at(el, b)((-1, -2.6)), at(wr, b)((1, -2))], 1.6, 1.6, G)
    m = p.full(); far and p.a.__setitem__(inner(m), G); p.a[~m] = was[~m]     # a cold edge keeps the far one alive in the dark
def scav(near=(8, 0), far=(-6, 0), bob=0, tilt=0, lean=0, head=(33, 21), ha=-32, gape=0., sway=0., bone=0., eye=EYE, wings=0., glint=False, taut=0., back=0.):
    p = Pic(W, H, OX, OY, Q); hip = (-2 + lean, 20 - bob); r = rot((-2, 20), tilt); T = lambda q: (r(q)[0] + lean, r(q)[1] - bob) + tuple(q[2:])
    leg(p, (0 + lean, 19 - bob), far[0], far[1], False)
    wings and fan_(p, T, wings, back, True)
    # body of black feathers
    body = p.blob([T(q) for q in ((-16, 16), (-8, 36), (8, 41), (19, 36), (22, 27), (16, 20), (6, 15), (-6, 15))], F)
    p.blob([T(q) for q in ((-6, 8), (6, 14), (16, 17), (23, 28), (16, 24), (6, 20), (-8, 20))], K, body)
    for i, (x, y, l) in enumerate(((19, 26, 7), (15, 21, 8), (10, 18, 7), (4, 17, 5))): p.blob([T(q) for q in ((x - 3, y + 2), (x + 3, y + 3), (x - 1, y - l, 1))], K if i % 2 else F)
    for q in (((9, 30), (15, 30), (17, 22), (14, 18, 1), (11, 23))  ,): p.blob([T(z) for z in q], G, body); p.blob([T((z[0] - 2, z[1] - 1) + tuple(z[2:])) for z in q], F, body)
    leg(p, (3 + lean, 19 - bob), near[0], near[1], True)
    wings and fan_(p, T, wings, back)
    # the shroud: dry linen over the hump, torn to strips where it drags
    s = sway; D = lambda x, y, k: (x + s * k + lean, max(0, y - bob * .4), 1)
    cloth = p.blob([T(q) for q in ((15, 39, 1), (9, 43.5), (0, 43.5), (-7, 40, 1), (-12, 38.5), (-17, 33), (-20, 26, 1), (-24, 20), (-27, 10))] + [D(-34, 0, 1), D(-27, 2, .9)[:2], D(-25, 0, .8), D(-20, 9, .6), D(-17, 2, .6), D(-13, 15, .4), D(-11, 11, .3)] + [T(q) for q in ((-7, 16, 1), (-6, 11, 1), (-3, 20), (3, 29), (11, 33))], L2)
    p.blob([T(q) for q in ((15, 39, 1), (9, 46), (-4, 45), (-16, 40), (-24, 27), (-30, 10, 1), (-23, 18), (-19, 25, 1), (-14, 31), (-6, 36, 1), (4, 38))], L1, cloth)
    for a in (((8, 37), (-2, 27), (-9, 12, 1), (-7, 22), (0, 32)), ((-12, 30), (-20, 17), (-26, 2, 1), (-22, 20))): p.blob([T(q) for q in a], L3, cloth)
    # blood that ran down from where the head goes in
    p.blob([T(q) for q in ((15, 41, 1), (9, 42.4), (2, 42), (2, 39), (7, 37.5), (12, 35, 1))], B1, cloth)
    for x, y, l, w in ((2, 40, 7, 3), (5, 39, 13, 2.6), (9, 38, 6, 3)): p.tube([T((x, y)), T((x - l * .28, y - l))], w, 1.6, B1, cloth)
    # the cords it was tied with when it was still a grave
    for a in (((-8, 41), (-8, 33), (-11, 23), (-11, 12)),): p.tube([T(q) for q in a], 2, 2, B2, cloth)
    kn = at(T((-8, 39.5)), tilt + 62); [p.blob([kn(z) for z in q], c) for q, c in ((((0, 0), (-7, 4, 1), (-3, 4), (1, 1)), L2), (((0, 0), (-1, 5), (-2, 8, 1), (3, 3), (3, 1)), L1), (((-1.5, -1), (-1, 1.6), (2, 1.4), (1.6, -1)), B2))]
    # what is left of him: one wing, picked clean
    sh = T((6, 31)); el = at(sh, -48 + bone * .5)((6.5, 0)); wr = at(el, -100 + bone)((6.5, 0)); px, py = (round(wr[0] * Q), round(wr[1] * Q)); sl = np.tan(np.deg2rad(np.clip(bone, -40, 40)))
    hand = [(px + i + round(sl * j), py - j) for j, r in enumerate(('.###.', '#.#.#', '#.#.#', '..#..')) for i, ch in zip(range(-2, 3), r) if ch == '#']     # three fingers, set dot by dot
    p.tube([sh, el, wr], 6.5, 6.5, K); ins = p.full(); [p.dot((x + i) / Q, (y + j) / Q, K, ins) for x, y in hand for i in (-1, 0, 1) for j in (-1, 0)]
    p.tube([sh, el], 2, 2, H1); p.line([el, wr], H1); p.line([(el[0] + 1 / Q, el[1]), ((el[0] + wr[0]) / 2 + 1 / Q, (el[1] + wr[1]) / 2)], H1); [p.dot(x / Q, y / Q, H1) for x, y in hand]
    # neck: old skin over a spine
    n0 = T((15, 32)); h = head; mid = ((n0[0] + h[0]) / 2 + 3.5, max(n0[1], h[1]) + 2.5 if h[1] < n0[1] + 6 else (n0[1] + h[1]) / 2)
    mid = tuple(a + (b - a) * taut for a, b in zip(mid, ((n0[0] + h[0]) / 2 + 1, (n0[1] + h[1]) / 2 + 1)))
    q = smooth([n0, mid, h], False); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    nk = p.tube([n0, mid, h], 13, 8, R2)
    for k in (5, 9, 13): z = q[k] + n[k] * (6.4 - k * .16); p.blob([tuple(z - d[k] * 2.2 - n[k]), tuple(z + n[k] * 1.6), tuple(z + d[k] * 2.2 - n[k])], R1)
    p.tube([tuple(a + b * 3.4) for a, b in zip(q, n)][::3], 4, 2, R1, nk); p.tube([tuple(a - b * 4.6) for a, b in zip(q, n)][::3], 5, 3, B2, nk)
    for k in (): p.line([tuple(q[k] + n[k] * 2), tuple(q[k] - n[k] * 3 - d[k])], B2, nk)
    # the cowl
    cw = p.blob([T(z) for z in ((7, 42, 1), (14, 43), (20, 39), (22, 31), (18, 22, 1), (17, 27), (13, 25, 1), (14, 33), (11, 38))], L1); p.blob([T(z) for z in ((18, 41), (23, 36), (22, 29), (18, 22, 1), (18, 31))], L2, cw); p.blob([T(z) for z in ((10, 41, 1), (15, 39), (17, 31), (16, 26, 1), (14, 34))], L3, cw)
    # head: bare bone in front, skin behind
    t = at(h, ha, HS); u = at(t((2, -2)), ha - gape * 34, HS)
    p.blob([u(z) for z in ((-4, 0), (8, 0), (19, 1, 1), (9, -3), (0, -3.5))], H2); gape > .2 and p.blob([u(z) for z in ((0, 0, 1), (4, 4), (11, 1.5, 1), (4, .5))], B1)
    hd = p.blob([t(z) for z in ((-7, 0), (-5, 5), (1, 6), (7, 4), (7, -3), (0, -5), (-6, -4))], R2); p.blob([t(z) for z in ((-8, 2), (-4, 7), (4, 7), (7, 4), (0, 3.6), (-4, 2))], R1, hd)
    bk = p.blob([t(z) for z in ((0, 4.5, 1), (7, 5), (16, 3.8), (23, 1), (26, -7, 1), (21.5, -3.5), (15, -1.5), (5, -2.5), (3, 1))], H1); p.blob([t(z) for z in ((5, -.5, 1), (14, 1), (21, -1), (26, -8), (18, -6), (4, -5))], H2, bk)
    p.blob([t(z) for z in ((9, -4, 1), (13, 1.8), (17, .5), (20, 1), (23, -1.5), (27, -9, 1), (20, -5))], B1, bk); p.line([t((7, 3)), t((10, 2.6))], INK, bk)
    p.blob([t(z) for z in ((-4, 1.6), (-1.4, 3.8), (5.6, 1.7, 1), (3.4, -2), (-1.4, -2.2))], INK); p.blob([t(z) for z in ((-4, 4.4), (1, 4.8), (6.5, 2.4, 1), (1, 3.1))], R1, hd & (p.a != H1))
    e = t((1.2, .5))
    tidy(p, 3); outline(p, INK); solid(p, INK); eye and p.dot(*e, eye)
    if glint: e = t((30, -1)); [p.dot(e[0] + i * d, e[1] + j * d, H1) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) for d in (0, 1 / Q, 2 / Q)]
    return p
def smear(p, pts, c): m = Pic(W, H, OX, OY, Q); q = m.blob(pts, c); q &= ~p.full(); p.a[q] = c
def bite0():
    p = scav((12, 0), (-10, 0), 4, -12, 5, (47, 18), -12, .8, -8, 30, H1, .8, taut=1., back=42)
    for q, c in ((((34, 66, 1), (56, 56), (71, 38), (77, 17, 1), (68, 35), (54, 52)), H1), (((42, 57, 1), (57, 45), (68, 31), (76, 13, 1), (64, 30), (53, 44)), B1)): smear(p, q, c)
    return p
def dead():                                            # the cloth has it at last: it lies as the other one lay
    p = Pic(W, H, OX, OY, Q)
    for x, y, a in ((-20, 6, 158), (-22, 3, 176)): t = at((x, y), a); p.tube([t((-6, 0)), t((6, 0))], 4, 3, S2 if y > 5 else S1); [p.line([t((6, 0)), t((10, v)), t((12, v - 2))], S2 if y > 5 else S1) for v in (5, -4)]
    b = p.blob([(-20, 0, 1), (-16, 9), (-4, 15), (10, 13), (20, 5), (22, 0, 1)], F); [p.blob(q, c) for q, c in ((((10, 9), (19, 9), (30, 0, 1), (12, 0, 1)), K), (((8, 4), (16, 5), (23, 0, 1), (8, 0, 1)), F))]
    cl = p.blob([(-29, 0, 1), (-22, 7), (-13, 13), (-8, 12.4, 1), (-2, 17), (8, 17), (15, 11), (16, 5, 1), (11, 7), (9, 1, 1), (5, 5), (1, 0, 1), (-4, 4), (-9, 0, 1), (-15, 3), (-20, 0, 1)], L2)
    p.blob([(-29, 1, 1), (-22, 9), (-13, 15), (-2, 19), (9, 19), (17, 10, 1), (8, 13), (-2, 12), (-9, 9), (-20, 4)], L1, cl); [p.blob(q, L3, cl) for q in (((4, 12), (1, 5), (1, 0, 1), (-2, 5), (0, 11)), ((-12, 9), (-18, 3), (-20, 0, 1), (-22, 3)), ((10, 11), (9, 6), (9, 1, 1), (6, 5)))]
    p.blob([(15, 12, 1), (9, 15), (5, 13), (9, 10), (15, 7)], B1, cl); p.tube([(8, 13), (7, 5)], 3, 2, B1, cl); p.tube([(-8, 13), (-10, 6), (-9, 1)], 2, 2, B2, cl); kn = at((-8, 13), 20); [p.blob([kn(z) for z in q], c) for q, c in ((((0, 0), (-7, 3, 1), (-3, 4), (1, 1)), L2), (((0, 0), (-1, 4), (0, 7, 1), (3, 1)), L1))]
    nk = p.tube([(14, 8), (22, 8), (30, 3), (36, 4)], 11, 7, R2); p.tube([(14, 11), (22, 11), (30, 6), (36, 6.5)], 3, 2, R1, nk); p.tube([(16, 4), (24, 3), (31, 0)], 3, 2, B2, nk); [p.line([(x, 12), (x + 1, 4)], B2, nk) for x in (20, 25)]
    t = at((39, 4), 2); p.blob([t(z) for z in ((0, -1), (9, -1), (19, -4.4, 1), (4, -4.4), (0, -3))], H2); p.blob([t(z) for z in ((-6, 0), (-4, 4), (2, 5), (7, 3.5), (6, -2), (0, -4), (-5, -4))], R2); p.blob([t(z) for z in ((-6, 2), (-3, 6), (4, 6), (7, 3), (0, 3))], R1); 
    bk = p.blob([t(z) for z in ((0, 4, 1), (8, 5), (16, 4.6), (23, 2.6), (26, -3, 1), (21, 0), (14, 1.2), (5, 0))], H1); p.blob([t(z) for z in ((10, -2), (14, 3), (19, 2.6), (22, 1), (26, -4))], B1, bk); p.blob([t(z) for z in ((8, -1, 1), (12, 1.4), (17, .8, 1), (15, -3, 1))], B1); p.line([t((-2, 1)), t((3, 1.6))], INK); p.line([t((-2, 2)), t((3, 2.6))], INK)
    sh = (-1, 9); el = (5, 4)
    for e in ((15, 1), (13, 3)): p.tube([el, e], 3, 3, K); 
    for e in ((15, 1), (13, 3)): p.line([el, e], H1)
    p.a[OY + 1:] = ''; tidy(p, 3); outline(p, INK); solid(p, INK); return p
def gait(i):                                           # 24 dots a round: a foot that stands goes back 3 dots a picture, five pictures long. All in dots here
    st = [(6, 0), (3, 0), (0, 0), (-3, 0), (-6, 0), (-6, 4), (0, 7), (6, 4)]; n, f = st[i], st[(i + 4) % 8]; k = i % 4; l = (i - 1) % 4; d = lambda *v: tuple(x / Q for x in v)
    drop = (1, 2, 0, -1); return dict(near=d(n[0] + 2, n[1]), far=d(f[0] - 4, f[1]), bob=drop[k] / Q, tilt=(-3, -5, -2, 0)[k], lean=-6 + (1, 2, 0, -1)[k],
        head=(28 + (0, 1, 2, 0)[l], 28 - (0, 1.6, 0, -1)[l] / Q), ha=(-32, -33, -32, -29)[l], sway=(0, 5, 3, -1)[l], bone=(18 * np.cos((i - 1) * np.pi / 4)))      # cloth, head and arm come one picture late
ST = dict(near=(7, 0), far=(-10, 0), lean=-6)
MOVES = dict(walk=[lambda i=i: scav(**gait(i)) for i in range(8)],
    idle=[lambda: scav(**ST, head=(27, 27), ha=-34), lambda: scav(**ST, bob=1, head=(27, 25.6), ha=-34, bone=4), lambda: scav(**ST, bob=1, tilt=-1, head=(26, 27), ha=-41, bone=6), lambda: scav(**ST, head=(26, 28), ha=-40, bone=2)],
    warn=[lambda: scav((9, 0), (-8, 0), 3, 2, -4, (25, 31), -14, .1, 2, 6, EYE), lambda: scav((9, 0), (-9, 0), 1, 14, -3, (26, 48), 4, .5, 5, -14, H1, .45), lambda: scav((9, 0), (-10, 0), 0, 24, -5, (17, 62), 14, .9, 8, -30, H1, .9), lambda: scav((9, 0), (-10, 0), 0, 26, -6, (15, 64), 20, 1.15, 9, -36, H1, 1., True)],
    bite=[bite0, lambda: scav((12, 0), (-10, 0), 5, -15, 5, (47, 17), -14, .1, -4, 24, H1, .6, taut=.95, back=34), lambda: scav((11, 0), (-9, 0), 3, -8, -1, (34, 23), -25, .0, 0, 10, EYE, .3, taut=.2, back=10)],
    hurt=[lambda: scav((13, 6), (-5, 0), 3, 20, -6, (2, 53), 82, 1., 12, 40, None)], dead=[dead])
def look(im, px, floor, name, k=4):              # beside the hero on the three grounds, k times as big
    hh = hero(); o = Image.new('RGB', (190 * 3, 120))
    for i, (sc, x, y) in enumerate(((1, 100, 305), (4, 20, 302), (1, 100, 305))):
        b = scene(sc, (x, y - 105, x + 190, y + 15))
        if i == 2: b = Image.new('RGB', b.size, (205, 125, 62)); ImageDraw.Draw(b).rectangle((0, 105, 190, 120), fill=(40, 26, 24))
        paste(b, hh, 4, 105 - hh.height); paste(b, im, 90 - px, 105 - floor - 1); o.paste(b, (i * 190, 0))
    big(o, k).crop((0, 0, 190 * 3 * k, 120 * k)).save(f'{HERE}/looks/{name}.png')
def sheet(moves, name, cols, notes):                # all cells are cut to the one box that holds every picture, and the foot point moves with it
    fr = [(f'{n}_{i}', image(f())) for n, v in moves.items() for i, f in enumerate(v)]; bb = [q.getbbox() for _, q in fr]; w, h = fr[0][1].size
    assert all(b[0] > 0 and b[1] > 0 and b[2] < w and b[3] < h for b in bb), (name, bb)
    x0, y0, x1, y1 = min(b[0] for b in bb) - 1, min(b[1] for b in bb) - 1, max(b[2] for b in bb) + 1, max(b[3] for b in bb) + 1; x1 += (x1 - x0) % 2; y1 += (y1 - y0) % 2; fr = [(n, q.crop((x0, y0, x1, y1))) for n, q in fr]; w, h = fr[0][1].size
    im = Image.new('RGBA', (w * cols, h * -(-len(fr) // cols))); [im.paste(q, (i % cols * w, i // cols * h)) for i, (_, q) in enumerate(fr)]
    k = dict(cw=w, ch=h, cols=cols, px=notes.pop('px') - x0, py=notes.pop('py') - y0, names=[n for n, _ in fr], **notes); im.save(f'{HERE}/{name}.png', optimize=True); json.dump(k, open(f'{HERE}/{name}.json', 'w')); print(name, {a: b for a, b in k.items() if a != 'names'}, 'colours', len(im.getcolors(999)) - 1); return dict(fr)
def board(fr, file, cols, k=3, bg=(150, 147, 123)):
    w, h = next(iter(fr.values())).size; o = Image.new('RGB', (w * cols, h * -(-len(fr) // cols)), bg); [paste(o, q, i % cols * w, i // cols * h) for i, q in enumerate(fr.values())]; big(o, k).save(f'{HERE}/looks/{file}.png')
if __name__ == '__main__' and len(sys.argv) > 2:
    im = image(MOVES['walk'][0]()); g = Image.new('RGB', im.size, (150, 147, 123)); paste(g, im, 0, 0); big(g, 7).save(f'{HERE}/looks/scav_{sys.argv[2]}.png'); look(im, OX, OY + 1, f'scav_{sys.argv[2]}_game', 3)
elif __name__ == '__main__':
    fr = sheet(MOVES, 'Scavenger', 6, dict(px=OX, py=OY - 12, k=.6, reach=50, below=12, above=2)); board(dict(list(fr.items())[:12]), 'scav_all_a', 4); board(dict(list(fr.items())[12:]), 'scav_all_b', 3)
