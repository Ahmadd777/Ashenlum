# The pictures of the opening. py -3 story.py [names]  writes Docs/concept/last_spark/<name>.webp
import sys, os, time
from cast import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Docs', 'concept', 'last_spark'); SHOTS = {}
def shot(w, h): return lambda f: SHOTS.setdefault(f.__name__, (f, w, h))


def star(p, x, y, s, z): p.shape([(x + np.cos(a) * q * s, y + np.sin(a) * q * s, 1) for a, q in ((i / 16 * TAU, (30 if i % 4 == 0 else 13) if i % 2 == 0 else 6) for i in range(16))], z, 5, 2, 0, lum=np.array([3.4, 2.9, 1.8]), smooth=False, edge=.8)


@shot(1552, 852)
def king(w, h): # on his throne, with the fire in a cage
    p = Plate(w, h, 1.5, 4); q = p.rng
    for i in range(26): a = -2.9 + i * .108; branch(p, 560 + np.cos(a) * 60, 560 + np.sin(a) * 60, a, 420 + q.random() * 200, 30, -260, .3, 2, .26)
    r = Rig(p, 440, 560, .86, 1, 40, lean=.12)
    g = p.shape([(20, 900), (90, 730), (220, 590), (370, 520), (510, 530), (620, 610), (690, 740), (720, 900)], 0, 200, 170, .6); p.coat(g, lambda x, y: 1.85 - (x - 380) / 620, lambda x, y: 92, a=.6, rag=.85, wide=.3)
    beakhead(r, True)
    grasp(r, 170, 190, 640, 60, 250, 1.25)
    x, y = 1150, 640; flame(p, x, y + 90, 1.0, 30)
    for i in range(9):
        a = (i / 8 - .5) * np.pi; bx = np.sin(a) * 170; zz = 40 + np.cos(a) * 130; p.limb([(x, y - 330), (x + bx * .7, y - 270), (x + bx, y - 120), (x + bx * 1.02, y + 60), (x + bx * .8, y + 150)], [9, 11, 13, 13, 11], zz, .30, rough=.10)
    for yy, rx in ((y - 150, 172), (y + 20, 178), (y + 140, 146)): p.limb([(x - rx, yy), (x - rx * .6, yy + 22), (x, yy + 30), (x + rx * .6, yy + 22), (x + rx, yy)], [12, 16, 18, 16, 12], 176, .30, rough=.08)
    for i in range(8): p.shape([(x - 9 + (i % 2) * 5, y - 350 - i * 46), (x + 9 - (i % 2) * 5, y - 350 - i * 46), (x + 9 - (i % 2) * 5, y - 386 - i * 46), (x - 9 + (i % 2) * 5, y - 386 - i * 46)], 60, 5, 6, .35)
    p.light(x - 40, y - 40, 420, 3.2, 520, ORANGE, .75); p.light(x, y, 90, 1.6, 200, ORANGE, .5); p.glow(x, y - 40, 150, .7, ORANGE)
    return p.ink(p.shade(.012, (-1, -.6, .7, COLD)), out=(w, h))



def tie(p, x, y, n, s, z, a=.5): # coals and sticks under a fire
    q = p.rng
    for _ in range(n): u = q.normal() * 60 * s; b = q.normal() * .5; l = (30 + q.random() * 50) * s; p.limb([(x + u - np.cos(b) * l, y + 6 * s - np.sin(b) * l * .4), (x + u + np.cos(b) * l, y + 6 * s + np.sin(b) * l * .4)], [9 * s, 12 * s, 6 * s], z, a, rough=.1)


@shot(1552, 852)
def world(w, h): # the great tree, alive, with the bird of fire at its top
    p = Plate(w, h, 1.5, 11); X = 776
    for x, s_, f in ((90, .5, .8), (330, .34, .88), (1240, .4, .86), (1470, .55, .78)): tree(p, x, 800 - 560 * s_, 800, 150 * s_, -500, f, 1.1, .5, int(x), 3, 7, 5)
    ground(p, 806, 10, -60, .45, .5, 5)
    tree(p, X, 345, 822, 235, 0, .05, 1.15, .75, 21, 5, 15, 11, 1.25)
    ground(p, 838, 12, 160, 0, .5, 6)
    r = Rig(p, X, 350, .50, 1, 130); firebird(r, 1.5, 1.)
    for i, x in enumerate((180, 262, 318, 455, 1085, 1160, 1262, 1330, 1420)): pilgrim(Rig(p, x, 846 + (i * 7) % 11, .19 + (i % 3) * .025, 1 if x < X else -1, 220), -.28)
    p.light(X, 240, 330, 2.7, 330, PALE, .5); p.light(X, 200, 60, 2.6, 290, ORANGE, .8); p.glow(X, 230, 170, 1.15, ORANGE); p.glow(X, 215, 55, 1.4, PALE)
    A = np.arctan2(p.Y - 230, p.X - X)
    return p.ink(p.shade(.02, (0, -1, .35, ORANGE), .012), backdir=A, out=(w, h))


@shot(960, 852)
def warm(w, h): # hunched birds round the fire
    p = Plate(w, h, 1.5, 12); ground(p, 640, 8, -120, .1, .55, 2); X = 480
    for x, s_, f in ((240, .72, 1), (400, .60, 1), (565, .62, -1), (715, .74, -1)): pilgrim(Rig(p, x, 640 + s_ * 20, s_, f, -60, .05), .25)
    tie(p, X, 668, 9, 1.1, 0); flame(p, X, 676, 1.0, 10)
    for x, s_, f in ((120, 1.45, 1), (850, 1.5, -1)): pilgrim(Rig(p, x, 930, s_, f, 200), .18)
    p.light(X, 540, 60, 3.0, 400, ORANGE, .7); p.light(X, 470, 420, 1.1, 420, ORANGE, .5); p.glow(X, 560, 180, .85, ORANGE)
    return p.ink(p.shade(.006, None, .006), backdir=np.arctan2(p.Y - 560, p.X - X) + 1.57, out=(w, h))


@shot(576, 852)
def asleep(w, h): # the one night of the year
    p = Plate(w, h, 1.5, 13); branch(p, -40, 700, .02, 760, 74, -10, 0, 3, .7); r = Rig(p, 300, 690, 1.12, 1, 30); firebird(r, .22, 0., .55)
    p.light(300, 560, 260, 1.15, 210, ORANGE, .5); p.glow(300, 520, 90, .35, ORANGE)
    return p.ink(p.shade(.012, (-.7, -.8, .5, COLD)), out=(w, h))


@shot(900, 852)
def afraid(w, h): # the thief, alone, before he is one
    p = Plate(w, h, 1.5, 14)
    for i in range(9): branch(p, -30 + i * 120, 900, -1.57 + p.rng.normal() * .25, 800, 40, -300, .5, 3, .4)
    r = Rig(p, 420, 590, .84, 1, 40, lean=.10)
    g = p.shape([(60, 920), (110, 760), (230, 620), (360, 560), (500, 570), (590, 650), (640, 780), (660, 920)], 0, 190, 170, .6); p.coat(g, lambda x, y: 1.8 - (x - 360) / 560, lambda x, y: 84, a=.6, rag=.85, wide=.3)
    beakhead(r, False, 1.)
    p.light(-120, 60, 380, .9, 620, COLD, .6); p.light(980, -120, 420, .75, 760, COLD, .5)
    return p.ink(p.shade(.006, (-1, -.7, .8, COLD), .008, COLD), out=(w, h))


@shot(636, 852)
def greed(w, h): # the eye, with the fire in it
    p = Plate(w, h, 1.5, 15); r = Rig(p, 60, 1180, 2.35, 1, 0); beakhead(r, False, 0., True)
    ex, ey = r.at((118, -322))[:2]; p.shape([(ex - 62, ey + 6), (ex - 24, ey - 40), (ex + 26, ey - 40), (ex + 62, ey - 4), (ex + 26, ey + 36), (ex - 26, ey + 38)], 470, 22, 14, .1, lum=np.array([.16, .06, .02])); flame(p, ex, ey + 30, .30, 500, 1.3)
    p.light(620, 900, 760, 2.6, 520, ORANGE, .6)
    return p.ink(p.shade(.01, (-1, -.7, .6, COLD)), out=(w, h))


@shot(1552, 852)
def theft(w, h):
    p = Plate(w, h, 1.5, 16); x, y = 1010, 470
    b = Rig(p, 1270, 900, 1.35, -1, -160, .0); firebird(b, .05, .12, .7)
    r = Rig(p, 400, 640, 1.0, 1, 60, lean=.24)
    g = p.shape([(-60, 920), (-20, 760), (110, 640), (300, 580), (470, 590), (590, 680), (640, 800), (650, 920)], 0, 200, 180, .6); p.coat(g, lambda x, y: 2.0 - (x - 300) / 620, lambda x, y: 96, a=.6, rag=.9, wide=.3)
    beakhead(r, False, 1.2, True)
    flame(p, x, y + 120, 1.15, 200); m = p.rng
    for i, (dx, dy, a, l) in enumerate(((-300, 190, -.10, 430), (-310, 230, .10, 440), (-290, 260, .28, 380))): p.feather(x + dx, y + dy, l, 64, a, 180 + i * 8, (0, -.6), .7, 0, .4, -.10)
    for i, (dx, dy, a, l) in enumerate(((-290, 120, -.62, 330), (-300, 160, -.40, 420), (-310, 205, -.20, 470), (-300, 240, .02, 460), (-280, 268, .2, 380))): p.feather(x + dx, y + dy, l, 58, a, 300 + i * 9, (0, -.3), .5, 0, .35, .22 - i * .05)
    for i in range(18): q = i / 18; p.feather(420 + q * 330, 760 - q * 90 + m.normal() * 14, 170, 48, .15 - q * .3, 280 + i, (-.1, -.5), .55, 0, .7)
    p.light(x, y, 330, 3.6, 480, ORANGE, .7); p.light(x, y + 40, 210, 2., 240, PALE, .4); p.glow(x, y, 190, .9, ORANGE)
    return p.ink(p.shade(.008, (-1, -.6, .7, COLD)), backdir=np.arctan2(p.Y - y, p.X - x), out=(w, h))


@shot(700, 852)
def ash(w, h): # what is left of the bird of fire
    p = Plate(w, h, 1.5, 17); branch(p, -40, 760, -.03, 860, 90, -10, 0, 3, .6); r = Rig(p, 350, 720, 1.22, 1, 30); firebird(r, 0., .3, .8)
    p.light(-60, -120, 420, 1.3, 720, BONE * .9, .7); p.light(820, 60, 420, .8, 520, BONE * .9, .5)
    im = p.ink(p.shade(.02, (-1, -.7, .5, BONE), .015, BONE), out=(w, h)); q = np.random.default_rng(3); d = ImageDraw.Draw(im)
    for _ in range(1300): # it comes apart towards the right, in flakes
        t = q.random() ** 1.6; x = 330 + q.normal() * 90 + t * 380; y = 420 + q.normal() * 170 - t * 190; z = (1.2 + q.random() ** 3 * 9) * (1 - t * .6); c = int(q.uniform(70, 215)) if q.random() < .62 else 9; a = q.random() * 6
        d.polygon([(x + np.cos(a + u) * z * k, y + np.sin(a + u) * z * k * .7) for u, k in ((0, 1.2), (1.3, .5), (2.6, 1), (3.9, .6), (5., .9))], fill=(c, c, int(c * .96)))
    return snow(im, 260, 4)


@shot(836, 418)
def dead(w, h): # the tree without its fire
    p = Plate(w, h, 1.7, 18)
    for x, s_, f in ((60, .30, .7), (700, .36, .66)): tree(p, x, 390 - 330 * s_, 390, 100 * s_, -500, f, 1.1, .5, int(x), 3, 7, 5)
    tree(p, 418, 70, 392, 120, 0, .06, 1.25, .8, 21, 5, 15, 9, 1.35); ground(p, 392, 6, 60, 0, .8, 3)
    p.light(100, -200, 500, .9, 700, BONE, .4); return snow(p.ink(p.shade(.02, (-.6, -1, .45, BONE), .035, BONE), out=(w, h)), 320, 5)


@shot(836, 418)
def frozen(w, h):
    p = Plate(w, h, 1.7, 19); ground(p, 372, 6, -40, 0, .8, 2)
    for x, s_, f, b in ((90, 1.0, 1, .3), (250, 1.14, 1, .5), (420, .96, -1, .1), (590, 1.18, 1, .62), (750, 1.02, -1, .4)): pilgrim(Rig(p, x, 392 + s_ * 12, s_, f, int(x) % 90, 0), b, True)
    q = p.rng
    for x in range(20, 830, 13):
        l = 12 + q.random() ** 3 * 74; p.limb([(x, -4), (x + q.normal() * 2, l * .5), (x + q.normal() * 2, l)], [9, 6, .8], 300, .9, edge=.6)
    p.light(-80, -160, 420, 1.35, 620, COLD * 1.05, .6); return snow(p.ink(p.shade(.012, (-.5, -1, 1.1, COLD), .012, COLD), out=(w, h)), 330, 6, c=(214, 224, 236))


@shot(1116, 852)
def away(w, h): # one spark gets out between the bars, past him
    p = Plate(w, h, 1.5, 20); x, y = 330, 560
    k = Rig(p, 880, 1010, 1.05, -1, -260, lean=.16); g = p.shape([(620, 900), (660, 760), (780, 690), (930, 680), (1060, 740), (1180, 900)], -330, 170, 150, .6); p.coat(g, lambda x, y: 1.5 + (x - 880) / 700, lambda x, y: 92, a=.6, rag=.85, wide=.3); beakhead(k, True, 1.3, True)
    flame(p, x, y + 190, 1.7, 0)
    for i in range(9): bx = np.sin((i / 8 - .5) * np.pi) * 330; zz = 60 + np.cos((i / 8 - .5) * np.pi) * 120; p.limb([(x + bx * .2, 60), (x + bx * .8, 170), (x + bx, 400), (x + bx * 1.02, 900)], [17, 20, 24, 24], zz, .32, rough=.07)
    for yy, q in ((250, 330), (600, 350)): p.limb([(x - q, yy), (x - q * .6, yy + 34), (x, yy + 46), (x + q * .6, yy + 34), (x + q, yy)], [22, 28, 30, 28, 22], 190, .32, rough=.05)
    sx, sy = 742, 236; p.light(x, y, 40, 2.6, 330, ORANGE, .5); p.light(x + 60, y - 60, 420, 1.0, 420, ORANGE, .4); p.glow(x, y, 150, .7, ORANGE); p.light(sx, sy, 120, 2.0, 170, ORANGE, .2); p.glow(sx, sy, 40, 1.5, PALE); p.glow(sx, sy, 100, .4, ORANGE); star(p, sx, sy, 1.25, 330)
    return p.ink(p.shade(.006, (1, -.7, .6, COLD)), backdir=np.arctan2(p.Y - sy, p.X - sx), out=(w, h))


@shot(420, 852)
def falling(w, h): # past the whole tree, down
    p = Plate(w, h, 1.6, 21); X = 330
    p.shape([(150, -30, 1), (190, 200), (160, 460), (100, 700), (20, 880, 1), (460, 880, 1), (460, -30, 1)], 0, 210, 170, .7, lambda x, y: 1.5 + .22 * np.sin(y * .012 + x * .02), tex=bark(300, 6), rough=30)
    for y, sd, l in ((90, -1, 300), (330, -1, 260), (560, -1, 330)): branch(p, 200, y, np.pi - .15, l, 34, 60, 0, 3, .65, -.04)
    for x, y, f in ((86, 84, 1), (108, 556, 1)): pilgrim(Rig(p, x, y, .30, f, 120), .5, True)
    sx, sy = 128, 412; p.light(sx, sy, 110, 2.6, 130, ORANGE, .5); p.glow(sx, sy, 60, 1.2, ORANGE); p.glow(sx, sy, 18, 2.4, PALE)
    for i in range(7): u = i / 6; p.shape([(sx - 5 * (1 - u) + (i - 3) * 2.4, sy - 6), (sx + (i - 3) * 6, sy - 90 - 130 * (1 - abs(i - 3) / 4), 1), (sx + 5 * (1 - u) + (i - 3) * 2.4, sy - 6)], 200, 3, 1, 0, lum=np.array([1.7, .85, .22]), edge=.6)
    p.light(-200, -200, 500, .35, 900, COLD, .3); return snow(p.ink(p.shade(.012, (-1, -.2, .6, COLD), .01, COLD), backdir=np.full_like(p.X, 1.57), out=(w, h)), 150, 7)




def hall_of_roots(p, w, y, mid):
    q = p.rng; n = int(w / 78)
    for i in range(n + 1): x = i * w / n + q.normal() * 22; far = i % 2; k = (x - mid) / w; p.limb([(x, -40), (x + q.normal() * 30, y * .3), (x + k * 30 + q.normal() * 36, y * .66), (x + k * 130 + q.normal() * 26, y + 26)], [92, 74 + q.random() * 26, 48, 20], -420 + 60 * (1 - far), .62, .22 + .34 * far, rough=.07)


@shot(1552, 852)
def below(w, h): # the bottom of the world
    p = Plate(w, h, 1.5, 22); hall_of_roots(p, w, 680, 940); ground(p, 690, 10, -20, 0, .8, 9)
    r = Rig(p, 900, 756, 1.7, 1, 60, lean=.10); hero(r, 0, 0, .80, False); ground(p, 768, 9, 200, 0, .8, 11)
    sx, sy = 1090, 250; p.light(sx, sy, 380, 2.1, 330, ORANGE, .5); p.glow(sx, sy, 74, 1.0, ORANGE); p.glow(sx, sy, 16, 3., PALE); star(p, sx, sy, 1, 320)
    return snow(p.ink(p.shade(.014, (-1, -.7, .7, COLD), .008, COLD), backdir=np.arctan2(p.Y - sy, p.X - sx), out=(w, h)), 260, 8)


def you(w, h, eyes, fire, bow, burn):
    p = Plate(w, h, 1.5, 23); hall_of_roots(p, w, 740, 900); ground(p, 752, 10, -60, 0, .7, 4)
    r = Rig(p, 900, 838, 2.75, 1, 60); hero(r, eyes, fire, bow, True, burn); p.light(300, -300, 600, .6, 900, COLD, .4)
    return snow(p.ink(p.shade(.012, (-1, -.5, .8, COLD), .006, COLD), backdir=np.arctan2(p.Y - 330, p.X - 900), out=(w, h)), 300, 9)
@shot(1552, 852)
def heart(w, h): return you(w, h, 0, .8, .72, False)
@shot(1552, 852)
def awake(w, h): return you(w, h, 1, 1., -.06, True)


@shot(1552, 852)
def climb(w, h): # where you are, and where you have to go
    p = Plate(w, h, 1.5, 24); X = 1090
    for x, s_, f in ((110, .42, .72), (420, .30, .82), (700, .36, .8), (1480, .46, .74)): tree(p, x, 790 - 560 * s_, 790, 150 * s_, -500, f, 1.1, .5, int(x) + 5, 3, 7, 5)
    ground(p, 800, 9, -60, .3, .6, 5)
    tree(p, X, 190, 818, 270, 0, .03, 1.1, .75, 21, 5, 15, 11, 1.2); ground(p, 826, 12, 170, 0, .8, 6)
    x, y = X, 120
    flame(p, x, y + 44, .36, 100)
    for i in range(7): bx = (i / 6 - .5) * 86; p.limb([(x, y - 76), (x + bx * .8, y - 48), (x + bx, y + 6), (x + bx * .86, y + 52)], [4, 5, 5, 4], 130, .3)
    for yy in (y - 30, y + 48): p.limb([(x - 42, yy), (x, yy + 8), (x + 42, yy)], [5, 6, 5], 140, .3)
    k = Rig(p, X + 176, 178, .25, -1, 150, lean=.1); g = p.shape([(X + 118, 262), (X + 132, 190), (X + 176, 164), (X + 222, 196), (X + 250, 262)], 120, 34, 30, .6); p.coat(g, lambda x, y: 1.4, lambda x, y: 22, a=.6, rag=.8); beakhead(k, True)
    r = Rig(p, 250, 840, .72, 1, 240); hero(r, 1, 1.)
    p.light(x, y, 150, 3.2, 240, ORANGE, .6); p.glow(x, y, 120, .95, ORANGE); p.glow(x, y, 30, 1.6, PALE); p.light(-200, -300, 600, .42, 1200, COLD, .4)
    return snow(p.ink(p.shade(.016, (-1, -.5, .5, COLD), .016, COLD), backdir=np.arctan2(p.Y - y, p.X - x) + 1.57, out=(w, h)), 420, 10)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n, (f, w, h) in SHOTS.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        t = time.time(); f(w, h).save(os.path.join(OUT, n + '.webp'), quality=88, method=6); print(n, round(time.time() - t, 1), 's', os.path.getsize(os.path.join(OUT, n + '.webp')) // 1024, 'KB', flush=True)
