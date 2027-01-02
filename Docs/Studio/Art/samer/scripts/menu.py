# THE FIRST PICTURE. He stands on the skull of the bird the fire was taken from; far off somebody keeps it.   python3 menu.py -> menu/layers, menu/Temp-MenuBG.png
# every layer is 680x380: twenty dots more on each side and ten above and below, so that it can move. Coordinates are those of the 640x360 picture
from PIL import ImageFont
import os, sys, json; sys.dont_write_bytecode = True
from dots import *
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'menu'); LAY = f'{OUT}/layers'; os.makedirs(LAY, exist_ok=True); OX, OY = 20, 10
PAL = ('0e151b 151f26 1d2a31 283941 364a50 485f60 5f7670 7a8d7f '           # 0-7 the cold sky, from above down
       '212e36 2c3d46 3a4e55 4a6063 '                                      # 8-11 what stands far off
       '070a0e 0d1218 151c23 1f2930 2c383e 3d4a4c 55605c '                 # 12-18 near: black, ash, bone in the dark
       '4a2c26 7c4426 b8632e e8943c ffc95e fff2c4 c8401c 7c2018 '          # 19-26 fire, and what it lights
       'f6ebc8 cfae80 8a5a50 2a3a5c 1a2138 46618a 7ea0b8 8a5c46 d8e6e0 445961 52686a').split()      # 27-29 his mask 30-33 the cloak 34 leg 35 blade 36 37 feet of the far towers, drowning
class L(Dots):
    def __init__(s, w=680, h=380): super().__init__(w, h, PAL, None, False); s.yy, s.xx = s.yy - OY, s.xx - OX
    def mask(s, f): im = Image.new('1', (s.w, s.h)); f(ImageDraw.Draw(im), lambda p: [(float(x) + OX, float(y) + OY) for x, y in p]); return np.asarray(im).copy()
    def O(s, x, y, rx, ry): return ((s.xx + .5 - x) / rx) ** 2 + ((s.yy + .5 - y) / ry) ** 2 <= 1
def mist(s, y, c, seed, n=7, rise=8, clip=None):         # flat tongues of fog with round ends
    r = np.random.default_rng(seed); m = s.yy >= y
    for i in range(n): x, l, h = r.uniform(-20, 660), r.uniform(70, 240), int(r.integers(1, 3)) * 4; [m.__ior__(s.mask(lambda d, X, k=k: d.rounded_rectangle([*X([(x - l / 2 + k * 3, y - k)])[0], *X([(x + l / 2 - k * 3, y + 9)])[0]], radius=3, fill=1))) for k in range(4, h + 1, 4)]
    return s.put(m, c, clip)
def sky():
    s = L(); s.a[:] = 0; x = s.xx
    def band(y, c, lumps):
        e = np.full(s.xx.shape[1], float(y)); X = s.xx[0]; [e.__isub__(h * np.sqrt(np.clip(1 - ((X - cx) / w_) ** 2, 0, 1))) for cx, w_, h in lumps]; s.put(s.yy >= np.round(e)[None], c)
    band(34, 1, ((90, 190, 16), (420, 170, 20), (640, 120, 14))); band(84, 2, ((20, 120, 14), (250, 150, 18), (540, 170, 34))); band(128, 3, ((140, 170, 14), (380, 110, 12), (560, 150, 40))); band(166, 4, ((60, 150, 12), (300, 130, 10), (540, 140, 44))); band(200, 5, ((170, 180, 14), (530, 150, 38))); band(226, 6, ((60, 110, 8), (360, 110, 8), (540, 130, 24))); band(246, 7, ((540, 130, 14), (250, 120, 6)))
    for cx, y, l, h, c in ((150, 62, 170, 5, 0), (420, 104, 130, 4, 1), (610, 120, 110, 5, 2), (70, 140, 150, 5, 2), (330, 158, 120, 4, 3), (630, 168, 120, 4, 4), (200, 196, 130, 4, 4), (430, 196, 90, 4, 4)):       # long shelves of cloud
        for i in range(h): s.put((s.yy == y - i) & (np.abs(x - cx) < l / 2 * (1 - .8 * (i / h) ** 1.6)), c)
    
    s.clean(12); return s
def drown(s, t, c, y, seed):                              # below y a tower is one step nearer to the colour of the mist. The line is lying tongues, never straight
    r = np.random.default_rng(seed); k = np.repeat(r.integers(-2, 4, 200), 9)[:s.xx.shape[1]]; s.put(t & (s.yy >= y + k[None] * 2 + (s.xx // 5 % 2)), {10: 36}.get(c, c))
def bank(s, x, w_, y, c):                                # mist heaped up against the foot of what stands in it
    for k, (dx, f, up) in enumerate(((0, 1., 6), (-.16, .62, 10), (.14, .46, 14), (-.05, .26, 18))): a, l = x + dx * w_, w_ * f; s.put(s.mask(lambda d, X: d.rounded_rectangle([*X([(a - l / 2, y - up)])[0], *X([(a + l / 2, y + 6)])[0]], radius=3, fill=1)), c)
def far():                                               # what is left of the world: dead towers on a dead tree line, and the mist has no floor
    s = L(); r = np.random.default_rng(3); ridge = [(-20, 236), (30, 226), (80, 232), (140, 220), (200, 230), (260, 238), (330, 234), (390, 240), (450, 232), (500, 222), (545, 214), (590, 222), (660, 230), (660, 400), (-20, 400)]; s.poly(ridge, 11)
    def spire(x, w_, top, c=10):
        y = 250; k = w_
        while y > top: h = int(r.integers(14, 24)); k2 = k * r.uniform(.72, .92); s.poly([(x - k / 2, y), (x - k2 / 2 - 1, y - h), (x + k2 / 2 + 1, y - h), (x + k / 2, y)], c); s.line([(x - k / 2 - 2, y - h), (x + k / 2 + 2, y - h)], c, 2); y -= h; k = k2; x += r.uniform(-1, 1)
        s.poly([(x - k / 2, y), (x, y - w_ * .9), (x + k / 2, y)], c)
    for q in ((44, 20, 172), (72, 13, 196), (18, 12, 204), (410, 12, 208), (436, 17, 186), (604, 20, 180), (632, 13, 204)): spire(*q)
    for x, y in ((40, 198), (46, 214), (74, 212), (437, 206), (601, 204), (608, 218)): s.put((np.abs(s.xx - x) < 1) & (np.abs(s.yy - y) < 2), 20)
    t = s.a == 10
    for c_, l, top in ((48, 92, 224), (424, 84, 226), (614, 80, 222)):          # every group has its own hill, one step from the mist, and goes down into it
        h = s.M(sp([(c_ - l, 262), (c_ - l * .62, 243), (c_ - l * .4, 238), (c_ - l * .24, top + 5), (c_ - l * .05, top + 1), (c_ + l * .1, top), (c_ + l * .27, top + 6), (c_ + l * .42, top + 8), (c_ + l * .66, 244), (c_ + l, 262)], 3)) & ~t; s.put(h, 37); s.put(h & ~s.move(h, 0, 2), 11)
    drown(s, t, 10, 212, 3); drown(s, t, 11, 219, 4); drown(s, t, 37, 227, 5)
    mist(s, 249, 6, 5, 8, 8)
    for x, w_ in ((20, 84), (74, 60), (396, 74), (462, 84), (588, 70), (646, 70)): bank(s, x, w_, 252, 6)
    mist(s, 256, 5, 9, 7, 8); s.clean(4); return s
def king(i):                                             # the same light as in the game, nearer: a needle, and on its point all the fire there is
    s = L(); c = 530; lx, ly = 530, 88; d = np.abs(s.xx + .5 - c)
    def leg(y0, y1, w0, w1, col=9): s.put((s.yy >= y0) & (s.yy < y1) & (d < w0 + (w1 - w0) * (s.yy - y0) / (y1 - y0)), col)
    leg(97, 104, 1.1, 1.6); leg(104, 108, 4.6, 3.4); leg(108, 140, 2, 3); leg(140, 145, 6.6, 5); leg(145, 186, 3.4, 5); leg(186, 192, 11, 9); leg(192, 262, 6, 11)
    for sx, t in ((-1, 166), (1, 176)): s.put((np.abs(s.xx + .5 - c - sx * 13) < 1.1) & (s.yy >= t) & (s.yy < 206), 9); s.poly([(c + sx * 13 - 3, 206), (c + sx * 13 + 3, 206), (c + sx * 6, 222), (c + sx * 4, 214)], 9); s.put((np.abs(s.xx + .5 - c - sx * 13) < 2.1) & (s.yy >= t + 9) & (s.yy < t + 12), 9)
    b = s.a == 9; s.put(b & (s.xx < c - 1) & ~s.move(b, 1, 0), 10); s.put(b & (s.yy < 128) & (s.xx >= c), 19); s.put(b & (s.yy < 112), 20); s.put(b & (s.yy < 101), 21); [s.put((d < 1) & (np.abs(s.yy - y) < 2), 22) for y in (152, 170, 200)]; [s.put((np.abs(s.xx - c - a) < 1) & (np.abs(s.yy - y) < 2), 21) for a, y in ((-4, 214), (4, 226))]
    t = (s.a == 9) | (s.a == 10); rock = s.M(sp([(c - 74, 262), (c - 52, 246), (c - 36, 241), (c - 24, 230), (c - 13, 227), (c - 8, 216), (c + 8, 215), (c + 14, 224), (c + 27, 229), (c + 40, 240), (c + 62, 247), (c + 80, 262)], 3)) & (s.a < 0); s.put(rock, 10); t |= rock; drown(s, t & (s.yy > 214), 10, 219, 6); drown(s, t, 11, 227, 7); drown(s, t, 37, 236, 8); s.a[s.yy > 254] = -1          # it stands on a crag, and the crag drowns in the mist
    for x_, w_, y_ in ((c - 40, 96, 252), (c + 36, 110, 253), (c - 6, 70, 249)): bank(s, x_, w_, y_, 6)
    h, lean = ((17, 0), (20, 1), (18, -1))[i]; q = lambda w_, t, b_: s.M(sp([(lx - w_, b_ - 6), (lx - w_ * .6, (t + b_) / 2 - 1), (lx + lean, t), (lx + w_ * .66, (t + b_) / 2), (lx + w_, b_ - 6), (lx + w_ * .5, b_), (lx - w_ * .5, b_)], 8, True))
    s.put(q(9, ly + 8 - h - 4, ly + 9), 25); s.put(q(7.2, ly + 9 - h, ly + 8), 21); s.put(q(5.6, ly + 12 - h, ly + 7), 22); s.put(q(4.2, ly + 15 - h, ly + 6), 23); s.put(q(2.7, ly + 18 - h, ly + 5), 24)
    for a, b_ in ((-1, 0), (1, 0)): s.put((s.yy == ly + 1) & (a * (s.xx - lx) > 10) & (a * (s.xx - lx) < 15 + (i * 2) % 3), 22)
    s.put((np.abs(s.xx - lx) < 1) & (s.yy > ly - 20 - (i == 1) * 2) & (s.yy < ly - 15), 22); return s
def mid():                                               # its ribs. It was so big that the snow of ash has never covered it
    s = L(); ribs = ((400, 322, 276, 30, 7, .80), (436, 322, 246, 46, 9, 1.), (480, 322, 222, 60, 11, .92), (530, 322, 226, 62, 11, .30), (580, 322, 220, 62, 11, 1.), (628, 322, 238, 58, 10, .9))
    for x, b, top, l, w_, cut in ribs:                   # out of the ash, over, and down again to a point; one broke long ago
        h = b - top; p = along(sp([(x + 2, b + 8), (x - l * .16, b - h * .36), (x - l * .05, b - h * .74), (x + l * .24, top + 2), (x + l * .58, top + h * .03), (x + l * .88, top + h * .22), (x + l * 1.0, top + h * .44)], 12)); n = int(len(p) * cut); t = np.linspace(0, cut, 9); m = s.stroke(p[:n], [max(1., w_ * (1.05 - .25 * k) * max(0, 1 - k) ** .55) for k in t], 15); s.put(m & ~s.move(m, -2, -2), 14); s.put(m & ~s.move(m, 1, 2), 16); s.put(m & ~s.move(m, 0, 1) & (s.yy < top + 20), 17)
        if cut < .6: f = s.stroke(sp([(x + 30, 312), (x + 44, 304), (x + 56, 308)], 8), (8, 8, 2), 15); s.put(f & ~s.move(f, 0, 2), 16)
    s.a[s.M([(518, 268), (536, 268), (536, 281), (531, 277), (528, 283), (524, 276), (518, 284)])] = -1          # where it broke
    for x in range(384, 660, 23): m = s.M(sp([(x - 11, 322), (x - 8, 308), (x - 1, 302), (x + 5, 308), (x + 11, 322)], 6)); s.put(m, 14); s.put(m & ~s.move(m, 1, 1), 15)                # the spine
    mist(s, 300, 15, 21, 6, 8); s.put((s.yy >= 318), 14); mist(s, 316, 14, 23, 6, 8)
    for x, y, h in ((394, 303, 11), (486, 302, 15), (498, 303, 12), (556, 303, 14), (604, 303, 11)):           # birds that walked towards it, and froze on the way: ash on their heads
        m = s.M(sp([(x - h * .34, y), (x - h * .40, y - h * .45), (x - h * .16, y - h * .84), (x + h * .12, y - h), (x + h * .34, y - h * .80), (x + h * .26, y - h * .4), (x + h * .3, y)], 6)) | s.M([(x + h * .2, y - h * .92), (x + h * .74, y - h * .66), (x + h * .2, y - h * .62)]); s.put(m, 13); s.put(m & ~s.move(m, 0, 1) & (s.yy < y - h * .6), 18); s.put((s.yy == y) & (np.abs(s.xx - x) < h * .55), 14)
    s.clean(2); return s
def near():                                              # the skull he stands on
    s = L(); top = [(-24, 300), (-10, 262), (14, 236), (48, 220), (92, 213), (140, 213), (182, 222), (216, 238), (246, 262), (272, 290), (296, 322), (304, 346)]; sk = s.M(sp(top, 10) + sp([(304, 346), (288, 338), (262, 322), (226, 314), (190, 318), (150, 330), (100, 342), (40, 352), (-24, 360)], 8)); s.put(sk, 15)
    under = s.M(sp([(-24, 352), (60, 340), (140, 330), (200, 322), (250, 330), (286, 352)], 8) + [(250, 400), (-24, 400)]); s.put(under & ~sk, 12)
    s.put(sk & (s.yy > np.interp(s.xx, [-20, 60, 140, 220, 300], [300, 286, 282, 292, 340])), 14); s.put(sk & (s.yy > np.interp(s.xx, [-20, 60, 150, 220, 300], [330, 322, 312, 306, 344])), 13)
    edge = lambda n: sk & ~s.move(sk, 0, n); s.put(edge(8), 16); s.put(edge(4), 17); s.put(edge(2), 18)
    eye = s.M(sp([(66, 262), (92, 250), (122, 254), (138, 272), (128, 294), (98, 302), (70, 290)], 8, True)); s.put(s.move(eye, 0, 3) | s.move(eye, 3, 1), 16, sk); s.put(eye, 12); s.put(eye & s.M(sp([(80, 272), (104, 262), (126, 274), (116, 294), (90, 296)], 8, True)), 12)
    nos = s.M(sp([(196, 262), (222, 268), (236, 282), (212, 278)], 6, True)); s.put(s.move(nos, 0, 2), 16, sk); s.put(nos, 12)
    for p, w_ in (([(140, 214), (146, 230), (138, 242), (150, 258), (146, 270)], 2), ([(138, 242), (126, 248)], 1), ([(30, 230), (40, 250), (32, 270), (44, 292)], 2), ([(40, 250), (54, 256)], 1), ([(176, 300), (200, 292), (240, 306), (286, 336)], 1), ([(176, 220), (186, 236), (182, 248)], 1)): s.line(p, 12, w_, sk); s.line([(a + w_, b) for a, b in p], 16, 1, sk & (s.a != 12))
    # ash lies in the hollows, and the ground before it
    for x0, x1, y in ((-20, 30, 246), (196, 240, 256)): pass
    g = s.yy >= np.round(346 + 5 * np.sin(s.xx / 61. + 1) + 3 * np.sin(s.xx / 23.)); s.put(g, 13); s.put(g & ~s.move(g, 0, 1), 15); s.put(g & ~s.move(g, 0, 6), 14, g & (s.a == 13))
    # planes: the brow over the eye, the bone of the cheek, the horn of the beak lies on it like a sheath
    for p, c in (([(50, 262), (66, 248), (94, 240), (126, 243), (146, 258)], 16), ([(60, 308), (100, 314), (146, 302), (180, 286)], 15), ([(206, 236), (196, 254), (204, 274), (232, 292), (270, 312)], 16)): q = s.S(sp(p, 10), 2.) & sk & (s.a != 12); s.put(q, c); s.put(s.move(q, 0, 2) & sk & ~q & (s.a > 12) & (s.a < 17), 13)
    for x0, y0 in ((8, 244), (26, 234), (66, 220)): k = s.M([(x0 - 7, y0 + 3), (x0 - 12, y0 - 20), (x0 - 3, y0 - 9), (x0 + 6, y0 - 1)]) & ~sk; s.put(k, 15); s.put(k & ~s.move(k, 1, 0), 17)                # what is left of its crest
    for a, b, l in ((20, 292, 40), (4, 316, 50), (166, 244, 26), (160, 270, 20)): s.line([(a, b), (a + l, b - l * .12)], 13, 1, sk & (s.a > 13) & (s.a < 17))
    # his fire on the old bone: it lies along the edge and catches on what stands up, no round spot
    dep = np.full(sk.shape, 99); [dep.__setitem__(sk & ~s.move(sk, 0, n_), n_) for n_ in range(26, 0, -1)]; ax = np.abs(s.xx - 122.); rag = np.array((3, 5, 2, 4, 1, 3, 5))[(np.floor((s.xx + dep * 2) / 9) % 7).astype(int)]; z = sk & (s.a > 12) & (s.a < 19)
    for w_, d0, c in ((66, 7, 19), (46, 15, 19), (38, 8, 20), (27, 4, 21), (17, 2, 22)): s.put(z & (dep <= d0 * np.sqrt(np.clip(1 - (ax / w_) ** 2, 0, 1)) + (rag - 3) * (d0 > 5) * .8) & (ax < w_), c)
    q = z & (ax < 52) & (s.a == 16) & (s.yy > 236) & (s.yy < 262); s.put(q, 20); q = eye & ~s.move(eye, 0, -2) & (s.yy > 280); s.put(s.move(q, 0, 1) & sk & ~eye & (s.xx > 84) & (s.xx < 124), 19)
    s.clean(3); return s
def hero(i):                                             # small, from behind, the mask turned to the light. He leans on the blade
    s = L(); x, y = 122, 214; w_ = (0, 2, 3, 1)[i]; Q = lambda *p: [(x + a, y + b) for a, b in p]
    for a, c in ((-4, 29), (6, 34)): s.line(Q((a, -15), (a - 2, -8), (a + 1, -1)), c, 2); s.line(Q((a - 2, -1), (a + 6, -1)), c, 1); s.line(Q((a + 1, -2), (a + 4, -2)), c)
    s.line(Q((18, -29), (31, -1)), 12, 3); s.line(Q((18, -29), (31, -1)), 35); s.line(Q((14, -25), (22, -29)), 29, 2)
    # the cloak: a bent back, rags, and the wind that comes from the tower
    c = s.M(Q((8, -46), (14, -38), (13, -26), (15, -14), (10, -18), (7, -9), (2, -17), (-3, -7), (-7, -16), (-14, -6 - w_ / 2), (-17, -15), (-27 - w_, -7 - w_), (-27, -15), (-42 - w_, -13 - w_), (-33, -20), (-47 - w_, -22 + w_)) + sp(Q((-47 - w_, -23 + w_), (-32, -25), (-22, -32), (-17, -42), (-9, -50), (2, -50)), 8)); s.put(c, 31)
    s.put(c & s.M(Q((-9, -51), (-2, -50), (-6, -40), (-13, -28), (-22, -18), (-30, -12), (-48 - w_, -20), (-32, -26), (-20, -34))), 30); e = c & ~s.move(c, 1, 1); s.put(e, 32); s.put(e & (s.yy > y - 32) & (s.xx < x - 14), 33)
    for p in (Q((1, -44), (-6, -28), (-16, -15)), Q((6, -42), (1, -27), (-5, -13)), Q((10, -38), (8, -26), (6, -14))): s.line(sp(p, 6), 12, 1, c)
    s.line(sp(Q((-3, -42), (-14, -26), (-26, -17)), 6), 31, 1, c); col = s.M(sp(Q((-8, -47), (-3, -53), (6, -51), (13, -44), (8, -40), (0, -42)), 6, True)); s.put(col, 31); s.put(col & ~s.move(col, 1, 1), 32); arm = s.stroke(sp(Q((7, -38), (12, -31), (17, -27)), 6), (6, 4), 31); s.put(arm & ~s.move(arm, 0, 1), 30)
    e = (c | col) & ~s.move(c | col, 1, 1); s.put(e & (s.yy < y - 36) & (s.xx < x + 2), 21); s.put(e & (s.yy < y - 45) & (s.xx < x), 22); s.put((c | col) & s.move(e, 1, 1) & (s.yy < y - 42) & ~e, 19); s.put(s.O(x + 10.5, y - 34, 1.6, 2.2), 21); s.put((s.xx == x + 10) & (np.abs(s.yy - y + 34) < 1), 23)
    # the mask, and the fire where he has no feathers
    F = (((-24, -79), (-13, -92), (-2, -80)), ((-27, -76), (-16, -90), (-4, -84)), ((-25, -81), (-11, -87), (-1, -78)), ((-28, -78), (-14, -94), (-5, -82)))[i]; b0 = A((x + 1, y - 57.))
    def fl(k_, co):
        g = lambda a, b: tuple(b0 + (A((x + a, y + b)) - b0) * k_); s.put(s.M(sp([(x - 3, y - 50), g(-9, -60), g(-15, -68)], 5) + [g(*F[0]), g(-13, -72), g(*F[1]), g(-5, -72), g(*F[2]), g(3, -68), (x + 7, y - 60), (x + 2, y - 53)]), co)
    fl(1.1, 26); fl(1., 25); fl(.82, 21); fl(.64, 22); fl(.46, 23); fl(.28, 24)
    k = s.M(sp(Q((-3, -49), (-3, -56), (3, -61), (13, -61), (24, -57), (33, -50), (37, -42)), 8) + sp(Q((37, -42), (32, -46), (25, -49), (16, -48), (8, -46), (1, -45)), 8)); s.put((s.move(k, 0, 1) | s.move(k, 1, 0)) & ~k, 12); s.put(k, 27); s.put(k & (s.yy > np.interp(s.xx, [x - 3, x + 8, x + 20, x + 37], [y - 51, y - 51, y - 52, y - 45])), 28); s.put(k & ~s.move(k, 0, -1), 29); s.put(k & (s.xx < x - 1), 23)
    o = s.M(Q((5, -57), (12, -57), (16, -53), (12, -51), (7, -51), (4, -54))); s.put(o, 12); s.put((np.abs(s.xx - x - 11) < 1) & (s.yy == y - 54), 23); s.line(Q((22, -54), (26, -52)), 29, 1)
    for a, b in (((-31, -84), (-18, -99)), ((-34, -88), (-21, -104)), ((-38, -91), (-13, -97)), ((-29, -82), (-24, -108)))[i]: s.put((np.abs(s.xx - x - a) < 1) & (np.abs(s.yy - y - b) < 1), 22)
    return s
def ash(k):                                              # runs on downwards and sideways
    w_, h, n = ((320, 180, 14), (320, 180, 9), (320, 180, 4))[k]; s = Dots(w_, h, PAL, None, False); r = np.random.default_rng(40 + k)
    for i in range(n):
        x, y = int(r.integers(6, w_ - 8)), int(r.integers(6, h - 8)); c = (4, 5, 18)[k]
        for a, b in (((0, 0), (1, 0)), ((0, 0), (1, 0), (1, 1), (2, 1)), ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (4, 2)))[k]: s.a[y + b, x + a] = c
    return s
ORDER = [('sky', 0), ('far', .02), ('king_light', .03), ('mid', .06), ('near', .12), ('hero', .12)]
def build():
    im = dict(sky=[sky()], far=[far()], king_light=[king(i) for i in range(3)], mid=[mid()], near=[near()], hero=[hero(i) for i in range(4)]); im = {k: [p.image() for p in v] for k, v in im.items()}; return im
def put(im, t=0, ashes=True):
    o = Image.new('RGBA', (640, 360), (0, 0, 0, 255))
    for k, _ in ORDER:
        o.alpha_composite(im[k][t % len(im[k])].crop((OX, OY, OX + 640, OY + 360)))
        if k in ('far', 'mid', 'hero') and ashes: n = ('far', 'mid', 'hero').index(k); a = ash(n).image(); q = Image.new('RGBA', (960, 720)); [q.paste(a, (x, y)) for x in (0, 320, 640) for y in (0, 180, 360, 540)]; f = [(0, 0), (40, 30), (90, 60)][n]; d_ = t * (2, 4, 7)[n]; o.alpha_composite(q.crop((f[0] + d_ // 2, 180 + f[1] - d_, f[0] + d_ // 2 + 640, 540 + f[1] - d_)))
    return o.convert('RGB')
# ---- the mock-up: the game's own letters, at the places of ui_sheet.png
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 5)); PX = f'{ROOT}/Assets/Resources/Pixel/'
def great():                                             # DotsGreat: the sheet lies in the font file as hex, one byte a dot
    import re; t = open(PX + 'DotsGreat.asset', encoding='utf-8-sig', errors='replace').read().replace('\r', ''); h = re.search(r'_typelessdata: ([0-9a-f]+)', t).group(1)[:512 * 512 * 2]; a = np.frombuffer(bytes.fromhex(h), 'u1').reshape(512, 512)[::-1]
    G = {int(m[1]): tuple(float(v) for v in m.groups()[1:]) for m in re.finditer(r'- m_Index: (\d+)\s+m_Metrics:\s+m_Width: ([\d.]+)\s+m_Height: ([\d.]+)\s+m_HorizontalBearingX: ([-\d.]+)\s+m_HorizontalBearingY: ([-\d.]+)\s+m_HorizontalAdvance: ([\d.]+)\s+m_GlyphRect:\s+m_X: (\d+)\s+m_Y: (\d+)', t)}
    C = {chr(int(m[1])): int(m[2]) for m in re.finditer(r'm_Unicode: (\d+)\s+m_GlyphIndex: (\d+)', t)}; return a, G, C
def title(o, text, cx, base):
    a, G, C = great(); g = [G[C[c]] for c in text]; x = cx - sum(q[4] for q in g) / 2; m = np.zeros((360, 640), bool)
    for w_, h_, bx, by, ad, gx, gy in g: w_, h_ = int(w_), int(h_); gx, gy = int(gx), int(gy); c = a[512 - gy - h_:512 - gy, gx:gx + w_] > 127; X, Y = round(x + bx), round(base - by); m[Y:Y + h_, X:X + w_] |= c; x += ad
    return m
def words(o, text, cx, cy):
    sh = Image.open(PX + 'Letters.png').convert('RGBA'); al, wd = open(PX + 'Letters.txt', encoding='utf-8-sig').read().splitlines()[:2]; wd = [int(v) for v in wd.split()]; cw = sh.width // len(al); L_ = [(al.index(c), wd[al.index(c)]) if c in al else (None, 6) for c in text]; x = cx - sum(w_ + 1 for _, w_ in L_) // 2
    for k, w_ in L_: k is not None and o.alpha_composite(sh.crop((k * cw, 0, k * cw + w_ + 2, 20)), (x - 1, cy - 10)); x += w_ + 1
def mock(im):
    o = im.convert('RGBA'); m = title(o, 'ASHENLUM', 320, 86); a = np.asarray(o).copy(); sh = np.zeros_like(m)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (0, 2)): sh |= np.roll(m, (dy, dx), (0, 1))
    a[sh] = (*hx(PAL[12]), 255); a[m] = (255, 255, 255, 255); o = Image.fromarray(a)
    for t, y in (('CONTINUE', 161), ('NEW GAME', 194), ('SAVES', 228), ('OPTIONS', 261), ('QUIT', 297)): words(o, t, 320, y)
    return o.convert('RGB')
if __name__ == '__main__':
    im = build()
    for k, v in im.items(): [p.save(f'{LAY}/{k}{"" if len(v) == 1 else f"_{i}"}.png', optimize=True) for i, p in enumerate(v)]
    for k in range(3): ash(k).image().save(f'{LAY}/ash_{k}.png', optimize=True)
    F = ImageFont.load_default(22); p = put(im); m = mock(p); p.resize((1920, 1080), 0).save(f'{OUT}/Temp-MenuBG.png', optimize=True); m.resize((1920, 1080), 0).save(f'{OUT}/menu_mockup.png', optimize=True); p.save('/tmp/s/menu.png'); m.save('/tmp/s/mock.png')
    how = dict(sky='stands', far='', king_light='3 pictures, .45 s each. The middle of the fire is at (530, 88) of the 640x360 picture', mid='', near='', hero='4 pictures, .14 s each. His feet are at (122, 214)')
    json.dump(dict(picture=[640, 360], scale=3, layer=[680, 380], at=[-OX, -OY], note='dots, y down from the upper left corner. move: how many dots the layer goes for each dot of the nearest one. Never more than 20 sideways, 10 up or down',
        layers=[dict(name=k, files=[f'{k}.png'] if len(im[k]) == 1 else [f'{k}_{i}.png' for i in range(len(im[k]))], order=o * 10, move=v, seconds={'king_light': .45, 'hero': .14}.get(k, 0), note=how[k]) for o, (k, v) in enumerate((('sky', 0), ('far', .15), ('king_light', .2), ('mid', .5), ('near', 1), ('hero', 1)))],
        ash=[dict(file=f'ash_{k}.png', size=[320, 180], tiled=True, order=(15, 35, 55)[k], fall_dots_per_second=(5, 10, 18)[k], drift_dots_per_second=(-2, -5, -9)[k]) for k in range(3)], calm=dict(title=[200, 50, 440, 100], buttons=[260, 145, 380, 312])), open(f'{LAY}/layers.json', 'w'), indent=1)
    old = Image.open('/root/ash/Temp/town/ui_sheet.png').convert('RGB').crop((0, 0, 960, 540)); o = Image.new('RGB', (1940, 970), (10, 10, 14)); d = ImageDraw.Draw(o)
    for x, (n, q) in enumerate((('before', old), ('after', m.resize((960, 540), Image.LANCZOS)))): o.paste(q, (x * 980, 34)); d.text((x * 980 + 6, 4), n, fill=(230, 225, 200), font=F); o.paste(q.resize((568, 320), Image.LANCZOS), (x * 980, 620)); o.paste(q.resize((284, 160), Image.LANCZOS), (x * 980 + 600, 620)); d.text((x * 980 + 6, 590), 'phone size, and half of it', fill=(230, 225, 200), font=F)
    o.save(f'{OUT}/menu_before_after.png', optimize=True)
