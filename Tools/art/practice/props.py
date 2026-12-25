# Everything that stands, hangs and lies about in the world, drawn like the hero and the scavenger: clay, one lamp, dry brush. No outlines.
# It writes into the same places of the same sheets as the old drawings (Tools/art/*.json), so no scene has to be touched.
#   py -3 props.py EmberfallScenery Assets/Sprites/Emberfall/EmberfallScenery.png out.png [names]      py -3 props.py Life Assets/Sprites/World/Life/Life.png out.png [names]
import sys, os, json
from PIL import ImageDraw
from bones import *
HERE = os.path.dirname(os.path.abspath(__file__)); FI = NAMES.index('fire')

class T:                                            # all numbers are dots of the sheet, w wide and h high, the ground is at h. Drawn m times larger
    def __init__(s, w, h, seed=1, m=3): s.w, s.h, s.m, s.seed = w, h, m, seed; s.c = Clay(w * m, h * m, seed); s.r = rng(seed)
    def k(s, p): return [tuple(float(v) * s.m for v in q) for q in p]
    def tube(s, pts, mat='rust', k=2., **kw): return s.c.tube(s.k(pts), mat, k * s.m, **kw)
    def limb(s, pts, mat='rust', wob=.12, k=2., knots=.0, **kw):       # never of one width, and here and there a knot
        q = np.asarray([list(p) + [0.] * (4 - len(p)) for p in pts], 'f4'); c = spline(q, 10); n = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, max(4, len(c) // 5)), s.r.normal(0, 1, max(4, len(c) // 5)))
        c[:, 2] = np.maximum(c[:, 2] * (1 + wob * n), .5)
        for _ in range(int(knots)): i = int(s.r.integers(3, len(c) - 3)); c[i - 1:i + 2, 2] *= s.r.uniform(1.15, 1.4)
        return s.tube(c[::2], mat, k, **kw)
    def blob(s, poly, h, soft=None, mat='stone', z=0., k=2., **kw): s.c.blob(s.k(poly), h * s.m, None if soft is None else soft * s.m, mat, k * s.m, z * s.m, **kw)
    def cut(s, pts, w=1., d=2., shade=.6, ends=(0., 0.)): s.c.groove(s.k(pts), w * s.m, d * s.m, shade=shade, ends=ends)
    def grain(s, amp=.6, thick=2.2, long=60):          # bark, fibres: the relief runs along the limb
        c = s.c; n = smear(c.flow(), thick, long, s.seed * 17); c.z = np.where(c.body, c.z + amp * s.m * SS * n, c.z)
    def faces(s, cell, steep=.34, seed=0, warp=.1, some=1.):          # stone breaks in planes
        c = s.c; ids, e, p = plates(c.h, c.w, cell * s.m, s.seed * 7 + seed, warp); r = rng(s.seed + seed); t = r.normal(0, 1, (len(p), 2)) * (r.random((len(p), 1)) < some); yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4')
        c.z = np.where(c.body, c.z + (t[ids, 0] * (xx - p[ids, 0]) + t[ids, 1] * (yy - p[ids, 1])).astype('f4') * steep - 1.2 * SS * s.m * np.exp(-e / s.m / .8) * (steep > .2), c.z)
    def end(s, gain=.6, amb=.07, brush=.09, long=30, tear=.7, before=None, after=None, bump=.12, lines=2.6, **kw):
        c = s.c; c.bump(bump * s.m, 1.4 * s.m, 4); c.light(amb=amb, **kw); c.painted(brush=brush, long=long); c.lines(lines); P = Paint(s.w * s.m, s.h * s.m, s.seed); P.lit = nd.gaussian_filter(c.lit, 3); P.m = s.m
        if before: before(P)
        P.clay(c, gain)
        if after: after(P)
        return P.finish(tear=tear, grain=.02, unify=.12)

def rim(P, a=.55, col=(.70, .64, .57)):                # what looks up catches the light of the air: a thing has to be seen before a dark wall
    al = nd.gaussian_filter(P.A, 1.4); g = np.gradient(al); n = np.hypot(*g) + 1e-6; up = np.clip((g[0] * .9 + g[1] * .35) / n, 0, 1); k = np.clip(n * 3.2, 0, 1) * up * a; P.G += (k * P.A)[..., None] * np.array(col, 'f4')
def fire(P, pts, w, t=.62, a=1.): P.stroke([(x * P.m, y * P.m) for x, y in pts], w * P.m, t, a, 'fire', dry=.1, ends=(.3, 0))

# --- Emberfall ------------------------------------------------------------------------------------------------
def roots(w, h):                                    # a wall of roots that sleeps. Woven, so that nobody looks for a gap
    t = T(w, h, 3, 2); r = t.r; ys = np.arange(-30, h + 60, 52)
    for i in range(17):
        x0 = 14 + (w - 28) * ((i * 7) % 17 + .5) / 17; a, f, p = r.uniform(10, 34), r.uniform(150, 330), r.uniform(0, 6); R = r.choice([5, 8, 12, 16, 20], p=[.2, .25, .25, .2, .1])
        t.limb([(np.clip(x0 + a * np.sin(y / f * 6.28 + p) + r.normal(0, 5), R, w - R), y, R * (1 + .12 * np.sin(y / 90 + p)), 10 * np.sin(y / 70 + p * 2)) for y in ys], knots=3)
    for i in range(16): y = r.uniform(0, h); x = r.uniform(10, w - 10); d = r.choice([-1, 1]); t.limb([(x, y, 3.2, 16), (x + d * 28, y + r.uniform(5, 30), 2.6, 20), (np.clip(x + d * 60, 4, w - 4), y + r.uniform(20, 70), 1.2, 12)])
    for i in range(26): y = r.uniform(0, h); x = r.uniform(14, w - 14); d = r.choice([-1, 1]); t.tube([(x, y, 3, 16), (x + d * 6, y - 6, 1.8, 22), (x + d * 13, y - 15, .4, 24)])
    t.grain(.5, 2.4, 80); return t.end(.52, after=lambda P: rim(P, .30))

def bough(t, p, a, L, R, depth, down=.05):           # a dead limb: it bends down at last, and more of it breaks off than ends
    r = t.r; q = [(p[0], p[1], R, p[2] if len(p) > 2 else 0)]; b = np.array(p[:2], 'f4'); stub = depth < 3 and r.random() < .3
    for i in range(5): a += r.normal(0, .15) + down * np.cos(a); b = b + turn(a, L / 5 * (.5 if stub else 1)); q.append((b[0], b[1], max(.5, R * (1 - (.5 if stub else .80 if depth > 1 else .96) * ((i + 1) / 5) ** 1.3)), q[-1][3] + r.normal(0, 2)))
    t.limb(q, knots=1)
    if depth <= 1 or stub: return
    for _ in range(int(r.integers(2, 4))): i = int(r.integers(1, 6)); bough(t, (q[i][0], q[i][1], q[i][3]), a + r.choice([-1, 1]) * r.uniform(.4, 1.0), L * r.uniform(.4, .7), q[i][2] * r.uniform(.45, .75), depth - 1, down)

def branch(w, h):
    t = T(w, h, 8, 2); t.limb([(26, h + 20, 40), (60, h - 70, 32, 4), (120, h - 160, 26, 8), (210, h - 232, 20, 8), (310, h - 262, 13, 4), (400, h - 250, 7), (450, h - 226, 1.2)], knots=5)
    bough(t, (120, h - 160, 8), -1.15, 130, 14, 3); bough(t, (210, h - 232, 6), .55, 120, 10, 3, .1); bough(t, (300, h - 262, 4), -.5, 80, 7, 2); bough(t, (66, h - 80, 8), -.1, 60, 9, 2)
    t.tube([(56, h - 96, 13, 20), (58, h - 92, 13, 20)]); t.cut([(50, h - 100), (60, h - 88)], 7, 14, .9, (1, 1)); t.grain(.6, 2.4, 80); return t.end(.55, after=lambda P: rim(P, .40))

def stump(w, h):                                    # it did not get cut, it broke: long splinters where it held longest
    t = T(w, h, 5, 3); r = t.r; top = [(86, 96), (92, 60), (97, 84), (104, 34), (111, 70), (120, 14), (128, 62), (139, 40), (146, 84), (157, 70), (166, 104), (178, 84), (184, 110), (196, 92), (206, 122)]
    t.blob([(214, 170), (232, 200), (244, 214), (60, 214), (76, 190), (84, 150)][::-1] and [*top, (208, 168), (226, 198), (240, 214), (62, 214), (78, 192), (85, 150)], 46, 60, 'rust', smooth=False, flow=np.pi / 2)
    for pts in ([(96, 170, 17, 16), (62, 196, 13, 8), (20, 212, 6)], [(200, 176, 17, 12), (238, 200, 11, 6), (286, 213, 4)], [(140, 180, 18, 34), (132, 206, 13, 26), (120, 226, 8, 10)], [(176, 186, 13, 32), (190, 212, 10, 20), (204, 226, 6)], [(80, 190, 8, 14), (50, 210, 6, 8), (34, 226, 4)]): t.limb(pts, k=8)
    for x, y0, y1 in ((104, 40, 150), (121, 24, 170), (138, 50, 140), (158, 80, 176), (180, 92, 160), (94, 80, 160)): t.cut([(x, y0), (x + r.normal(0, 3), (y0 + y1) / 2), (x + r.normal(0, 6), y1)], 1.6, 7, .7)
    pit(t.c, 146 * 3, 132 * 3, 13 * 3, 21 * 3, 60, .2); t.grain(.9, 2.6, 90); return t.end(.55, tear=1., after=lambda P: rim(P, .42))

def shell(w, h):                                    # the egg he came out of. Thick as pottery, old, stained; the back wall lies in the dark
    t = T(w, h, 9, 3); r = t.r; back = [(34, 76), (44, 40), (58, 36), (70, 52), (92, 50), (110, 22), (128, 18), (139, 36), (170, 42), (196, 58), (214, 52), (246, 74), (262, 70), (292, 94), (296, 150), (240, 186), (90, 186), (36, 150)]
    def inside(P):
        c = Clay(w * 3, h * 3, 4); c.blob([(x * 3, y * 3) for x, y in back], 30, 90, 'bone', smooth=False); c.z = np.where(c.body, -c.z * .6, c.z); c.bump(1.2, 40, 2); c.light(amb=.05, key=.5); c.painted(brush=.05); P.clay(c, .34)
        P.warm(165 * 3, 176 * 3, 330, .75, 0.); P.stroke([(x * 3, y * 3) for x, y in back[:14]], 5, .30, .8, 'bone', dry=.5)
    front = [(6, 96), (12, 58), (27, 18), (36, 24), (44, 66), (52, 78), (84, 86), (94, 112), (108, 120), (142, 116), (156, 134), (170, 138), (212, 124), (226, 104), (236, 100), (268, 104), (282, 76), (292, 70), (306, 84), (318, 104), (326, 136), (318, 164), (298, 182), (272, 196), (60, 196), (30, 176), (12, 144)]
    t.blob(front, 50, 84, 'bone', smooth=False)
    for p in ([(52, 78), (56, 104), (48, 128), (62, 160)], [(156, 134), (150, 152), (160, 172)], [(236, 100), (246, 122), (268, 138), (264, 168)], [(268, 138), (292, 136), (304, 150)], [(56, 104), (84, 126), (92, 150)], [(14, 58), (26, 84), (22, 110)]): t.cut(p, .9, 4, .85, (.8, 0))
    t.c.bump(1.6, 60, 3); t.faces(26, .10, 3, .3)
    for x, y, a in ((286, 186, .4), (24, 190, -.3)): t.blob([(x - 16, y + 4), (x - 8, y - 9), (x + 6, y - 6), (x + 17, y + 5)], 7, 6, 'bone', z=36, smooth=False)
    def rimmed(P): P.stroke([(x * 3, y * 3) for x, y in front[:20]], 4.5, .92, .75, 'bone', dry=.35, ends=(1, 1)); rim(P, .25)
    return t.end(.80, before=inside, after=rimmed, tear=.8)

def ember(w, h):                                    # a dead hearth: claws of wood round a coal that has not forgotten
    t = T(w, h, 6, 4); r = t.r; t.blob([(20, 204), (34, 184), (66, 172), (100, 168), (136, 174), (160, 188), (174, 204)], 24, 26, 'stone'); t.faces(9, .3, 2, .2, .7)
    for x, x1, y1, x2, y2, R, z in ((52, 26, 120, 56, 58, 7, 2), (140, 168, 122, 136, 62, 7, 2), (70, 52, 100, 74, 36, 5, -14), (122, 138, 96, 118, 30, 5, -14), (38, 8, 150, 14, 104, 5, 6), (152, 184, 152, 180, 112, 5, 6)): t.limb([(x, 190, R, z + 10), (x1, y1, R * .8, z + 6), ((x1 + x2) / 2, (y1 + y2) / 2 - 12, R * .5, z), (x2, y2, .5, z)], k=4)
    t.blob([(95, 74), (120, 94), (130, 126), (120, 158), (95, 172), (70, 158), (60, 126), (70, 94)], 30, 34, 'coal', z=0)
    for x, x1, x2, R in ((80, 62, 84, 5), (112, 130, 108, 5)): t.limb([(x, 196, R, 34), (x1, 160, R * .9, 40), ((x1 + x2) / 2, 132, R * .6, 40), (x2, 116, .5, 36)], k=3)
    t.grain(.4, 2., 40)
    def heart(P):
        for p, q in (([(95, 80), (99, 98), (90, 112), (97, 130), (91, 150)], 4.4), ([(90, 112), (76, 120), (70, 134)], 2.8), ([(97, 130), (112, 136), (118, 148)], 2.8), ([(99, 98), (112, 104), (120, 116)], 2.6), ([(76, 120), (72, 108)], 1.8)): fire(P, p, q, .72)
        P.warm(95 * 4, 122 * 4, 330, .8, 0.); rim(P, .3)
    return t.end(.6, after=heart)

def plat(w, h, seed):                               # a broken slab held up by roots. The top is flat, worn and light: here one can stand
    t = T(w, h, seed, 3); r = t.r; n = max(4, w // 44); under = [(w - 6 - (w - 12) * i / n, 50 + 14 * np.sin(np.pi * i / n) + r.uniform(-9, 9)) for i in range(n + 1)]
    for i in range(int(w / 24)):
        x = r.uniform(18, w - 18); L = r.uniform(26, 92) * (.5 + .5 * np.sin(np.pi * x / w)); d = r.normal(0, 9); t.limb([(x, 40, r.uniform(4, 8), -8), (x + d * .4, 40 + L * .4, 4, -8), (x + d, 44 + L * .75, 2.4, -8), (x + d * 1.8, 48 + L, .5, -8)])
    t.grain(.5, 2., 40); t.blob([(3, 12), (7, 8), (w - 8, 8), (w - 3, 13), (w - 2, 30), *under, (2, 32)], 26, 15, 'stone', smooth=False); t.faces(24, .30, 1, .12); t.faces(8, .22, 2, .2, .35)
    for i in range(max(2, w // 120)): x = r.uniform(30, w - 30); t.cut([(x, 9), (x + r.normal(0, 5), 28), (x + r.normal(0, 14), 58)], 1.3, 6, .85, (1, 0))
    def top(P): P.stroke([(x * 3, (9.6 + .5 * np.sin(x * .7)) * 3) for x in np.linspace(6, w - 6, 40)], 13, .92, 1., 'stone', dry=.2, ends=(1, 1)); rim(P, .40)
    return t.end(1.0, amb=.14, after=top, tear=.6)          # lighter than anything else here: it has to be found in the dark, in the middle of a jump

def post(w, h): t = T(w, h, 4, 3); ys = np.linspace(-32, h + 32, 21); q = 2 * np.pi / h; t.tube([(w / 2 + 4 * np.sin(y * q), y, 11 + 2 * np.sin(2 * y * q + 1)) for y in ys]); t.tube([(w / 2 + 9 * np.sin(y * q + 2), y, 4.6, 9 * np.cos(y * q + 2) + 4) for y in ys]); t.tube([(w / 2 - 8 * np.sin(2 * y * q), y, 3, 9 * np.cos(2 * y * q) + 4) for y in ys]); t.grain(.6, 2.4, 80); return t.end(.72, amb=.12, after=lambda P: rim(P, .25))
def chain(w, h): t = T(w, h, 4, 4); ys = np.linspace(-32, h + 32, 90); q = 2 * np.pi / h; [t.tube([(w / 2 + 3.4 * np.sin(5 * y * q + p), y, 3.7, 3.4 * np.cos(5 * y * q + p)) for y in ys], 'cloth', .4) for p in (0, 2.09, 4.19)]; t.grain(.4, 1.6, 30); return t.end(.80, amb=.12)

def sprout(w, h):                                   # a dead stalk with one lantern on it. The husk is skin, the light inside is the last of a fire
    t = T(w, h, 7, 5); t.limb([(36, 114, 3.4), (31, 84, 2.7), (27, 52, 2.2), (33, 22, 1.8), (45, 12, 1.5), (52, 20, 1.3)], knots=2); t.limb([(31, 84, 1.8), (18, 76, 1.2), (12, 84, .4)]); t.limb([(28, 60, 1.6), (17, 48, 1.), (14, 38, .4)]); t.limb([(36, 114, 2.4), (46, 104, 1.6), (56, 108, .5)])
    ribs = [[(52, 20, 2, 6), (52 + 17 * s, 32, 1.2, 12 * c), (52 + 19 * s, 46, 1.1, 13 * c), (52 + 9 * s, 60, .9, 9 * c), (52, 70, .5, 4)] for s, c in ((-1, 0), (-.55, 1), (.1, 1.2), (.68, .9), (1, 0))]
    for q in ribs: t.tube(q, 'skin', 1.)
    def glow(P):
        yy, xx = np.mgrid[0:P.h, 0:P.w].astype('f4') / (SS * 5); d = np.hypot((xx - 52) / 17.5, (yy - 45) / 24.); d = np.where(yy > 45, np.hypot((xx - 52) / (17.5 * np.clip(1.15 - (yy - 45) / 34, .05, 1)), (yy - 45) / 27), d); n = noise(P.h, P.w, 5 * SS * 5, 3, 3); P.over(slice(None), slice(None), np.clip(.86 - .42 * d ** 2 + .07 * n, .3, .95), np.clip((1 - d) * 14, 0, 1) * .96, FI)
    return t.end(.62, before=glow, after=lambda P: rim(P, .3), tear=.5)

def spikes(w, h):                                   # ribs and thorns, pale, all pointing up: nobody has to be told
    t = T(w, h, 11, 4); r = t.r
    for z, lo, hi, step_, R in ((-16, 46, 80, 21, 9.), (0, 34, 87, 19, 9.)):
        x = 3 + r.uniform(0, 5)
        while x < w - 3: H = r.uniform(lo, hi); d = r.normal(0, 6); a = r.normal(0, 3); t.tube([(x, h + 6, R * r.uniform(.8, 1.25), z), (x + d * .3 + a, h - H * .5, R * .62, z + 3), (x + d * .8, h - H * .86, R * .26, z + 3), (x + d, h - H, .3, z + 2)], 'bone', 1., p=1.7); x += step_ * r.uniform(.7, 1.3)
    t.c.bump(.5, 14, 3); return t.end(1.25, amb=.12, after=lambda P: rim(P, .5), tear=.5)

def sleeper(w, h):                                  # a great bird that lay down and did not get up again. Head on its own back, grown into the ground
    t = T(w, h, 13, 3); K = 3; t.blob([(14, 262), (60, 244), (200, 238), (350, 246), (410, 262)], 12, 20, 'stone'); t.faces(12, .25, 1, .2, .7)
    t.blob([(96, 220), (112, 178), (152, 138), (212, 108), (276, 104), (330, 128), (352, 182), (340, 232), (280, 250), (150, 250)], 74, 96, 'feather')
    neck = t.tube([(326, 196, 34, 20), (356, 150, 25, 40), (350, 104, 20, 52), (314, 78, 17, 60), (278, 80, 17, 64)], 'skin', 10)
    t.tube([(286, 82, 22, 58), (262, 86, 21, 60), (246, 92, 15, 60)], 'skin', 8); t.tube([(248, 92, 11, 62), (220, 104, 8, 62), (190, 122, 4.6, 58), (172, 138, 1., 54)], 'bone', 4, p=1.6); t.cut([(246, 100), (214, 113), (180, 134)], 1., 3.5, .8, (.4, 0)); t.c.wrinkles(np.asarray(neck) if len(neck) else neck, .05, .92, 22, 5, 3., seed=5, shade=.4)
    t.cut([(268, 80), (260, 85), (251, 83)], 1.4, 5, .9, (.4, .4)); t.c.bump(1.4, 26, 6)
    def plumes(P):
        P.take(t.c.lit, 7); X = lambda q: [(x * K, y * K) for x, y in q]; pi = np.pi
        group(P, X([(120, 212), (170, 226), (230, 232)]), 11, [L * K for L in (118, 104, 80)], 22 * K, (pi * .97, pi * .93), 3, gain=.62, **FLIGHT); group(P, X([(330, 196), (318, 226), (290, 240)]), 10, 40 * K, 15 * K, (pi * .62, pi * .8), 14, gain=.7, **COVERT)
        for i, (ln, n, L, W, a, g) in enumerate([([(150, 176), (214, 196), (290, 206)], 13, (120, 104, 84), 21, (pi * .95, pi * .88), .82), ([(170, 148), (232, 164), (304, 178)], 13, (84, 78, 62), 20, (pi * .93, pi * .84), .95), ([(196, 124), (250, 136), (312, 150)], 12, (58, 54, 46), 18, (pi * .90, pi * .80), 1.), ([(214, 108), (262, 116), (310, 128)], 10, (40, 38, 34), 15, (pi * .88, pi * .76), 1.)]): group(P, X(ln), n, [q * K for q in L], W * K, a, 20 + i, gain=g, **(FLIGHT if i < 2 else COVERT))
        c = Clay(w * K, h * K, 5); s = T(w, h, 5, 3); s.c.r = rng(5); n2 = s.tube([(338, 176, 24, 30), (357, 142, 22, 44), (349, 102, 19, 56), (314, 79, 17, 64), (278, 81, 17, 66)], 'skin', 10); s.tube([(286, 82, 22, 62), (262, 86, 21, 64), (246, 92, 15, 64)], 'skin', 8); s.tube([(248, 92, 11, 66), (220, 104, 8, 66), (190, 122, 4.6, 62), (172, 138, 1., 58)], 'bone', 4, p=1.6)
        s.c.wrinkles(np.asarray(n2), .05, .95, 20, 6, 3., seed=5, shade=.45); s.cut([(246, 100), (214, 113), (180, 134)], 1., 3.5, .85, (.4, 0)); s.cut([(270, 78), (261, 85), (251, 82)], 1.6, 6, .95, (.5, .5)); s.c.bump(1.2, 26, 6); s.c.bump(.35, 4, 7); s.c.light(amb=.08); s.c.painted(brush=.09); s.c.lines(); P.clay(s.c, .80)
        P.lit = nd.gaussian_filter(np.maximum(s.c.lit, t.c.lit), 4); fuzz(P, X([(352, 190), (336, 214)]), 60, 26 * K, 4, ang=2.0, spread=.5, tone=.6, jit=22, width=2.4); fuzz(P, X([(296, 66), (280, 64)]), 26, 20 * K, 5, ang=-2.4, spread=.4, tone=.7, jit=8, width=2.); rim(P, .32)
    return t.end(.62, after=plumes)

# --- in every region (Tools/art/Life.json) -----------------------------------------------------------------------
def folds(t, x0, x1, y0, amp, n, seed):             # cloth or carved cloth: folds that run down and open towards the hem
    c = t.c; yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4') / (SS * t.m); q = (xx - (x0 + x1) / 2) / (1 + .006 * np.clip(yy - y0, 0, 400)); line = noise(1, 900, 900 / n / 2, seed, 2)[0]; f = np.interp(q + 3 * noise(c.h, c.w, 60 * SS * t.m, seed + 1, 1), np.linspace(-(x1 - x0) * .7, (x1 - x0) * .7, 900), 1 - 1.6 * np.abs(line))
    c.z = np.where(c.body, c.z + nd.gaussian_filter(f, 1.2 * SS) * amp * t.m * SS * step(y0, y0 + 40, yy), c.z)

def mourner(t, k, ox, oy, head=True):               # a hooded bird of stone, wings closed over the breast, beak on the breast. k: how large
    X = lambda q: [(ox + p[0] * k, oy + p[1] * k, *[v * k for v in p[2:]]) for p in q]; r = t.r
    robe = [(40, 118), (50, 84), (70, 66), (110, 66), (130, 84), (140, 118), (152, 190), (160, 252), (20, 252), (28, 190)]
    if not head: robe = [(40, 118), (47, 92), (60, 84), (76, 92), (88, 78), (104, 86), (116, 74), (131, 90), (140, 118), *robe[6:]]
    t.blob(X(robe), 40 * k, 46 * k, 'stone', smooth=head); folds(t, ox + 20 * k, ox + 160 * k, oy + 120 * k, 6 * k, 7, t.seed + 3)
    for s_ in (-1, 1):                               # the closed wings: three rows of long carved feathers each
        for row, (y, L, n) in enumerate(((150, 92, 5), (124, 70, 4), (104, 44, 3))):
            for i in range(n): x = 90 + s_ * (10 + i * 9.5 - row * 1.5); t.tube(X([(x, y - 14 + i * 4, 6.5, 26 + row * 4 - i * 3), (x - s_ * 3, y + L * .4, 6.8, 29 + row * 4 - i * 3), (x - s_ * (8 - i), y + L - i * 9, 1.4, 22 + row * 4 - i * 3)]), 'stone', .4, p=2.6)
    if head:
        t.blob(X([(90, 10), (114, 20), (128, 48), (130, 84), (112, 104), (90, 108), (68, 104), (50, 84), (52, 48), (66, 20)]), 44 * k, 40 * k, 'stone', z=16 * k); pit(t.c, (ox + 90 * k) * t.m, (oy + 64 * k) * t.m, 21 * k * t.m, 27 * k * t.m, 40 * k * t.m)
        t.tube(X([(90, 48, 13, 28), (90, 68, 10, 42), (90, 92, 6, 46), (89, 116, 1, 40)]), 'stone', 3 * k, p=1.5)
    for y, a in ((252, 8), (272, 0)): t.blob(X([(a + 2, y), (178 - a, y), (180 - a, y + 26), (a, y + 26)]), 34 * k, 5 * k, 'stone', z=10 * k, smooth=False)

def statue(w, h, seed, head=True): t = T(w, h, seed, 3); mourner(t, 1., 0, 4, head); t.faces(20, .16, 2, .12, .35); t.cut([(118, 90), (110, 140), (124, 190), (112, 246)], 1.4, 8, .9, (.8, 0)); t.cut([(60, 160), (48, 200), (58, 250)], 1., 5, .8); t.c.bump(1.2, 30, 5); return t.end(.80, amb=.12, after=lambda P: rim(P, .40))
def pillar(w, h, seed):
    t = T(w, h, seed, 3); r = t.r; top = [(24, 40 + r.uniform(-14, 14)), (34, 22), (44, 34 + r.uniform(-8, 8)), (54, 12), (62, 30), (72, 24 + r.uniform(-8, 20)), (78, 58)]; t.blob([*top, (80, 300), (20, 300)], 32, 30, 'stone', smooth=False)
    for i in range(6): x = 27 + i * 9.2; t.cut([(x, 46), (x + .5, 170), (x, 296)], 2., 6, .5, (.6, 1))
    t.faces(26, .22, 1, .1, .5); t.blob([(12, 292), (88, 292), (90, 312), (10, 312)], 44, 4, 'stone', smooth=False); t.blob([(4, 310), (96, 310), (98, 334), (2, 334)], 50, 4, 'stone', smooth=False); y = r.uniform(110, 210); t.cut([(20, y), (44, y + 16), (58, y + 8), (81, y + 30)], 1.6, 10, .95, (1, 1)); t.cut([(44, y + 16), (40, y + 60), (50, y + 90)], 1.1, 6, .8); return t.end(.78, amb=.12, after=lambda P: rim(P, .40))

def cage(w, h, seed):                               # bent open from the inside
    t = T(w, h, seed, 4); r = t.r; I = dict(mat='rust', k=.6)
    for i in range(9): y = 2 + i * 12.6; t.tube([(55, y, 1.7, 2), (55, y + 13, 1.7, 2)], **I) if i % 2 else [t.tube([(55, y - 1, 1.4), (55 + s_ * 4.6, y + 4, 1.4), (55 + s_ * 4.6, y + 10, 1.4), (55, y + 15, 1.4)], **I) for s_ in (-1, 1)]
    bars = [(-1, -4), (-.72, 12), (-.36, 18), (.36, 18), (.72, 12), (1, -4)]
    for x, z in [(-.55, -18), (0, -22), (.55, -18)]: t.tube([(55, 118, 1.6, -4), (55 + 30 * x, 134, 1.6, z), (55 + 43 * x, 170, 1.6, z), (55 + 42 * x, 246, 1.6, z)], **I)
    for n, (x, z) in enumerate(bars): b = {2: -13, 3: 11}.get(n, 0) * r.uniform(.8, 1.2); t.tube([(55, 118, 2.2, 0), (55 + 30 * x, 132, 2.2, z), (55 + 44 * x + b * .4, 168, 2.2, z), (55 + 44 * x + b, 206, 2.2, z + abs(b) * .4), (55 + 43 * x, 248, 2.2, z)], **I)
    for y, q in ((168, 45), (246, 46)): t.tube([(55 - q, y, 2.2, 2), (55 - q * .6, y + 5, 2.4, 16), (55, y + 7, 2.4, 20), (55 + q * .6, y + 5, 2.4, 16), (55 + q, y, 2.2, 2)], **I)
    t.tube([(55, 112, 4, 4), (55, 121, 5, 4)], **I)
    def feather(P): P.lit = np.full((P.h, P.w), .5, 'f4'); P.feather(62 * 4, 214 * 4, 1.9, 40 * 4, 9 * 4, bend=.1, seed=seed, gain=.9, **FLIGHT)
    return t.end(.62, before=feather, after=lambda P: rim(P, .35), tear=.5)

def banner(w, h, seed):
    t = T(w, h, seed, 4); r = t.r; hem = [(90, 176), (80, 214), (73, 196), (66, 232), (56, 210), (47, 226), (41, 190), (30, 206), (24, 184), (12, 196)]; t.blob([(9, 12), (30, 17), (52, 15), (74, 17), (91, 11), (92, 90), *[(x, y + r.uniform(-10, 6)) for x, y in hem], (10, 90)], 10, 8, 'cloth', smooth=False); folds(t, 9, 91, 6, 5.5, 6, seed)
    c = t.c; yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4') / (SS * 4); n = noise(c.h, c.w, 14 * SS * 4, seed + 4, 3); c.z = np.where((n > 1.5 - .5 * step(80, 220, yy)) & (yy > 40), EMPTY, c.z); t.tube([(1, 10, 3.4, 10), (50, 11, 3.2, 10), (99, 9, 3.4, 10)], 'rust', .5)
    for x in (16, 38, 61, 84): t.tube([(x, 6, 1.6, 14), (x + 1, 17, 1.6, 14)], 'cloth', .5)
    def sign(P):                                     # the sign of the old light, nearly washed out
        for q, wd in (([(50, 122), (38, 104), (42, 84), (51, 62)], 4.2), ([(50, 122), (63, 106), (60, 86), (51, 62)], 4.2), ([(50, 116), (46, 104), (51, 90)], 3.), ([(30, 128), (50, 134), (70, 128)], 3.)): P.stroke([(x * 4, y * 4) for x, y in q], wd * 4, .60, .55, 'cloth', dry=.95, onbody=True, ends=(.4, .2))
        rim(P, .25)
    return t.end(.72, amb=.12, after=sign, bump=.06)

def vine(w, h, seed):                               # dead creepers. What is left of their leaves turns in every draught
    t = T(w, h, seed, 4); r = t.r; lines = []
    for i in range(3): x = w / 2 + r.uniform(-9, 9); a = r.uniform(3, 9); f = r.uniform(70, 130); p = r.uniform(0, 6); L = h * (.97, .72, .5)[i]; q = [(x + a * np.sin(y / f * 6.28 + p) * min(1, y / 40), y, max(.4, (2.3 - .5 * i) * (1 - .75 * y / L))) for y in np.linspace(-4, L, 12)]; lines.append((q, L)); t.limb(q)
    def leaves(P):
        P.lit = np.full((P.h, P.w), .42, 'f4'); its = []
        for q, L in lines:
            c = spline(np.asarray(q, 'f4'), 14); y = r.uniform(8, 20)
            while y < L: i = int(np.argmin(np.abs(c[:, 1] - y))); d = r.choice([-1, 1]); a = np.pi / 2 + d * r.uniform(.3, 1.0); P.feather(c[i, 0] * 4, y * 4, a, r.uniform(11, 21) * 4, r.uniform(4.5, 8) * 4, bend=d * r.uniform(-.3, .3), mat='cloth', seed=int(r.integers(1e6)), gain=r.choice([.45, .7, .95, 1.2]), full=.35, tip=1.2, shaft=.16, split=1, fray=.06, broken=r.choice([0, 0, .3])); y += r.uniform(6, 17)
        rim(P, .25)
    return t.end(.5, after=leaves)

def stalk(w, h, seed): 
    t = T(w, h, seed, 4); r = t.r; t.limb([(46, 154, 3.6), (42, 112, 2.8), (48, 70, 2.3), (45, 26, 1.7)], knots=2)
    def leaves(P):
        P.lit = np.full((P.h, P.w), .45, 'f4')
        for y, d, L in ((136, -1, 34), (128, 1, 38), (104, -1, 30), (94, 1, 25), (70, -1, 20), (58, 1, 15)): P.feather((45 + d) * 4, y * 4, (-.5 if d > 0 else np.pi + .5) + r.normal(0, .15), L * 4, 11 * 4, bend=d * .5, mat='cloth', seed=int(r.integers(1e6)), gain=r.uniform(.9, 1.4), full=.3, tip=1.2, shaft=.18, split=1, fray=.08)
        rim(P, .4)
    return t.end(.55, after=leaves)

def graves(w, h, seed):                             # swords in the ground: nobody came back for them
    t = T(w, h, seed, 4); r = t.r; t.blob([(6, 154), (30, 140), (80, 133), (130, 134), (176, 141), (196, 154)], 14, 16, 'stone', z=-4); t.faces(9, .3, 1, .2, .7)
    for x, a, L, W in ((44, -.24, 92, 7), (98, .06, 124, 8.5), (146, .30, 84, 6.5), (172, -.10, 58, 5.5)):
        a += r.normal(0, .05); u = np.array([np.sin(a), -np.cos(a)]); n = np.array([u[1], -u[0]]); b = np.array([x, 146.]); g = b + u * L * .66; e = b + u * L
        t.tube([(*b, W * .9, 6), (*(b + u * L * .3), W, 6), (*g, W * 1.05, 6)], 'iron', 1, p=1.25); t.cut([b + u * 8, g - u * 3], 1., 2.6, .5, (1, 1)); q = t.r.uniform(-2, 2); t.tube([(*(g - n * W * 2.3 + u * 2), 1.8, 14), (*g, 2.9, 16), (*(g + n * W * 2.3 + u * (2 + q)), 1.8, 14)], 'rust', 1); t.tube([(*g, 2.7, 13), (*e, 2.3, 13)], 'cloth', 1); t.tube([(*e, 3.8, 15), (*(e + u), 3.8, 15)], 'rust', 1)
        for i in range(7): p = g + (e - g) * (i + .6) / 7.5; t.cut([p - n * 2.6 - u, p + n * 2.6 + u], .6, 1.4, .6, (1, 1))
    t.c.bump(.6, 10, 5); return t.end(.66, after=lambda P: rim(P, .45))

def fern(w, h, seed):
    P = Paint(w * 4, h * 4, seed); P.m = 4; r = rng(seed); P.lit = np.full((P.h, P.w), .42, 'f4')
    for a in r.permutation(np.linspace(-1.32, 1.32, 9)):
        L = 92 * (1 - .22 * abs(a)) * r.uniform(.8, 1.05); d = np.sign(a) or 1; c = spline(np.array([(90 + 5 * a, 102), (90 + L * .45 * np.sin(a), 102 - L * .62 * np.cos(a * .9)), (90 + L * .85 * np.sin(a) + d * 5, 102 - L * .84 * np.cos(a)), (90 + L * np.sin(a) + d * 14, 102 - L * .70 * np.cos(a))], 'f4'), 16); g = r.choice([.4, .7, 1.])
        for i in range(5, len(c) - 1, 2):
            v = c[i + 1] - c[i - 1]; an = np.arctan2(v[1], v[0]); l = 19 * (1 - (i / len(c)) ** 1.6) + 3
            for s_ in (-1, 1):
                if r.random() < .8: P.feather(c[i, 0] * 4, c[i, 1] * 4, an + s_ * r.uniform(.85, 1.15), l * 4, 4.2 * 4, bend=-s_ * .3, mat='cloth', seed=int(r.integers(1e6)), gain=g * r.uniform(.7, 1.1), full=.3, tip=1.2, split=0, shaft=.12, shade=.3)
        P.stroke([(x * 4, y * 4) for x, y in c[::6]], 6, .34 * g + .1, 1., 'cloth', dry=.1, ends=(1, 0))
    rim(P, .3); return P.finish(tear=.6, grain=.02, unify=.12)

def jar(w, h, seed, tall):                          # an urn. Something still glows in it, and it shows where the clay has cracked
    t = T(w, h, seed, 5); r = t.r; X = w / 2; q = [(-6, 13), (6, 18), (20, 23), (32, 23.5), (43, 18), (51, 11), (58, 9)] if not tall else [(-6, 10), (10, 15), (30, 21), (48, 22), (62, 16), (74, 9), (82, 8)]
    t.tube([(X, h - y, R) for y, R in q], 'rust', 1); top = h - q[-1][0]; t.tube([(X - 11, top - 1, 3.2, 6), (X, top + .5, 3.4, 9), (X + 11, top - 1, 3.2, 6)], 'rust', 1); t.cut([(X - 8, top - 3), (X, top - 2), (X + 8, top - 3)], 1.6, 5, .9, (1, 1))
    for y, R in ((h - q[3][0] - 9, q[3][1] - 1), (h - q[3][0] - 5, q[3][1]), (h - q[2][0] + 6, q[2][1] - 1)): t.cut([(X - R, y - 2), (X, y + 3), (X + R, y - 2)], .8, 2, .5, (1, 1))
    if tall: [t.tube([(X + s_ * 8, top + 6, 2, 6), (X + s_ * 17, top + 10, 2, 5), (X + s_ * 18, top + 24, 2, 5)], 'rust', 1) for s_ in ((-1, 1) if seed % 2 else (1,))]
    y = h - q[3][0]; c = [[(X - 3, y - 15), (X + 2, y - 6), (X - 4, y + 3), (X + 1, y + 13)], [(X - 4, y + 3), (X - 11, y + 6), (X - 14, y + 12)], [(X + 2, y - 6), (X + 9, y - 4), (X + 13, y + 3)]]
    for p, wd in zip(c, (1.5, 1., 1.)): t.cut(p, wd * 1.3, 3, .8, (.4, 0))
    t.c.bump(.5, 12, 6)
    def light(P): [fire(P, p, wd, .70) for p, wd in zip(c, (2., 1.2, 1.2))]; P.warm(X * 5, y * 5, 90, .7, 0.); rim(P, .42)
    return t.end(.72, after=light, tear=.6)

def bones(w, h, seed):                              # what is left of somebody large
    t = T(w, h, seed, 4); r = t.r; t.limb([(4, 88, 5), (50, 82, 6), (110, 84, 6), (170, 86, 5), (206, 92, 3)], 'bone', .1)
    for i in range(12): x = 10 + i * 16; t.tube([(x, 82 + r.uniform(-2, 2), 4.6, 5), (x + 5, 80, 4, 8)], 'bone', 2)
    for z, off in ((-12, 9), (6, 0)):
        for i in range(7):
            x = 22 + i * 25 + off; H = (52, 70, 82, 84, 76, 62, 44)[i] * r.uniform(.88, 1.02); q = [(x, 84, 4.4, z), (x - 13, 84 - H * .45, 3.8, z + 5), (x - 6, 84 - H * .88, 3., z + 5), (x + 15, 84 - H, 2., z + 2), (x + 30, 84 - H * .86, .7, z)]
            if r.random() < .34: q = q[:3] + [(x - 1, 84 - H * .98, 2.4, z + 4)]
            t.limb(q, 'bone', .06, 2, p=1.7)
    t.c.bump(.5, 12, 4); return t.end(.95, amb=.12, after=lambda P: rim(P, .40))

def grass(w, h, seed, n):                           # burnt grass: dark behind, a few dry blades in front take the light
    P = Paint(w * 4, h * 4, seed); P.m = 4; r = rng(seed); P.lit = np.full((P.h, P.w), .4, 'f4')
    for i in range(n):
        q = i / n; x = r.uniform(4, w - 4); H = h * r.uniform(.35, .98) * (1 - .35 * abs(x / w * 2 - 1)); d = r.normal(0, .20) * H + (x - w / 2) * .12; x1 = np.clip(x + d, 2, w - 2); bend_ = r.normal(0, 4)
        P.stroke([(x * 4, (h + 3) * 4), ((x + d * .25 + bend_) * 4, (h - H * .5) * 4), (x1 * 4, (h - H) * 4)], r.uniform(2.0, 4.4) * 4, .05 + .42 * q ** 2 * r.uniform(.5, 1.2), 1., 'cloth', dry=0, ends=(1, 0), seed=i, swell=.9)
        if r.random() < .10: P.feather(x1 * 4, (h - H) * 4, -np.pi / 2 + d / H, 9 * 4, 4 * 4, mat='cloth', seed=i, gain=.8 + q, split=4, fray=.2)
    rim(P, .22); return P.finish(tear=.6, grain=.02, unify=.12)

def skull(w, h, seed):                              # a raven's skull with the measures of a real one (stuffs.py), half sunk, cracked
    t = T(w, h, seed, 4); c = t.c; r = t.r; L, x0, y0 = 118. * 4, 6 * 4, 58 * 4; X = lambda q: [(x0 + p[0] * L, y0 - p[1] * L, *[v * L for v in p[2:]]) for p in q]; D = lambda x, y: X([(x, y)])[0]
    c.tube(X([(.50, -.13, .030), (.30, -.130, .030), (.12, -.115, .022), (.02, -.09, .006)]), 'bone', k=4); c.tube(X([(.50, -.13, .030), (.66, -.12, .034), (.76, -.07, .030)]), 'bone', k=6)
    c.tube(X([(.80, .095, .172), (.70, .12, .150), (.60, .085, .120), (.52, .05, .105)]), 'bone', k=20); c.tube(X([(.53, .045, .112), (.40, .05, .100), (.24, .035, .078), (.10, -.005, .044), (.03, -.05, .018), (.005, -.09, .003)]), 'bone', k=12, p=1.6)
    pit(c, *D(.635, .065), .125 * L, .118 * L, 74, .1); pit(c, *D(.40, .045), .080 * L, .030 * L, 30, -.12); pit(c, *D(.79, -.05), .035 * L, .030 * L, 18, 0); c.tube(X([(.52, .165, .016, .05), (.61, .208, .020, .07), (.71, .196, .016, .06)]), 'bone', k=8)
    c.groove(X([(.50, -.052), (.34, -.060), (.18, -.070), (.05, -.085)]), 3, 14, shade=.9, ends=(.2, 0)); c.groove(X([(.505, .15), (.49, .07), (.50, -.02)]), 2, 6, shade=.5)
    for q, wd, d in (([(.72, .27), (.79, .18), (.80, .08), (.89, .02)], 2., 8), ([(.79, .18), (.90, .17)], 1.4, 5), ([(.30, .10), (.22, .07), (.13, .035)], 1.4, 4)): c.groove(X(q), wd, d, shade=.85, ends=(.3, .1))
    c.bump(1.6, 44, 2); t.blob([(-4, 88), (20, 79), (70, 76), (112, 78), (134, 88)], 8, 8, 'stone', z=30); t.faces(5, .3, 4, .2, .3); a = t.end(1.10, amb=.12, after=lambda P: rim(P, .42), tear=.5); return a[:, ::-1] if seed % 2 else a

def candles(w, h, seed):                            # wax that ran for years. The flames are pictures of their own and stand at fixed places
    t = T(w, h, seed, 5); r = t.r; t.blob([(6, 78), (14, 68), (40, 63), (80, 64), (106, 69), (114, 78)], 9, 12, 'skin')
    for x, y, R, z in ((50, 13, 9, 0), (24, 36, 8, 6), (74, 27, 8.5, 5), (98, 44, 7, 8)):
        t.tube([(x, 80, R * 1.25, z), (x + r.normal(0, 1), (y + 78) / 2, R * 1.02, z), (x, y + R * .9, R * .95, z)], 'skin', 3); t.tube([(x - R * .8, y + 4, 2.2, z + 3), (x, y + 6, 2.4, z + R), (x + R * .8, y + 4, 2.2, z + 3)], 'skin', 2)
        for i in range(5): a = r.uniform(-.95, .95); L = r.uniform(8, 34); t.tube([(x + a * R, y + 5, 1.8, z + R * .8), (x + a * R * 1.05, y + 5 + L * .6, 1.6, z + R * .85), (x + a * R * 1.08, min(76, y + 5 + L), 2.5, z + R * .85)], 'skin', 2)
    def wick(P):
        for x, y in ((50, 13), (24, 36), (74, 27), (98, 44)): P.stroke([(x * 5, (y + 7) * 5), (x * 5 + 2, (y + 1) * 5)], 6, .05, 1., 'coal', dry=0, ends=(1, .6)); P.warm(x * 5, (y + 6) * 5, 85, .75, 0.)
        rim(P, .3)
    return t.end(.66, amb=.12, after=wick, bump=.05, tear=.5)

def bloom(w, h, seed):                              # it opens like a hand, and holds a spark
    P = Paint(w * 6, h * 6, seed); P.m = 6; r = rng(seed); P.lit = np.full((P.h, P.w), .5, 'f4'); X, Y = 35 * 6, 44 * 6
    for a, L, g in ((-2.75, 30, .35), (-.40, 30, .35), (-2.2, 34, .55), (-.95, 34, .55), (-1.57, 36, .6)): P.feather(X, Y, a + r.normal(0, .06), L * 6, 13 * 6, bend=.25 * np.sign(np.cos(a)), mat='skin', seed=int(r.integers(1e6)), gain=g * 1.3, full=.4, tip=1.4, split=2, fray=.05, shaft=.14)
    P.flame(X, Y + 6, 34, 96, seed=seed, lean=.05, tongues=2)
    for a, L in ((-2.5, 25), (-.65, 25), (-1.95, 18), (-1.2, 19)): P.feather(X, Y + 12, a + r.normal(0, .06), L * 6, 12 * 6, bend=.3 * np.sign(np.cos(a)), mat='skin', seed=int(r.integers(1e6)), gain=1.05, full=.4, tip=1.4, split=2, fray=.05, shaft=.14)
    P.stroke([(X, Y), (X - 2, Y + 60)], 14, .3, 1., 'cloth', dry=0, ends=(1, 1)); P.warm(X, Y - 20, 130, .8, 0.); rim(P, .3); return P.finish(tear=.5, grain=.02, unify=.12)

def bird(w, h, seed, f):                            # small black birds. They were here before you, and leave when you come
    t = T(w, h, seed, 6); K = 6; dy = 0 if f == 0 else -8; X = lambda q: [(x * K, (y + dy) * K) for x, y in q]
    if f == 0:
        for x in (27, 33): t.tube([(x, 46, 1.2), (x - 1, 52, .9), (x + 1, 59, .9)], 'iron', .5); [t.tube([(x + 1, 58.6, .8), (x + d, 59.6, .5)], 'iron', .5) for d in (6, -4)]
    t.blob([(8, 45 + dy), (18, 36 + dy), (30, 30 + dy), (40, 32 + dy), (43, 40 + dy), (36, 49 + dy), (24, 51 + dy)], 9, 10, 'feather'); t.tube([(36, 36 + dy, 7), (42, 27 + dy, 6.4), (44, 24 + dy, 6)], 'feather', 3); t.tube([(47, 24 + dy, 3), (53, 25.5 + dy, 1.8), (57, 27.5 + dy, .3)], 'iron', 1, p=1.6)
    def plumes(P):
        P.take(t.c.lit, 3); group(P, X([(14, 43), (18, 46)]), 4, 17 * K, 4 * K, 2.75, seed, gain=.5, **FLIGHT)
        if f == 0: group(P, X([(36, 36), (32, 44)]), 6, [22 * K, 15 * K], 6 * K, 2.75, seed + 1, gain=.62, **FLIGHT)
        if f == 1: group(P, X([(38, 38), (24, 42)]), 8, [25 * K, 18 * K], 8 * K, (-1.75, -2.5), seed + 1, gain=.62, **FLIGHT)
        if f == 2: group(P, X([(38, 40), (24, 42)]), 8, [27 * K, 19 * K], 8 * K, (2.0, 2.6), seed + 1, gain=.62, **FLIGHT)
        x, y = X([(45, 22.6)])[0]; P.stroke([(x - 5, y), (x + 5, y)], 9, .92, 1., 'bone', dry=0, ends=(1, 1)); rim(P, .6)
    return t.end(.34, after=plumes, tear=.4)

def rubble(w, h, seed):
    t = T(w, h, seed, 4); r = t.r
    for x, y, W_, H_, z in ((54, 40, 32, 32, 0), (100, 46, 30, 26, 2), (76, 52, 22, 18, 12), (28, 54, 16, 13, 8), (134, 54, 20, 16, 6), (118, 57, 11, 9, 16), (155, 58, 10, 7, 4), (44, 58, 10, 7, 20)):
        a = np.sort(r.uniform(0, 6.28, 7)); t.blob([(np.clip(x + W_ * .8 * np.cos(q) * r.uniform(.8, 1.1), 3, w - 3), y - 5 + H_ * .8 * np.sin(q) * r.uniform(.8, 1.1)) for q in a], H_ * .7, 8, 'stone', z=z, smooth=False)
    t.faces(15, .34, 1, .1); t.faces(6, .25, 2, .2, .3); return t.end(.80, amb=.12, after=lambda P: rim(P, .42))
def flame(w, h, seed): import hero_move; a = np.asarray(hero_move.fire(8, 90, 160, 8)[(seed * 3) % 8], 'f4') / 255; a[..., :3] *= a[..., 3:]; return a
def shard(w, h, seed): t = T(w, h, seed, 8); t.blob([(3, 8), (12, 2), (23, 6), (20, 17), (9, 20)], 6, 4, 'rust', smooth=False); t.faces(9, .2, 1); return t.end(.75, after=lambda P: rim(P, .5))

FAR = .75                                           # how pale
# Far away: only big shapes, pale, because the region lays its own colour over them
def far(t, gain=1.25, pale=None, keep=.26, soft=0):                             # and with little between light and dark, or it looks near and pulls the eye from the play
    a = np.array(t.end(gain, amb=.30, brush=.05, after=lambda P: rim(P, .15), tear=.8, bump=.05, lines=1.6)); al = a[..., 3:]; g = a[..., :3].mean(-1, keepdims=True); m = float((g[al[..., 0] > .6] / al[al[..., 0] > .6]).mean()); a[..., :3] = al * ((pale or FAR) - keep * m) + keep * g; return nd.gaussian_filter(a, (soft, soft, 0)) if soft else a
def far_tower(w, h):
    t = T(w, h, 3, 1.5); t.blob([(92, 60), (118, 34), (140, 70), (176, 14), (206, 58), (240, 40), (262, 96), (300, 120), (318, 170), (330, 420), (352, 870), (60, 870), (84, 420)], 120, 130, 'stone', smooth=False); t.faces(54, .16, 1, .06, .7); t.faces(18, .12, 2, .1, .3)
    for x, y, a in ((190, 190, 22), (170, 380, 24), (214, 580, 24)): t.blob([(x - a, y + 60), (x - a, y - 10), (x, y - 44), (x + a, y - 10), (x + a, y + 60)], 1, 2, 'stone'); pit(t.c, x * 1.5, (y + 6) * 1.5, a * 1.6, 74, 150)
    for y in (290, 480, 690): t.cut([(60, y), (200, y + 9), (350, y)], 5, 16, .7, (1, 1)); t.cut([(60, y + 24), (200, y + 33), (350, y + 24)], 3, 9, .6, (1, 1))
    pit(t.c, 300 * 1.5, 330 * 1.5, 60, 90, 160, .4); return far(t)
def far_bird(w, h): t = T(w, h, 4, 1.4); mourner(t, 2.72, 760 / 2 - 90 * 2.72, 0); t.faces(60, .12, 2, .1, .4); t.cut([(480, 120), (450, 300), (500, 460), (460, 700)], 5, 22, .8, (.4, 0)); return far(t, 1.1)
def far_tree(w, h): t = T(w, h, 12, 1.4); t.limb([(430, 790, 62), (424, 640, 44), (440, 520, 36), (420, 420, 28)], wob=.05); [t.limb([(430, 700, 34, 4), (430 + d * .8, 738, 22, 4), (430 + d * 1.9, 778, 6)], k=14) for d in (-70, 76, 40)]; [bough(t, (x, y, 0), a, L, R, 4, .06) for x, y, a, L, R in ((428, 440, -2.0, 230, 22), (432, 450, -1.0, 250, 24), (436, 540, -.45, 230, 17), (428, 560, -2.75, 240, 17), (424, 430, -1.5, 210, 17))]; t.grain(.8, 3, 90); return far(t)
def far_arch(w, h):
    t = T(w, h, 5, 1.5); a = np.linspace(np.pi, np.pi * 1.80, 14); t.tube([(80, 640, 54), (78, 420, 50), *[(300 + 222 * np.cos(q), 290 + 222 * np.sin(q), 46 - 6 * abs(np.cos(q))) for q in a]], 'stone', 4, p=3.); t.tube([(520, 640, 52), (522, 470, 47), (516, 410, 30)], 'stone', 4, p=3.)
    for q in np.linspace(np.pi * 1.04, np.pi * 1.76, 9): t.cut([(300 + d * np.cos(q), 290 + d * np.sin(q)) for d in (170, 222, 274)], 3, 14, .8, (1, 1))
    for y in (340, 420, 500, 580): t.cut([(24, y), (80, y + 8), (136, y)], 3, 14, .8, (1, 1)); t.cut([(468, y + 60), (520, y + 68), (574, y + 60)], 3, 14, .8, (1, 1))
    c = t.c; yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4') / (SS * 1.5); n = 16 * noise(c.h, c.w, 26 * SS * 1.5, 7, 3); an = np.arctan2(yy - 290, xx - 300); c.z = np.where(((xx > 440) & (yy < 400) & (an + n / 220 > -.70)) | ((xx > 440) & (yy > 400) & (yy < 452 + n + (xx - 520) * .5)), EMPTY, c.z)      # broken off, not ended
    t.faces(40, .2, 1, .08, .6); return far(t)
def far_ribs(w, h):
    t = T(w, h, 6, 1.3); r = t.r
    for i in range(8):
        x = 60 + i * 112; H = (330, 440, 510, 540, 530, 480, 400, 290)[i]; q = [(x, 580, 21), (x - 38, 560 - H * .5, 19), (x - 10, 560 - H * .88, 15), (x + 66, 560 - H, 10), (x + 130, 560 - H * .93, 3)]; q = q[:3] + [(x + 16, 560 - H * .97, 11)] if i in (2, 6) else q; t.limb(q, 'bone', .05, 4, p=1.7)
    t.c.bump(1.2, 40, 3); return far(t)

# --- behind and between the rooms (Tools/art/GroundDepth.json). The room lays its colour over most of it ---------
def needles(w, h, seed, tops):                      # rock that stood when the rest was washed away. The foot melts into the haze: it may hang in the air when the layers slide
    t = T(w, h, seed, 2); r = t.r
    for n, (x, y, R) in enumerate(tops):
        k = 7; a = [(x + r.normal(0, 1.5), y)]; L = [(np.clip(x - R * (i / k) ** 1.25 * r.uniform(.72, 1.12), 1, w - 1), y + (h + 12 - y) * (i / k) ** .92) for i in range(1, k + 1)]; Q = [(np.clip(x + R * (i / k) ** 1.25 * r.uniform(.72, 1.12), 1, w - 1), y + (h + 12 - y) * (i / k) ** .92) for i in range(1, k + 1)]
        t.blob([*a, *Q, *L[::-1]], R * .9, R * .8, 'stone', z=(n % 2) * 14, smooth=False, flow=np.pi / 2)
        for _ in range(2): d = r.uniform(-.5, .5); t.cut([(x + d * R * .2, y + (h - y) * .25), (x + d * R * .6, y + (h - y) * .55), (x + d * R, h)], 1.2, 7, .7)
    t.faces(34, .24, 1, .10, .8); t.faces(12, .14, 2, .15, .4); a = far(t, pale=.86, keep=.42); f = np.clip((a.shape[0] - np.arange(a.shape[0])) / (a.shape[0] * .20), 0, 1) ** 1.3; return a * f[:, None, None]
def hanging(w, h, seed, n):
    t = T(w, h, seed, 2); r = t.r
    for i in range(n):
        x = (i + .5) / n * (w - 40) + 20 + r.normal(0, 8); L = h * r.uniform(.45, .97); d = r.normal(0, w * .07); R = r.uniform(6, 14); q = [(x, -20, R, r.uniform(0, 14)), (x + d * .2 + r.normal(0, 7), L * .3, R * .8, 6), (x + d * .7 + r.normal(0, 9), L * .65, R * .5, 4), (np.clip(x + d, 3, w - 3), L, .5, 2)]; t.limb(q, knots=2)
        for _ in range(3): k = r.uniform(.2, .7); s_ = r.choice([-1, 1]); X, Y = np.interp(k, [0, .3, .65, 1], [p[0] for p in q]), k * L; t.limb([(X, Y, R * .35, 6), (np.clip(X + s_ * 15, 2, w - 2), Y + 22, R * .25, 6), (np.clip(X + s_ * r.uniform(14, 30), 2, w - 2), Y + r.uniform(50, 90), .4, 4)])
    t.grain(.5, 2.4, 80); return far(t, pale=.86, keep=.40)
def arch(w, h):                                     # a window of a church nobody remembers, one half of its tracery gone
    t = T(w, h, 5, 2); t.tube([(37, h + 40, 34), (37, 230, 34), (52, 150, 33), (96, 84, 32), (150, 46, 31), (190, 32, 30), (230, 46, 31), (284, 84, 32), (328, 150, 33), (343, 230, 34), (343, h + 40, 34)], 'stone', 3, p=3.2)
    for y in (262, 340, 420, 500, 580): t.cut([(0, y), (37, y + 5), (76, y)], 2, 10, .8, (1, 1)); t.cut([(304, y + 30), (343, y + 34), (380, y + 30)], 2, 10, .8, (1, 1))
    for a, b in (((2, 176), (80, 200)), ((30, 92), (98, 142)), ((96, 40), (138, 92)), ((284, 40), (242, 92)), ((350, 92), (282, 142)), ((378, 176), (300, 200))): t.cut([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 2, 10, .8, (1, 1))
    t.blob([(166, 4), (214, 4), (206, 84), (174, 84)], 40, 6, 'stone', z=10, smooth=False); t.tube([(190, 80, 7), (190, 250, 7), (188, 372, 6)], 'stone', 2, p=3); t.tube([(70, 262, 6.5), (190, 262, 6.5), (252, 266, 5)], 'stone', 2, p=3); t.limb([(330, 262, 6), (300, 266, 4)], 'stone'); t.tube([(74, 250, 5), (110, 190, 5), (186, 150, 5)], 'stone', 2, p=3)
    t.faces(26, .18, 1, .1, .5); return far(t, pale=.84, keep=.42)
def ribs(w, h):
    t = T(w, h, 6, 2); back = [(8, 200, 15), (150, 120, 21), (360, 92, 24), (560, 106, 22), (740, 150, 17), (892, 262, 8)]; t.limb(back, 'bone', .08, 4); c = spline(np.array(back, 'f4'), 40)
    for i in range(22): q = c[int((i + .5) / 22 * (len(c) - 1))]; t.tube([(q[0] - 4, q[1] - q[2] * 1.0, q[2] * .55, 8), (q[0] + 4, q[1] - q[2] * 1.7, q[2] * .22, 4)], 'bone', 4)
    for i in range(8): q = c[int((i + 1) / 9.3 * (len(c) - 1))]; H = h + 6 - q[1]; b = i in (2, 5); p = [(q[0], q[1], 15, 10), (q[0] + 44, q[1] + H * .22, 14, 12), (q[0] + 48, q[1] + H * .52, 11, 10), (q[0] + 26, q[1] + H * .8, 8, 8), (q[0] - 6, q[1] + H, 5, 4)]; t.limb(p[:4] if b else p, 'bone', .05, 6, p=1.7)
    t.c.bump(1.2, 40, 3); return far(t, pale=.82, keep=.42)
def bigskull(w, h): a = np.array(skull(130, 92, 40)); g = np.dstack([np.asarray(Image.fromarray(a[..., q].astype('f4')).resize((w * 4, h * 4), Image.BICUBIC)) for q in range(4)]); al = np.clip(g[..., 3:], 0, 1); v = g[..., :3].mean(-1, keepdims=True); g[..., :3] = al * .50 + .55 * v; g[..., 3:] = al; return np.clip(g, 0, 1)
def fossil_a(w, h):                                 # a shell from before there was a sky
    t = T(w, h, 3, 3); a = np.linspace(0, 5.2 * np.pi, 80); R = 6 + 96 * (a / a[-1]) ** 1.5; q = [(130 + x * np.cos(b), 132 + x * np.sin(b), 3 + 21 * (b / a[-1]) ** 1.6) for x, b in zip(R, a)]; t.tube(q, 'bone', 1)
    for i in range(12, 80, 2): x, y, z = q[i]; b = a[i]; t.cut([(x - z * np.cos(b), y - z * np.sin(b)), (x + 2 * np.sin(b), y - 2 * np.cos(b)), (x + z * np.cos(b), y + z * np.sin(b))], .9, 3.5, .6, (.6, .6))
    t.faces(24, .15, 2, .1, .4); return far(t, pale=.82, keep=.5)
def fossil_b(w, h):
    t = T(w, h, 4, 3); t.limb([(6, 104, 3), (120, 90, 6), (240, 84, 6), (360, 98, 5), (454, 132, 1.5)], 'bone', .1)
    for i in range(17): x = 22 + i * 23; y = np.interp(x, [6, 120, 240, 360, 454], [104, 90, 84, 98, 132]); L = 66 * np.sin(np.pi * (i + 1.6) / 19) + 8; [t.tube([(x, y, 3.2, 3), (x + 12, y + s_ * L * .6, 2.6, 4), (x + 30, y + s_ * L, .5, 2)], 'bone', 1) for s_ in ((-1, 1) if i not in (5, 11) else (1,))]
    return far(t, pale=.84, keep=.5)

def lantern(w, h):                                  # a ball of iron ribs with cold light in it: this is what the rope takes hold of, so it is round and pale and nothing else is
    t = T(w, h, 5, 4); X, Y, R = 79, 122, 47; I = dict(mat='iron', k=.6); t.tube([(X + 12, 6, 3), (X - 6, 2, 3), (X - 13, 16, 3), (X, 27, 3), (X, 48, 3), (X, 70, 3)], **I)
    for k_, z in ((-1, 0), (-.62, 30), (0, 42), (.62, 30), (1, 0)): t.tube([(X + R * k_ * np.sin(a), Y - R * np.cos(a), 3.3, z * np.sin(a)) for a in np.linspace(.12, np.pi - .12, 12)], **I)
    t.tube([(X - R, Y, 3.3, 0), (X - R * .6, Y + 7, 3.3, 32), (X, Y + 10, 3.3, 44), (X + R * .6, Y + 7, 3.3, 32), (X + R, Y, 3.3, 0)], **I); t.blob([(X - 26, Y - 38), (X - 14, Y - 52), (X, Y - 58), (X + 14, Y - 52), (X + 26, Y - 38), (X, Y - 33)], 14, 12, 'iron', z=30); t.blob([(X - 15, Y + 43), (X + 15, Y + 43), (X, Y + 66)], 12, 10, 'iron', z=30)
    def glow(P):
        yy, xx = np.mgrid[0:P.h, 0:P.w].astype('f4') / (SS * 4); d = np.hypot(xx - X, yy - Y) / (R - 1); P.over(slice(None), slice(None), np.clip(1.04 - .30 * d ** 2, 0, 1), np.clip((1 - d) * 16, 0, 1), NAMES.index('frost'))
    return t.end(.60, before=glow, after=lambda P: rim(P, .35), tear=.4)
def lumenrock(w, h, left):                          # light that has set like resin. left: how much of it nobody has taken yet
    t = T(w, h, 7, 4); r = t.r; t.blob([(8, 168), (20, 142), (54, 128), (96, 124), (140, 130), (172, 146), (184, 168)], 26, 22, 'stone'); t.faces(12, .3, 1, .12, .8); C = [(96, 20, 15, .02), (62, 46, 13, -.30), (128, 40, 13, .28), (38, 82, 10, -.62), (152, 78, 10, .58), (80, 70, 11, -.10), (114, 76, 11, .14)]
    def crystals(P):
        for n in (0, 1, 2, 3, 4, 5, 6):
            x, y, R, a = C[n]; whole = n in ((0, 1, 2, 3, 4, 5, 6), (0, 1, 2, 5, 6), (1, 4, 5, 6), (3, 6))[left]; b = np.array([96 + (x - 96) * .62, 140.]); tip = np.array([x, y], 'f4') if whole else b + (np.array([x, y]) - b) * .28; u = (tip - b) / np.hypot(*(tip - b)); q = np.array([-u[1], u[0]]); s_ = b + (tip - b) * (.74 if whole else .9)
            for poly, tone in (([b - q * R * .8, s_ - q * R, tip, s_ - q * R * .1, b - q * R * .1], .80), ([b - q * R * .1, s_ - q * R * .1, tip, s_ + q * R * .55, b + q * R * .5], .64), ([b + q * R * .5, s_ + q * R * .55, tip, s_ + q * R, b + q * R * .8], .46)):
                m = Image.new('L', (P.w, P.h)); ImageDraw.Draw(m).polygon([tuple(v * 4 * SS) for v in poly], fill=255); m = nd.gaussian_filter(np.asarray(m, 'f4') / 255, 1.2); yy = np.mgrid[0:P.h, 0:P.w][0].astype('f4') / (4 * SS); P.over(slice(None), slice(None), np.clip(tone + .16 * (yy - y) / 120 - .05 * noise(P.h, P.w, 60, n + 5, 2), .3, .9), m * .97, FI)
            if whole: P.stroke([tuple(v * 4) for v in (b - q * R * .1, s_ - q * R * .1, tip)], 5, .92, .8, 'fire', dry=.2, ends=(0, .5))
        t2 = T(w, h, 8, 4); t2.blob([(10, 170), (26, 152), (60, 144), (98, 146), (142, 146), (170, 154), (184, 170)], 18, 14, 'stone'); t2.faces(10, .3, 1, .12, .8); t2.c.light(amb=.1); t2.c.painted(brush=.09); t2.c.lines(); P.clay(t2.c, .7); P.warm(96 * 4, 128 * 4, 230, .7, 0.); rim(P, .3)
    return t.end(.6, after=crystals, tear=.4)
def sporecap(w, h):                                 # a mushroom one can jump on: broad, soft, and light on top
    t = T(w, h, 6, 3); t.limb([(250, 158, 42), (246, 128, 34), (250, 92, 40)], 'skin'); t.blob([(10, 86), (490, 86), (440, 116), (250, 124), (60, 116)], 14, 20, 'skin', z=-10)
    for i in range(46): x = 24 + i * 10; t.cut([(x, 90), (x + (250 - x) * .10, 108), (x + (250 - x) * .24, 124)], .9, 4, .5, (1, 0))
    t.blob([(4, 84), (22, 54), (84, 24), (170, 9), (250, 5), (330, 9), (416, 24), (478, 54), (496, 84), (430, 94), (250, 98), (70, 94)], 46, 46, 'skin', z=14)
    for x, y, a, b in ((120, 48, 26, 12), (218, 28, 20, 7), (300, 58, 34, 14), (392, 46, 24, 11), (60, 70, 14, 7), (452, 72, 13, 6), (196, 72, 16, 7)): t.blob([(x + a * np.cos(q), y + b * np.sin(q)) for q in np.linspace(0, 6.28, 12, endpoint=False)], 9, 7, 'bone', z=88 - abs(x - 250) * .06)
    t.c.bump(1., 24, 4); return t.end(.85, amb=.14, after=lambda P: rim(P, .6), tear=.5)
def plinth(w, h):
    t = T(w, h, 7, 4); t.blob([(12, 122), (118, 122), (122, 139), (8, 139)], 24, 4, 'stone', smooth=False); t.tube([(65, 126, 28), (65, 96, 17), (65, 70, 19), (65, 56, 30)], 'stone', 3); t.blob([(6, 20), (124, 20), (118, 44), (98, 64), (65, 72), (32, 64), (12, 44)], 40, 34, 'stone', z=8); t.cut([(20, 40), (65, 52), (110, 40)], 1.2, 4, .6, (1, 1)); t.faces(11, .22, 1, .1, .5)
    def light(P):
        yy, xx = np.mgrid[0:P.h, 0:P.w].astype('f4') / (SS * 4); d = np.hypot((xx - 65) / 52, (yy - 24) / 13); P.over(slice(None), slice(None), np.clip(.80 - .34 * d ** 2, 0, 1), np.clip((1 - d) * 12, 0, 1), FI); P.warm(260, 110, 210, .7, 0.); rim(P, .4)
    return t.end(.66, after=light, tear=.4)
def shrooms(w, h):
    t = T(w, h, 8, 5)
    for x, y, R, b in ((42, 30, 27, 44), (82, 62, 17, 80), (112, 78, 11, 114)): t.limb([(b, 114, R * .24), ((x + b) / 2, (y + 114) / 2, R * .17), (x, y + 6, R * .2)], 'skin'); t.blob([(x - R, y + 8), (x - R * .8, y - R * .35), (x, y - R * .85), (x + R * .8, y - R * .35), (x + R, y + 8), (x, y + 12)], R * .8, R * .8, 'skin', z=8)
    t.c.bump(.5, 10, 4); return t.end(.95, amb=.14, after=lambda P: rim(P, .5), tear=.4)
def stones(w, h, seed, at):
    t = T(w, h, seed, 4); r = t.r
    for x, y, a, b in at: t.blob([(x + a * np.cos(q) * r.uniform(.86, 1.05), y + b * np.sin(q) * r.uniform(.86, 1.05)) for q in np.linspace(0, 6.28, 9, endpoint=False)], b * .8, b * .6, 'stone', smooth=False)
    t.faces(13, .3, 1, .1); t.faces(5, .2, 2, .2, .3); return t.end(.72, amb=.10, after=lambda P: rim(P, .45))

DEPTH = dict(roots_a=lambda w, h: hanging(w, h, 5, 6), roots_b=lambda w, h: hanging(w, h, 6, 5), arch=arch, ribs=ribs, skull=bigskull, fossil_a=fossil_a, fossil_b=fossil_b, hooklantern=lantern, sporecap=sporecap, plinth=plinth, fern=lambda w, h: fern(w, h, 77), shrooms=shrooms,
    spire_a=lambda w, h: needles(w, h, 11, ((60, 86, 50), (178, 92, 72), (300, 206, 56))), spire_b=lambda w, h: needles(w, h, 12, ((84, 152, 70), (152, 100, 56), (262, 4, 60), (354, 8, 86), (446, 88, 60))), spire_c=lambda w, h: needles(w, h, 13, ((28, 168, 40), (196, 110, 46), (112, 300, 34))),
    stones_b=lambda w, h: stones(w, h, 9, ((40, 52, 36, 42), (88, 72, 17, 17))), stones_a=lambda w, h: stones(w, h, 10, ((42, 46, 38, 36), (104, 54, 28, 24), (150, 62, 17, 12))), **{f'lumenrock_{i}': (lambda w, h, i=i: lumenrock(w, h, i)) for i in range(4)})

# --- the sky of Emberfall (Tools/art/EmberfallFar.json) ---------------------------------------------------------
def worldtree(w, h):                                # the tree he has to climb. Dead, hollow, broken off high up, and something still burns in the break
    t = T(w, h, 5, 1.2); r = t.r; X = 730; top = [(646, 470), (652, 400), (664, 372), (680, 410), (694, 352), (712, 340), (722, 396), (742, 420), (764, 330), (780, 340), (788, 392), (800, 380), (812, 480)]
    t.blob([*top, (818, 640), (834, 860), (880, 1080), (990, 1320), (500, 1320), (590, 1090), (636, 860), (644, 640)], 120, 130, 'rust', smooth=False, flow=np.pi / 2)
    for x0, x1, x2, R in ((690, 640, 420, 40), (770, 850, 1080, 44), (730, 740, 700, 46), (712, 600, 520, 30), (752, 800, 960, 30)): t.limb([(x0, 760, R * .5, 60), (x0 + (x1 - x0) * .4, 980, R * .8, 60), (x1, 1160, R, 50), (x2, 1330, R * .9, 20)], k=22)
    for x, y, a, L, R in ((652, 800, -2.75, 560, 34), (812, 700, -.50, 600, 36), (650, 560, -2.55, 380, 24), (806, 520, -.80, 420, 25), (838, 960, -.22, 400, 24), (640, 930, -2.95, 330, 20)): bough(t, (x, y, 10), a, L, R, 5, -.04)
    pit(t.c, 716 * 1.2, 640 * 1.2, 34, 74, 130, .15); t.grain(1.1, 3, 110); return far(t, pale=.74, keep=.42, soft=1.6)
def crown(w, h):                                    # the fire in the break, seen from very far
    P = Paint(w * 2, h * 2, 5); P.m = 2; X, Y = w, h * 2 - 70; P.lit = np.full((P.h, P.w), .5, 'f4'); P.flame(X, Y, 120, 330, seed=4, lean=.08, tongues=4); a = np.array(P.finish(tear=.3, grain=0, unify=0)); a[..., :3] = np.minimum(a[..., :3], a[..., 3:] * np.array([.96, .40, .06], 'f4')); a = nd.gaussian_filter(a, (2.4, 2.4, 0));          # never cream: the look of the game turns pale fire grey
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype('f4'); f = a.shape[1] / w; d = np.hypot((xx - w * f / 2) / (w * f / 2), (yy - h * f * .62) / (h * f * .38)); g = np.clip(1 - d, 0, 1)[..., None] ** 2 * .55; col = np.array([1, .42, .10], 'f4'); a[..., :3] = a[..., :3] + (1 - a[..., 3:]) * g * col; a[..., 3:] = a[..., 3:] + (1 - a[..., 3:]) * g; return a

EMBER = dict(roots=roots, branch=branch, sleeper=sleeper, post=post, chain=chain, stump=stump, ember=ember, shell=shell, plat_4=lambda w, h: plat(w, h, 21), plat_6=lambda w, h: plat(w, h, 22), plat_9=lambda w, h: plat(w, h, 23), sprout=sprout, spikes=spikes)
LIFE = dict(far_tower=far_tower, far_bird=far_bird, far_tree=far_tree, far_arch=far_arch, far_ribs=far_ribs)
KINDS = dict(vine_a=vine, vine_b=vine, pillar=pillar, statue=statue, statue_broken=lambda w, h, s: statue(w, h, s, False), cage=cage, banner=banner, stalk=stalk, graves=graves, fern=fern, jar_a=lambda w, h, s: jar(w, h, s, False), jar_b=lambda w, h, s: jar(w, h, s, True), bones=bones, grass_a=lambda w, h, s: grass(w, h, s, 70), grass_b=lambda w, h, s: grass(w, h, s, 80), skull=skull, candles=candles, bloom=bloom, bird_0=lambda w, h, s: bird(w, h, s, 0), bird_1=lambda w, h, s: bird(w, h, s, 1), bird_2=lambda w, h, s: bird(w, h, s, 2), rubble=rubble, flame=flame, shard=shard)
TINT = dict(ash=(1, 1, 1), moss=(.90, 1, .86), sky=(1, .94, .88))          # a breath of colour, the light of the region does the rest
def life(name):
    if name in LIFE: return LIFE[name]
    kit, kind = name.split('_', 1); n = list(TINT).index(kit)
    def draw(w, h): a = np.array(KINDS[kind](w, h, 31 + n + 3 * list(KINDS).index(kind))); g = a[..., :3]; warm = np.clip((g[..., :1] - g[..., 2:3]) * 3, 0, 1); a[..., :3] = g * (warm + (1 - warm) * np.array(TINT[kit], 'f4')); return a
    return draw
SHEETS = {'EmberfallScenery': EMBER.get, 'Life': life, 'GroundDepth': DEPTH.get, 'EmberfallFar': dict(tree=worldtree, crown=crown).get}
TIMES = {'EmberfallFar': 1.}                       # how many dots of the picture one number of the json is

def one(job):
    sheet, i = job; a = SHEETS[sheet](i['name'])(i['w'], i['h']); return i, a

def paste(jobs, size, k):
    from concurrent.futures import ProcessPoolExecutor as Ex
    out = np.zeros((size[1], size[0], 4), 'f4')
    with Ex(6) as ex:
        for i, a in ex.map(one, jobs):
            x, y, w, h = (int(round(i[q] * k)) for q in 'xywh'); a = np.dstack([np.asarray(Image.fromarray(a[..., q].astype('f4')).resize((w, h), Image.LANCZOS)) for q in range(4)]); out[y:y + h, x:x + w] = np.clip(a, 0, 1)[:out.shape[0] - y, :out.shape[1] - x]
    return out
def png(a, path): Image.fromarray((np.dstack([np.clip(a[..., :3] / np.maximum(a[..., 3:], 1e-3), 0, 1), np.clip(a[..., 3], 0, 1)]) * 255).astype('u1'), 'RGBA').save(path)

if __name__ == '__main__':
    name, path, out = sys.argv[1:4]; only = sys.argv[4:]; items = json.load(open(os.path.join(HERE, '..', name + '.json')))['items']      # only some names: the rest stays as it is in the sheet
    items = [i for i in items if not only or any(i['name'].startswith(q) or i['name'].endswith(q) for q in only)]; im = Image.open(path).convert('RGBA'); K = TIMES.get(name, 1.5); a = paste([(name, i) for i in items], im.size, K)
    if only:
        old = np.asarray(im, 'f4') / 255; old = np.dstack([old[..., :3] * old[..., 3:], old[..., 3]])
        for i in items: x, y, w, h = (int(round(i[q] * K)) for q in 'xywh'); old[y:y + h, x:x + w] = a[y:y + h, x:x + w]
        a = old
    png(a, out)
