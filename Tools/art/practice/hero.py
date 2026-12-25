# The hero in his three states. A dead bird of black coal with a spark in the breast: whole he is a hole in the fog with one glint;
# broken, the light stands in a net that starts at the breast and thins out; nearly gone, he is a fire that still wears a few black plates.
from bones import *
W, H, GY = 660, 760, 712

def head(c, o, a, k=1., z=30):
    X = lambda p: xf(p, o, a, k); D = lambda x, y: X([(x, y)])[0]
    c.tube(X([(10, 6, 34, z), (-26, -4, 42, z), (-60, 0, 34, z)]), 'coal', k=10); c.tube(X([(-52, 26, 11, z), (-112, 31, 10, z), (-164, 31, 4, z)]), 'coal', k=3, p=1.5)
    c.tube(X([(-60, 4, 28, z + 3), (-104, 5, 25, z + 4), (-148, 12, 18, z + 4), (-184, 26, 8, z + 4), (-196, 40, 1.6, z + 4)]), 'coal', k=3, p=1.3); c.tube(X([(-14, -32, 6, z + 24), (-42, -28, 9, z + 30), (-68, -15, 7, z + 30), (-88, -4, 3, z + 24)]), 'coal', k=5)
    c.groove(X([(-46, 28), (-84, 23), (-130, 24), (-186, 33)]), 2.2 * k, 7 * k, shade=.9, ends=(.4, .2)); pit(c, *D(-50, -8), 14 * k, 9 * k, 12 * k, a); return D

def body(seed=5, hk=.66):
    c = Clay(W, H, seed); c.tube([(306, 372, 46, 0), (344, 424, 58, 0), (398, 484, 50, 0), (452, 540, 24, 0)], 'coal', k=16); c.tube([(322, 372, 45, 4), (288, 316, 28, 10), (288, 258, 21, 16), (304, 214, 22, 22), (300, 194, 24, 26)], 'coal', k=20); return c, head(c, (300, 190), -.05, hk)

def coal(c, seed, rim=1.):                        # black that is a thing and not a hole: flat broken faces, a few of them catch the light
    ids, e, p = plates(c.h, c.w, 21, seed, .12); r = rng(seed); t = r.normal(0, 1, (len(p), 2)); yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4'); c.z = np.where(c.body, c.z + (t[ids, 0] * (xx - p[ids, 0]) + t[ids, 1] * (yy - p[ids, 1])).astype('f4') * .20, c.z)
    c.light(amb=.03, bounce=0, back=.10, ao=.9); n = noise(c.h, c.w, 30 * SS, seed + 3, 2); c.tone = np.clip(.030 + .055 * c.lit + rim * .26 * step(.72, .98, c.lit + .13 * n), .02, .5); c.lines(width=2, dark=.6); return e

def blade(P, hilt, tip, seed, glowing=0.):         # a long black splinter. No guard, no pommel: a feather of iron, chipped
    r = rng(seed); a, b = np.array(hilt, 'f4'), np.array(tip, 'f4'); L = np.hypot(*(b - a)); d = (b - a) / L; n = np.array([-d[1], d[0]]); up, dn = [], []
    for q in np.linspace(0, 1, 16): w = 12.5 * min(1, .45 + q * 3) * (1 - max(0, q - .55) ** 1.6 * 3.65); up.append(a + d * L * q - n * w * .42 + n * r.normal(0, .5)); dn.append(a + d * L * q + n * w * (.58 + (r.random() < .25) * -.16))
    c = Clay(W, H, seed); c.blob(up + dn[::-1], 7, 7, 'iron', smooth=False, z=60); c.light(amb=.03, bounce=0); c.tone = np.clip(.03 + .05 * c.lit, 0, 1); P.clay(c)
    P.stroke([p + n * 1.2 for p in up[1:]], 2.6, .60 if not glowing else .8, 1., 'iron' if not glowing else 'fire', dry=.12, seed=seed, ends=(.2, .5)); P.stroke([a - d * 34, a], 7, .03, 1., 'coal', dry=0, ends=(1, 1))

# game: six sheets instead of one (tail, far leg, near leg, body, wing, ruff), for hero_move.py. Without blade and flames: those live in the
# game and move by themselves. Head and eye are larger, because there he is ninety dots high.
def draw(state, game=False):
    P = Paint(W, H, 37 + state); S = [P] * 6; r = rng(50 + state); c, D = body(5, .80 if game else .66);
    if game: S = [Paint(W, H, 37 + state) for _ in range(6)]
    Ta, Fa, Ne, Bo, Wi, Ru = S; chest = (322, 396); FI = NAMES.index('fire'); yy, xx = np.mgrid[0:P.h, 0:P.w].astype('f4'); far = np.hypot(xx - chest[0] * SS, (yy - chest[1] * SS) * .85) / SS
    g = Clay(W, H, 12); leg(g, (350, 476), (376, 588), (318, 706), .62, -1, 108, 32, seed=9, skin='coal', z=30, thigh=1.1); f = Clay(W, H, 11); leg(f, (380, 480), (432, 592), (404, 704), .56, -1, 104, 30, up=.35, seed=4, skin='coal')
    w = Clay(W, H, 9); w.blob([(300, 350), (340, 330), (400, 380), (470, 480), (540, 640), (440, 560), (360, 480), (310, 420)], 40, 50, 'coal'); w.light(amb=.05, back=.2, bounce=0)
    if state == 3 and not game:                    # nothing holds the fire any more: it is torn off his back and blown behind him
        src = (c.body & (yy < 520 * SS)) | (w.body & (yy < 560 * SS)); P.burn(src, -.92, 250, 5, wide=26, hot=(.34, .86)); P.burn(src, -1.06, 150, 8, wide=17, hot=(.46, 1.))
    miss = {1: .03, 2: .16, 3: .50}[state]; br = {1: .05, 2: .35, 3: .5}[state]; K = dict(mat='coal', limit=.42); FL, CV, LN = ({**FLIGHT, 'edge': .55, 'streak': .08, 'shaft': .5, 'lose': 0.}, {**COVERT, 'edge': .45, 'streak': .10, 'lose': 0.}, {**LANCE, 'edge': .30, 'streak': .12, 'lose': 0.})
    group(Ta, [(430, 510), (470, 550)], {1: 8, 2: 6, 3: 4}[state], (190, 150), 22, (.62, .86), 21, broke=.15 + br * .5, miss=0, wob=.05, own=.045, mat='coal', **{**FLIGHT, 'edge': .5, 'shaft': .4})
    # the flame stands behind the skull, so that the skull itself cuts its foot off
    hd = c.body & (yy < 186 * SS) & (yy > 160 * SS); o = lambda q0, q1: hd & (xx > q0 * SS) & (xx < q1 * SS)
    if state == 1 and not game: P.flame(302, 172, 6.5, 44, 21, lean=.34, tongues=2)
    if state == 2 and not game: P.burn(o(276, 318), -1.02, 150, 6, wide=19, hot=(.40, 1.))
    if state == 3 and not game: P.burn(o(262, 322), -.98, 230, 9, wide=24, hot=(.40, 1.))
    f.light(amb=.03, bounce=0); f.tone = np.clip(.025 + .05 * f.lit, 0, 1); Fa.clay(f); coal(g, 14, .9); Ne.clay(g); coal(c, 5); Bo.clay(c); own = ((Bo, c.body.astype('f4')), (Ne, (g.body & ~c.body).astype('f4'))); skin = nd.gaussian_filter((c.body | g.body).astype('f4'), .8)
    for q in S: q.lit = np.clip(.030 + .10 * nd.gaussian_filter(w.lit, 5 * SS) ** 1.5, 0, 1)
    def cracks():                                  # between the skin and the feathers, so that feathers lie over the light
        if state == 1: a, core = net(P, skin * (far < (140 if game else 60)), (316, 392), 7, n=4, reach=120 if game else 46, width=9 if game else 2.6, fork=.25, stepl=(6, 13), dirs=[-1.2, .7, 2.4, 1.6]); k = np.clip(1 - far / (170 if game else 62), 0, 1)
        else: a, core = net(P, skin, (318, 392), 7, n=8, reach=330, width=8.5, fork=.34, stepl=(9, 21), dirs=[-1.75, -1.4, -.6, .15, .75, 1.15, 1.7, 2.6]); k = np.clip(1 - far / 330, 0, 1)
        for q, m in own: q.over(slice(None), slice(None), np.clip(.40 + .16 * core * (state > 1) + .42 * k ** 1.4, .36, 1), a * m, FI); q.G += (nd.gaussian_filter(a, 6 * SS) * .75 * (q.M != FI) * q.A * m)[..., None] * hexc('#e2560f')
    if state < 3: cracks()
    else:                                          # the skin is fire now; what is left of the shell are single hard plates that swim on it
        ids, e, pp = plates(P.h, P.w, 33, 71, .16); rr = rng(4); q = pp / SS; hx = D(-104, 8); mask = np.hypot(q[:, 0] - hx[0], (q[:, 1] - hx[1]) * 1.35) < 78; dq = np.hypot(q[:, 0] - 322, q[:, 1] - 392); keep = (rr.random(len(pp)) < np.clip((dq - 26) / 210, 0, .62)) | mask | (q[:, 1] > 596)
        size = np.where(mask[ids], 1.1, 2.2 + 7 * np.clip(1 - far / 230, 0, 1) ** 2); hole = np.where(keep[ids], step(size + 1.0, size - .3, e), 1.) * skin; n = noise(P.h, P.w, 20 * SS, 63, 3, .5, 2.2); rim_ = nd.distance_transform_edt(skin > .5).astype('f4') / SS
        t = .55 + .44 * np.clip(1 - far / 165, 0, 1) + .12 * n - .16 * step(12, 0, rim_ + 3 * n) - .12 * keep[ids]; [q.over(slice(None), slice(None), np.clip(t, .32, 1), hole * m, FI) for q, m in own]
    group(Wi, [(384, 440), (440, 486)], 8, (230, 180), 26, (.98, .74), 31, broke=br, miss=miss, wob=.025, clump=.03, bend=(.04, .03), **K, **FL); group(Wi, [(346, 404), (430, 440)], 9, (136, 120), 27, (1.02, .66), 32, broke=br * .6, miss=miss, wob=.04, **K, **FL)
    if not game: blade(P, (404, 470), (596, 694), 3, state == 3)
    group(Wi, [(346, 384), (410, 408)], 8, 78, 24, (1.05, .62), 33, wob=.07, miss=miss, **K, **CV); group(Wi, [(336, 358), (390, 374)], 8, 62, 21, (1.05, .58), 34, wob=.1, miss=miss, **K, **CV)
    # the ruff: long thin feathers that lie close and stand off only at their ends; the back of the skull runs out into them
    for j, (ln, m, l, an) in enumerate([([(258, 350), (276, 408), (316, 452)], 11, 62, (1.45, .95)), ([(262, 300), (264, 352), (286, 396)], 10, 58, (1.5, 1.1)), ([(326, 300), (346, 340), (372, 372)], 11, 66, (1.05, .72)), ([(312, 236), (316, 284), (334, 322)], 12, 62, (1.12, .92)), ([(314, 178), (322, 206), (320, 244)], 12, 58, (.62, 1.02)), ([(296, 164), (316, 176), (322, 200)], 9, 46, (.30, .74))]): group(Ru, ln, m if state < 3 else m // 2, l, 9.5, an, 41 + j, wob=.10, miss=miss, clump=.10, bend=(.05, .06), **K, **LN)
    def warm(*a, air=0., **k):
        for q in dict.fromkeys(S): q.warm(*a, air=0. if game else air, **k)
    if state == 2:                                 # a little light on the feathers that lie beside the cracks, and embers at the ends of a few
        warm(chest[0], chest[1], 120, .55, air=0.)
    if state == 1: warm(306, 146, 34, .5, air=.35)
    if state == 2: warm(316, 122, 80, .55, air=.35)
    if state == 3: warm(340, 360, 270, .8, air=.42); warm(340, 380, 430, .25, air=.5, color='#a63a0c')
    x, y = D(-52, -7)[:2]; er = {1: 4.0, 2: 4.4, 3: 4.8}[state] * (3.9 if game else 1); Bo.stroke([(x - er * 1.7, y + 1.5), (x, y - .6), (x + er * 1.6, y - 2.2)], er * .95, .93, 1., 'fire', dry=0, ends=(.3, .3)); Bo.stroke([(x - er * 2.2, y - 1.8), (x, y - 4.6), (x + er * 2.2, y - 5.8)], er * 1.1, .02, 1., 'coal', dry=0, ends=(.4, .4))
    return [q.finish(tear=.9, unify=.10, grain=.02) for q in S] if game else P.finish(tear=.9, unify=.10, grain=.02)

if __name__ == '__main__':
    import sys; from concurrent.futures import ProcessPoolExecutor as Ex
    out = sys.argv[1] if len(sys.argv) > 1 else 'hero.png'
    with Ex(3) as ex: ims = list(ex.map(draw, (1, 2, 3)))
    for i, im in enumerate(ims): np.save(out[:-4] + f'_{i + 1}.npy', im)
    bg = floor(ash(W * 3 + 330, H + 60), GY)
    for i, im in enumerate(ims): lay(bg, im, i * W, 0); lay(bg, im, W * 3 + 10 + i * 105, GY - GY * .15 + 1, .15)
    save(bg, out)
