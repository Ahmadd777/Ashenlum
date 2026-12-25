# The hearth: two wings of stone round a bowl of old ash. Somebody carved them to keep the wind off a fire.
# Cold it is only stone. Lit, the fire runs from the bowl up the quills. The flame itself is a picture of its own that moves (HearthFire.cs).
#   py -3 hearth.py outfolder        ten pictures of 1000 x 1000, 75 dots a unit, the ground at 814: the places of the old ones, so prefab and clip stay
import sys, os
from props import *
W, H, GROUND = 660, 500, 484                             # the drawing, and where it stands in it

def quill(t, a, b, c, w, z, broken=0., side=1):          # one stone feather: from a over b to c. Its spine is where the fire will run
    q = spline(np.array([a, b, c], 'f4'), 14); n = len(q); u = np.linspace(0, 1, n); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6; nx = np.stack([-d[:, 1], d[:, 0]], 1)
    k = w * np.interp(u, [0, .15, .55, .85, 1], [.62, .86, 1., .72, .06]); end = n if not broken else int(n * (1 - broken)); L, R = q + nx * k[:, None], q - nx * k[:, None] * .82; r = t.r; poly = [*L[:end:2]]
    if broken: e = q[end - 1]; poly += [L[end - 1], e + (L[end - 1] - e) * .4 + d[end - 1] * r.uniform(4, 13), e + d[end - 1] * r.uniform(-9, -3), e + (R[end - 1] - e) * .5 + d[end - 1] * r.uniform(2, 11), R[end - 1]]
    poly += [*R[:end:2][::-1]]; t.blob([tuple(p) for p in poly], 13, 9, 'stone', z=z, smooth=False); s = [tuple(p) for p in q[1:max(4, end - 2)]]; t.cut(s[::3] + [s[-1]], 2.2, 6, .85, (.8, 0))
    for i in range(3, end - 3, 3):                       # the barbs, carved, worn away in places
        for sgn, o in ((1, k[i]), (-1, k[i] * .82)):
            if r.random() < .72: p = q[i]; e = p + nx[i] * sgn * o * .86 + d[i] * o * .75; t.cut([tuple(p + nx[i] * sgn * 3), tuple(e)], 1., 2.6, .45, (.6, 0))
    return s

def build():
    t = T(W, H, 12, 2); r = t.r; cx = W / 2; g = GROUND; lines = []
    for x, w, h in ((40, 46, 26), (118, 70, 40), (212, 60, 34), (330, 120, 30), (452, 66, 38), (548, 74, 42), (622, 40, 22)): t.blob([(x - w, g + 8), (x - w * .8, g - h * .55), (x - w * .3, g - h), (x + w * .35, g - h * .9), (x + w * .85, g - h * .4), (x + w, g + 8)], 20, 16, 'stone', z=0, smooth=False)
    # Base, the way it bends, the tip. The last ones stand behind, so they are drawn first. The two sides are not the same: one wing has lost more.
    left = [((250, 440), (222, 250), (262, 46), 25, 0.), ((236, 446), (178, 278), (196, 92), 25, 0.), ((222, 452), (140, 312), (134, 150), 24, .22), ((206, 458), (108, 350), (84, 214), 23, 0.), ((190, 464), (92, 392), (46, 286), 21, .0), ((176, 470), (92, 430), (26, 362), 18, .16)]
    right = [((410, 440), (440, 262), (402, 78), 25, .30), ((424, 446), (486, 284), (470, 104), 25, 0.), ((438, 452), (522, 318), (532, 160), 24, 0.), ((454, 458), (552, 352), (580, 226), 23, .34), ((470, 464), (568, 394), (616, 300), 21, 0.), ((484, 470), (570, 432), (634, 372), 18, 0.)]
    for i in range(6):
        for s_, side in ((left, -1), (right, 1)): a, b, c, w, br = s_[i]; lines.append((i, quill(t, a, b, c, w, 6 + i * 7, br, side)))
    for x, y, w, h in ((206, 462, 40, 34), (456, 462, 42, 34)): t.blob([(x - w, y + 20), (x - w * .9, y - h * .5), (x - w * .2, y - h), (x + w * .7, y - h * .8), (x + w, y + 20)], 22, 18, 'stone', z=44, smooth=False)      # the shoulders the feathers grow from
    bowl = [(212, 396), (238, 388), (262, 394), (300, 398), (356, 398), (398, 392), (424, 386), (448, 396), (440, 428), (416, 462), (388, 482), (272, 482), (244, 462), (220, 428)]; t.blob(bowl, 40, 46, 'stone', z=50, smooth=False)
    for p in ([(262, 396), (270, 424), (258, 452), (268, 480)], [(392, 396), (384, 430), (398, 458)], [(330, 402), (324, 428), (336, 446), (330, 474)]): t.cut(p, 1.8, 9, .9, (.8, 0)); lines.append((-1, p[::-1]))
    t.cut([(222, 412), (290, 420), (370, 420), (440, 410)], 2.2, 5, .6)
    for x, y, w, h in ((96, 488, 26, 20), (150, 490, 17, 14), (520, 488, 22, 18), (580, 490, 30, 20), (300, 491, 14, 10), (372, 491, 18, 12)): t.blob([(x - w, y), (x - w * .5, y - h), (x + w * .3, y - h * .9), (x + w, y)], 9, 8, 'stone', z=60, smooth=False)
    t.faces(34, .12, 2, .12, .5); return t, lines

def picture(p):                                          # p: how far the fire has come, 0 cold, 1 lit
    t, lines = build()
    def after(P):
        rr = rng(3)                                       # what is left of the last fire: ash, and the ends of burnt sticks
        P.stroke([(228 * 2, 398 * 2), (290 * 2, 386 * 2), (372 * 2, 385 * 2), (434 * 2, 396 * 2)], 30, .50, .9, 'stone', dry=.3, ends=(.2, .2))
        for i in range(13): x = rr.uniform(262, 400); a = rr.normal(0, .8); l = rr.uniform(18, 42); P.stroke([(x * 2, 394 * 2), ((x + np.sin(a) * l) * 2, (394 - np.cos(a) * l * .62) * 2)], rr.uniform(6, 12), rr.uniform(.05, .16), 1., 'rust', dry=.2, ends=(.8, .3))
        rim(P, .34)
        if p <= 0: return
        for i, q in lines:                                # the fire climbs: the near quills first, each from its foot to its tip
            far_ = np.clip(p * 1.7 - (0 if i < 0 else .12 + .06 * (5 - i)), 0, 1)
            if far_ <= .04: continue
            n = max(3, int(len(q) * far_)); s_ = [(x * 2, y * 2) for x, y in q[:n]]; s_ = s_ if len(s_) < 6 else s_[::2] + [s_[-1]]; P.stroke(s_, 11, .40, .55, 'fire', dry=.3, ends=(.6, 0)); P.stroke(s_, 5.5, .66, 1., 'fire', dry=.1, ends=(.8, 0))
        P.warm(cx_ * 2, 392 * 2, 330, .62 * p, 0.); P.warm(cx_ * 2, 380 * 2, 620, .22 * p, 0.)
        P.stroke([(240 * 2, 396 * 2), (300 * 2, 389 * 2), (364 * 2, 389 * 2), (424 * 2, 395 * 2)], 16 * p, .62, .9 * p, 'fire', dry=.5, ends=(.1, .1))
    cx_ = W / 2; a = np.array(t.end(.66, amb=.10, after=after, tear=.6), 'f4'); a = np.dstack([np.asarray(Image.fromarray(a[..., q]).resize((W, H), Image.LANCZOS)) for q in range(4)]); a = np.clip(a, 0, 1)
    fireish = np.clip((a[..., :1] - a[..., 2:3]) * 3 - .5, 0, 1); a[..., :3] = a[..., :3] * (1 - fireish) + np.minimum(a[..., :3], a[..., 3:] * np.array([1., .34, .06], 'f4')) * fireish      # fire never pale: the light of the hearth itself makes it lighter again
    out = np.zeros((1000, 1000, 4), 'f4'); y0 = 814 - GROUND; x0 = 468 - W // 2; f = np.clip((GROUND + 5 - np.arange(H)) / 7, 0, 1)[:, None, None]; out[y0:y0 + H, x0:x0 + W] = a * f; return out
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor as Ex
    steps = [0, .08, .18, .30, .43, .56, .69, .81, .92, 1.]; pick = [int(i) for i in sys.argv[2:]] or range(10)
    with Ex(3) as ex:
        for i, a in zip(pick, ex.map(picture, [steps[i] for i in pick])): png(a, os.path.join(sys.argv[1], f'Checkpoint{i:04d}.png'))
