# The hero of the game itself, frame by frame, the same bird as in the story: burnt black, one burning eye, a crack in the
# chest. His fire is a picture of its own, because it grows as his life runs out (Assets/Scripts/Player/HeroFire.cs).
#   py -3 Tools/art/dark/player.py [Idle Run Jump Fall Attack Burst Fire Arms]      writes Assets/Sprites/Player/<pose>/frame000N.png and Fire/
import os, sys, json
import numpy as np
from PIL import Image
from ink import Plate, Rig, TAU
from cast import crack, ORANGE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Assets', 'Sprites', 'Player'); S = 256


def wing(r, side, u, z):
    """One wing held out to the side. u: 0 hangs, 1 is as high as it goes."""
    n = r.p.rng; a = 1.05 - 1.45 * u; d = lambda v: v if side > 0 else np.pi - v; S0 = np.array([14. if side > 0 else -22., -124.]); E = S0 + 52 * np.array([side * np.cos(a - .25), np.sin(a - .25)]); W = E + 50 * np.array([side * np.cos(a + .2), np.sin(a + .2)])
    for i in range(10):
        t = i / 9; P = S0 + (E - S0) * min(1, t * 2) + (W - E) * max(0, t * 2 - 1); r.feather(*P, 62 + 62 * t, 25, d(a + 1.25 * (1 - t) ** 1.2 + .06 + n.normal() * .03), z + i, (side * .3, .2 - t * .5), .66, .9, .12 * side)
    for i in range(7): t = i / 6; P = S0 + (E - S0) * min(1, t * 2) + (W - E) * max(0, t * 2 - 1); r.feather(*P, 36 + 18 * t, 17, d(a + .95 * (1 - t) + .1), z + 14 + i, (side * .2, -.3), .7, .9)
    r.limb([tuple(S0), tuple(E), tuple(W)], [13, 9, 4], z + 24, .7)


def bird(r, legs, bow=0., cloak=0., blow=0., lift=0., burn=1., gape=0., wings=None):
    """legs: hip, knee, foot of the far and the near one. cloak: how the feathers sway. blow: how much the wind takes them back.
    lift: how much they stand up when he falls. Drawn with few and big feathers: on the screen he is a hundred and thirty dots tall."""
    n = r.p.rng
    if wings is not None: wing(r, 1, wings, -70)
    for (hip, knee, foot), z, a in zip(legs, (-40, -8), (.42, .62)):
        r.limb([hip, knee, foot], [11, 7, 6], z, a); d = 1 if foot[0] >= knee[0] - 14 else -1
        for q in (17, 9, -11): r.limb([(foot[0] - 1, foot[1] - 2), (foot[0] + q * .6, foot[1] - 3), (foot[0] + q, foot[1] + 3)], [6, 5, 2], z + 2, a)
    for i in range(6): r.feather(-16 - i * 3, -112 + i * 11, 112 - i * 6 - blow * 12, 27, 2.10 + i * .05 + blow * (.62 - i * .03) + cloak * (.5 + i * .1) + lift * .55, -36 + i, (-.6, .1), .62, .9, .10 + lift * .2)
    r.shape([(-8, -142), (26, -140), (44, -104), (42, -66), (20, -44), (-12, -48), (-26, -90)], 0, 40, 34, .34, ang=1.4)
    g = r.shape([(-34, -148), (6, -154), (24, -134), (12, -104), (6, -72), (2 - blow * 12, -40, 1), (-22 - blow * 16, -48), (-46 - blow * 26, -34 - lift * 10, 1), (-54 - blow * 14, -62), (-74 - blow * 20, -56 - lift * 16, 1), (-60, -100)], 34, 44, 40, .5)
    r.coat(g, lambda x, y: 1.92 - (x + 60) / 200 + blow * .55 + cloak * .4, lambda x, y: 36, a=.66, rag=.95, wide=.36)
    for i in range(5): r.feather(-50 + i * 11, -84 + i * 4, 62 + n.random() * 8, 20, 2.06 - i * .13 + blow * .6 + cloak + lift * (.7 - i * .1), 78, (-.3, .3), .66, .95)
    for i in range(3): r.feather(32 + i * 3, -122 + i * 17, 50 - i * 4, 17, 1.35 - i * .06 + cloak * .5 + blow * .5 - lift * .8, 40, (.5, .1), .55, .95)
    if wings is not None: wing(r, -1, wings, 84)
    h = Rig(r.p, *r.at((-2, -142)), r.s, r.f, r.z + 70 * r.s, r.fog, bow + r.lean)
    for i in range(5): h.feather(-20 - i * 4, -60 + i * 14, 54 - i * 4, 19, -2.62 - i * .22 + blow * .22 + cloak * .5, -6 + i, (-.6, -.4), .7, .85, -.10)
    if gape: h.shape([(38, -26), (62, -20), (86, 6, 1), (58, -4), (36, -8)], 16, 8, 8, .7, ang=.5)
    h.shape([(36, -46), (62, -44), (90, -25), (101, 2, 1), (77, -9), (40, -12)], 22, 12, 15, .95, ang=lambda x, y: .3 + (x - 38) / 70)
    g = h.shape([(-40, 6), (-46, -34), (-26, -70), (12, -82), (42, -64), (52, -34), (40, -6), (4, 10)], 0, 44, 42, .5); h.coat(g, lambda x, y: np.arctan2(y + 24, x - 66), lambda x, y: 20 + max(0, 40 - x) * .2, a=.66, rag=.9, wide=.42)
    h.shape([(6, -46), (24, -58), (46, -46), (43, -24), (22, -16), (5, -29)], 40, 8, -14, .02)
    h.shape([(25 + a * 1.35, -37 + b * 1.35) for a, b in ((-9, 2), (-4, -6), (5, -7), (10, -2), (5, 6), (-3, 7))], 42, 4, 2, 0, lum=np.array([3.4, 2.2, .9]), edge=1.); h.glow(25, -37, 13, .9, ORANGE)
    h.limb([(0, -50), (24, -65), (54, -47)], [2, 9, 2], 50, .6)
    L = np.array([3.4, 1.7, .42]) * burn; c = (27, -94)
    for q, w in (([(-5, -44), (3, -30), (-5, -20), (7, -9), (0, 2), (7, 13), (-4, 25), (1, 38)], [.8, 4.4, 6.5, 9, 9, 7, 4.4, .8]), ([(-5, -20), (-19, -17), (-29, -27)], [4.6, 3, .6]), ([(7, -9), (18, -13), (28, -4)], [5, 3.4, .6]), ([(0, 2), (-14, 7), (-21, 19)], [5, 3.6, .6]), ([(7, 13), (17, 19), (15, 30)], [4.4, 2.6, .6])):
        crack(r, [(c[0] + u, c[1] + v) for u, v in q], w, 38, L)
    r.light(c[0] + 6, c[1], 84, 1.25 * burn, 52, ORANGE, .1); X, Y = h.at((-16, -64))[:2]
    r.p.light(X, Y - 20 * r.s, r.z + 130 * r.s, 1.5, 92 * r.s, ORANGE, .45)
    return X, Y


def frame(name, i, legs, x=120, y=249, s=.93, lean=0., seed=4, w=S, file=None, **o):
    p = Plate(w, S, 4, seed); q = Plate.strokes; p.strokes = lambda D, l=22, sd=5, fine=.8: q(p, D, 34, sd, 1.7)
    X, Y = bird(Rig(p, x, y, s, 1, 0, 0, lean), legs, **o); solid = p.z > -800; glow = p.glows; p.glows = []
    im = np.asarray(p.ink(p.shade(.05, (-1, -.55, .9, np.array([.62, .70, .80]))), out=None)).astype(np.float32); im = np.dstack([im, solid * 255.])
    im[..., :3] *= solid[..., None]; a = np.asarray(Image.fromarray(im.astype(np.uint8), 'RGBA').convert('RGBa').resize((w, S), Image.BOX)); im = Image.frombytes('RGBa', (w, S), a.tobytes()).convert('RGBA')
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); im.save(os.path.join(d, file or f'frame{i:04}.png')); print(name, i, 'fire at', round((X - w / 2) / 100, 2), round((128 - Y) / 100, 2), flush=True)


def stand(b=0): return [((-8, -64), (-4, -34), (-10, -2)), ((22, -64), (27, -34), (20, -2))]
def run(u):
    """One step of the run. u: 0 to 1 round the circle; the other leg is half a circle behind."""
    out = []
    for o in (.5, 0):
        a = (u + o) % 1 * TAU; fx = 8 + 46 * np.cos(a); up = max(0, -np.sin(a)) * 46; back = max(0, np.sin(a)) * 0; hip = (6, -66); foot = (fx, -2 - up); mid = ((hip[0] + fx) / 2 + 15 + up * .28, (hip[1] + foot[1]) / 2 - up * .16); out.append((hip, mid, foot))
    return out


POSES = {
    'Idle': lambda: [frame('Idle', i, stand(), y=249, seed=4, bow=b, cloak=c, s=.93 + g) for i, (b, c, g) in enumerate(((0, 0, 0), (.02, .04, .006), (.04, .07, .010), (.02, .03, .006)))],
    'Run': lambda: [frame('Run', i, run(i / 8), x=116, y=250 - 5 * abs(np.sin(i / 8 * TAU)), lean=.24, bow=-.14, blow=1. + .12 * np.sin(i / 8 * TAU * 2), cloak=.10 * np.sin(i / 8 * TAU * 2 + 1), seed=4) for i in range(8)],
    'Jump': lambda: [frame('Jump', i, [((-6, -66), (12, -44), (-10, -22)), ((20, -66), (36 + i * 3, -42), (20 + i * 4, -14 + i * 3))], lean=.08, bow=-.16, blow=.25 - i * .08, cloak=-.30 + i * .06, seed=4) for i in range(3)],
    'Fall': lambda: [frame('Fall', i, [((-6, -64), (4, -38), (-14, -14)), ((20, -64), (32, -36), (26, -6))], lean=-.04, bow=.14, blow=.25, lift=1. + .16 * np.sin(i * 2.1), cloak=.08 * np.sin(i * 2.1), seed=4) for i in range(3)],
    # The heal: he folds up round his fire, then throws his wings open.
    'Burst': lambda: [frame('Burst', 0, [((-8, -58), (10, -38), (-10, -2)), ((22, -58), (40, -36), (20, -2))], x=118, y=249, s=.86, lean=.16, bow=.5, blow=-.1, cloak=-.1, burn=1.5, seed=4, file='wind-up.png')] + [frame('Burst', i, [((-8, -64), (-6, -36), (-14, -4)), ((22, -64), (28, -36), (20, -2))], x=250, w=512, bow=-.10 - .06 * i, burn=1.5, wings=u, seed=4) for i, u in enumerate((.1, .45, .8, 1.))],
    'Attack': lambda: [frame('Attack', i, [((-8, -62), (-20 - k, -34), (-40 - k * 1.4, -2)), ((22, -64), (44 + k * .6, -40), (44 + k, -2))], lean=l, bow=b, blow=w, cloak=.05 * i, gape=1, seed=4) for i, (l, b, w, k) in enumerate(((-.06, .06, .15, 0), (.16, -.06, .55, 8), (.20, -.02, .75, 10)))],
}


def arms(w=280, h=84):
    """What holds the weapon: a thin burnt wing and a claw that closes. Cut as Tools/art/Arms.json says."""
    p = Plate(w, h, 4, 5); n = p.rng; q = Plate.strokes; p.strokes = lambda D, l=22, sd=5, fine=.8: q(p, D, 30, sd, 1.7)
    for i in range(7): p.feather(14 + i * 19, 40 + i * .6, 62 - i * 5, 22, .42 + n.normal() * .05, i, (-.2, .3), .7, 0, .95, .06)
    for i in range(6): p.feather(12 + i * 20, 38 + i, 44 - i * 2, 16, .12 + n.normal() * .06, 12 + i, (-.1, -.4), .8, 0, .9)
    p.limb([(8, 40), (80, 36), (176, 44)], [20, 13, 9], 24, .75)
    for i in range(3): x = 216 + i * 17; p.limb([(x - 2, 18), (x + 9, 30), (x + 8, 52), (x - 5, 70)], [9, 14, 11, 3], 20 + i, .95)
    p.limb([(204, 30), (222, 22), (256, 24)], [9, 14, 9], 18, .8); p.limb([(212, 60), (226, 66), (246, 60)], [4, 10, 8], 10, .8)
    p.light(150, -60, 90, 1.5, 200, np.array([.80, .84, .92]), 0); p.light(20, 70, 70, .7, 90, ORANGE, 0)
    im = np.asarray(p.ink(p.shade(.09, (-1, -.55, .9, np.array([.62, .70, .80]))), out=None)).astype(np.float32); solid = p.z > -800; im = np.dstack([im * solid[..., None], solid * 255.]).astype(np.uint8)
    a = np.asarray(Image.fromarray(im, 'RGBA').convert('RGBa').resize((w, h), Image.BOX)); Image.frombytes('RGBa', (w, h), a.tobytes()).convert('RGBA').save(os.path.join(OUT, '..', '..', 'Resources', 'Player', 'Arms.png')); print('Arms')


def fire(n=8, w=200, h=260):
    """Eight pictures of one flame that runs in a circle: the tongues climb, bend and let go."""
    for f in range(n):
        p = Plate(w, h, 4, 3); ph = f / n * TAU; x, y = w / 2, h - 28; r = np.random.default_rng(7); q = Plate.strokes; p.strokes = lambda D, l=22, sd=5, fine=.8: q(p, D, 40, sd, 1.7)
        for j, (c, z, m) in enumerate((((.72, .20, .03), 1.12, 6), ((1.5, .56, .08), .88, 5), ((2.6, 1.35, .30), .62, 4), ((3.4, 2.9, 1.9), .36, 3))):
            for i in r.permutation(m):
                a = (i - (m - 1) / 2) / m * 2; k = r.random() * 6; turns = r.choice([1, 1, 2]); H = (186 - 74 * abs(a) ** 1.3) * z * (1 + .17 * np.sin(ph * turns + k)); W = (34 + r.random() * 12) * z; X = a * 54 * z; b = (r.normal() * 8 - a * 16) + 13 * np.sin(ph * turns + k + 1.6); c2 = r.choice([-1, 1]) * 14 * z * np.cos(ph + k); B = X * .4
                pts = [(B - W * .5, 2 - abs(X) * .1), (X - W * 1.0, -H * .22), (X - W * .4 + c2, -H * .50), (X + b * .6 - W * .1 - c2 * .3, -H * .8), (X + b + c2, -H, 1), (X + b * .5 + W * .5 - c2 * .2, -H * .7), (X + W * .75 + c2, -H * .44), (X + W * 1.0, -H * .18), (B + W * .5, 2 - abs(X) * .1), (B, 15 - abs(X) * .2, 1)]
                got = p.shape([(x + u, y + v, *e) for u, v, *e in pts], j * 6, 10, 3, 0, lum=np.array(c), edge=1.4)
                if got: ys, xs, mm = got; g = np.clip((p.Y[ys, xs] - (y - H)) / H, 0, 1)[..., None]; p.em[ys, xs] = np.where(mm[..., None], p.em[ys, xs] * (.35 + .8 * g), p.em[ys, xs])
        solid = p.z > -800; v = p.em; rgb = 1 - np.exp(-v * 1.5); im = np.dstack([rgb * 255 * solid[..., None], solid * 255.]).astype(np.uint8)
        a = np.asarray(Image.fromarray(im, 'RGBA').convert('RGBa').resize((w, h), Image.BOX)); d = os.path.join(OUT, '..', '..', 'Resources', 'Player', 'Fire'); os.makedirs(d, exist_ok=True); Image.frombytes('RGBa', (w, h), a.tobytes()).convert('RGBA').save(os.path.join(d, f'frame{f:04}.png'))
    print('Fire', n)


if __name__ == '__main__':
    for k in sys.argv[1:] or [*POSES, 'Fire', 'Arms']: {'Fire': fire, 'Arms': arms, **POSES}[k]()
