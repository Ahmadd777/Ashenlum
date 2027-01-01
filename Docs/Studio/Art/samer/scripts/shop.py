# THE LANTERN. A street lamp big enough to live in: iron, brass, amber glass, one wick. Night outside.   python3 shop.py -> shop/*.png, same names and sizes
import os, sys; sys.dont_write_bytecode = True
from dots import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'shop'); ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 5)); OLD = f'{ROOT}/Assets/Sprites/Pixel/World/Shop/'; os.makedirs(OUT, exist_ok=True)
SP = ('0c080a 15100f 211917 33261f 4b3728 6e4e30 9c7038 d09c4a f4cf7c '       # 0 the black of the picture .. iron .. 5-8 brass
      '5a3a26 7a4c2a 9a622e b87a36 d4963f ecb54e fbd984 fff4cc '              # 9-16 glass, from the corner to the fire
      '3a2319 7d2f33 a84a40 2f4a48 4c6e66 c9b896 e8803a c2481e').split()      # 17 things in the dark 18 19 cloth 20 21 old green glass 22 bone 23 24 fire
W_, H_ = 1024, 992; X0, TOP, FL, NX, NY, X1 = 94, 430, 640, 191, 525, 529      # the room, in dots of the whole board
FX, FY = 352, 486                                        # the wick
def parts(): return dict(g_01_00=(0, 0, 512, 512), g_02_00=(512, 0, 1024, 512), g_01_01=(0, 512, 512, 992), g_02_01=(512, 512, 1024, 992))
def openair():                                           # where the old pictures let the air through: this outline must stay
    a = np.zeros((H_, W_), int)
    for n, (x, y, x2, y2) in parts().items(): a[y:y2, x:x2] = np.asarray(Image.open(f'{OLD}{n}.png').convert('RGBA'))[..., 3]
    yy, xx = np.mgrid[:H_, :W_]; core = ((xx > NX + 7) & (xx < X1 - 7) & (yy > TOP + 7) & (yy < FL - 3)) | ((xx > X0 + 7) & (xx < X1 - 7) & (yy > NY + 7) & (yy < FL - 3)); old = a < 255; rim = ((xx > NX - 1) & (xx < X1) & (yy >= TOP) & (yy < FL)) | ((xx >= X0) & (xx < X1) & (yy >= NY) & (yy < FL)); low = yy > FL - 4; return np.where(low, old & rim | core, rim)
def ground():
    s = Dots(W_, H_, SP, 0, False); x, y = s.xx, s.yy; o = openair(); wall = ~o; P = lambda p, c, clip=None: s.put(s.M(p), c, clip)
    # the lamp from outside, so dark that one only feels it: a hood with a ring, a chain, a bowl below
    hood = s.M([(NX - 22, TOP - 2), (NX - 22, TOP - 10), (NX + 26, TOP - 44), (300, TOP - 78), (326, TOP - 102), (386, TOP - 102), (412, TOP - 78), (X1 - 26, TOP - 44), (X1 + 22, TOP - 10), (X1 + 22, TOP - 2)]); s.put(hood, 1); s.put(hood & ~s.move(hood, 0, 2), 3); s.put(hood & ~s.move(hood, 2, 0) & (x < 356), 2)
    for a, b in ((NX + 26, 300), (X1 - 26, 412), (300, 330), (412, 382)): s.line([(a, TOP - 44 if abs(a - 356) > 80 else TOP - 78), (b, TOP - 10 if 0 else TOP - 78 if abs(a - 356) > 80 else TOP - 102)], 2)
    for a in (250, 300, 356, 412, 462): s.line([(a, TOP - 14), (356 + (a - 356) * .55, TOP - 76)], 2, 2, hood)
    d = np.hypot(x - 356, y - TOP + 116); s.put((d < 17) & (d > 11), 2); s.put((d < 17) & (d > 15) & (y < TOP - 116), 3)
    for k in range(0, TOP - 132, 15): q = np.hypot((x - 356) / (.55 if (k // 15) % 2 else .22), y - (TOP - 140 - k)) ; s.put((q < 9) & (q > 5.5), 2 if k < 150 else 1)
    bowl = s.M([(X0 - 12, FL + 12), (X1 + 14, FL + 12), (X1 - 30, FL + 40), (430, FL + 62), (384, FL + 74), (328, FL + 74), (280, FL + 62), (X0 + 36, FL + 40)]); s.put(bowl, 1); s.put(bowl & ~s.move(bowl, 0, -2), 2); [s.line([(a, FL + 14), (356 + (a - 356) * .6, FL + 60)], 2, 2, bowl) for a in (150, 220, 290, 356, 420, 480)]
    k = s.M([(344, FL + 74), (368, FL + 74), (362, FL + 92), (356, FL + 100), (350, FL + 92)]); s.put(k, 2)
    porch = s.M([(X0 - 20, NY - 2), (X0 - 20, NY - 9), (X0 + 4, NY - 30), (NX - 16, NY - 44), (NX - 10, NY - 2)]); s.put(porch, 1); s.put(porch & ~s.move(porch, 0, 2), 3)
    # the frame round the room: iron outside, a brass edge where the light comes to it
    near = nd.distance_transform_edt(wall); f = wall & (near < 15); s.put(f, 2); s.put(wall & (near < 11), 3); s.put(wall & (near >= 14) & (near < 15), 1); s.put(wall & (near < 4), 5); s.put(wall & (near < 2), 6); s.put(wall & (near >= 4) & (near < 5), 1)
    fl = wall & (y >= FL - 2) & (x > X0 - 2) & (x < X1 + 2); s.put(fl & s.move(o, 0, 1), 8); s.put(fl & s.move(o, 0, 2) & ~s.move(o, 0, 1), 7); s.put(fl & (s.yy > FL + 2) & (s.yy < FL + 10), 4); s.put(fl & (s.yy > FL + 2) & (s.yy < FL + 10) & (x % 24 < 2), 1); s.put(fl & (s.yy == FL + 3), 5)          # a floor of brass plates
    for a in range(NX + 20, X1, 46): s.put((np.hypot(x - a, y - TOP + 8) < 2.4) & wall, 5); s.put((x == a - 1) & (y == TOP - 9), 7)
    for b in range(TOP + 24, FL, 44): s.put((np.hypot(x - X1 - 8, y - b) < 2.4) & wall, 5)
    # THE GLASS: leads, and every pane has one colour: how far it hangs from the fire decides
    V = [X0, 142, NX, 236, 282, 328, 376, 422, 468, X1]; U = [TOP, 474, NY, 582, FL]; r = np.random.default_rng(6); lead = np.zeros_like(o)
    for i, (a, b) in enumerate(zip(V, V[1:])):
        for j, (c, e) in enumerate(zip(U, U[1:])):
            if a < NX and c < NY: continue
            m = o & (x >= a) & (x < b + 8 * (b == X1)) & (y >= c - 6 * (c == TOP)) & (y < e); dd = np.hypot((a + b) / 2 - FX, ((c + e) / 2 - FY) * 1.15) + r.uniform(-16, 16); t = int(np.clip(15.2 - dd / 30, 10, 14)); t = max(t, 11) if c >= 582 else t
            if (i, j) in ((0, 2), (1, 2), (8, 0), (8, 1), (3, 0)):                 # clear glass: here one sees that it is night
                s.a[m] = -1; v = 20 + (i * 17 + j * 11) % 30; q = m & (np.abs((x - a) + (y - c) * .8 - v) < 2.5); s.put(q, 20); q = m & (np.abs((x - a) + (y - c) * .8 - v - 8) < 1); s.put(q, 20); continue
            s.put(m, t); z = s.M([(a + 3, c + 2), (a + 16, c + 2), (a + 3, c + 20)]) & m; s.put(z, min(15, t + 1)) if (i + j) % 2 else None; z = m & ((x - a) + (y - c) > (b - a) + (e - c) - 20); s.put(z, t - 1)
            if (i, j) in ((2, 1), (6, 3), (8, 2)): w = s.line([(a + 6, e), (a + 20, c + 26), (a + 16, c + 12), (a + 26, c)], 4, 1, m); s.line([(a + 20, c + 26), (b, c + 34)], 4, 1, m)
    for a in V[1:-1]: lead |= o & (np.abs(x - a) < 2)
    for c in U[1:-1]: lead |= o & (np.abs(y - c) < 2)
    near_f = np.hypot(x - FX, (y - FY) * 1.15); s.put(lead, 3); s.put(lead & (near_f < 120), 4); s.put(lead & (near_f < 64), 5)
    for a in V[1:-1]: [s.put(o & (np.abs(x - a) + np.abs(y - c) < 4), 5) for c in U[1:-1]]
    s.put(o & (x < X0 + 4) & (y > NY), 9); post = o & (np.abs(x - NX) < 4) & (y > NY - 2); s.put(post, 4); s.put(post & (x == NX + 3), 6)                       # the post between porch and room
    # THE WICK hangs in the hood: a brass cup, a cord, and the fire he lives by
    g = lambda rx, ry, dy=0: s.O(FX, FY + dy, rx, ry) & o
    s.put(g(44, 42, -6), 14); s.put(g(31, 31, -6), 15)
    fl_ = lambda k, c_, q=0: s.put(s.M(sp([(FX - 9 * k, FY + 6), (FX - 10 * k, FY - 7 * k), (FX - 4 * k, FY - 16 * k), (FX - 3 * k, FY - 31 * k + q), (FX + 5 * k, FY - 17 * k), (FX + 10 * k, FY - 6 * k), (FX + 9 * k, FY + 6)], 8, True)), c_); fl_(1.15, 23); fl_(.85, 13, 1); fl_(.58, 16, 2); s.put((np.abs(x - FX) < 1) & (y > FY - 3) & (y < FY + 9), 24)
    c = s.M([(FX - 30, FY + 8), (FX + 30, FY + 8), (FX + 24, FY + 17), (FX + 11, FY + 24), (FX - 11, FY + 24), (FX - 24, FY + 17)]); s.put(s.move(c, 1, 0) | s.move(c, -1, 0) | s.move(c, 0, 1), 2); s.put(c, 4); s.put(c & (y < FY + 15), 5); s.put(c & (y < FY + 10), 8); s.put(c & (y == FY + 10), 2); s.put(c & (x > FX - 23) & (x < FX - 17) & (y > FY + 11), 7)
    for q in (-27, 27): s.put(o & (np.abs(x - FX - q) < 1) & (y < FY + 8) & (y % 5 < 4), 4)
    k = s.M([(FX - 5, FY + 25), (FX + 5, FY + 25), (FX, FY + 33)]); s.put(k, 4); s.put(k & (x < FX - 1), 6)
    # what belonged to somebody. Nothing here is new
    def shelf(a, b, yy_): s.put((x >= a) & (x < b) & (y >= yy_) & (y < yy_ + 4) & o, 4); s.put((x >= a) & (x < b) & (y == yy_) & o, 7); s.put((x >= a) & (x < b) & (y == yy_ + 3) & o, 2); [s.line([(q, yy_ + 4), (q - 5, yy_ + 10)], 3, 2) for q in (a + 8, b - 4)]
    def lit(m, c, l, dark): s.put(m, c); s.put(m & ~s.move(m, 1, 0) , l); s.put(m & ~s.move(m, -2, 0), dark)
    def jar(a, b, w, h, c=17, l=6): m = s.M(sp([(a - w * .3, b - h), (a - w * .3, b - h * .8), (a - w / 2, b - h * .5), (a - w * .4, b), (a + w * .4, b), (a + w / 2, b - h * .5), (a + w * .3, b - h * .8), (a + w * .3, b - h)], 4)); lit(m, c, l, 2)
    def box(a, b, w, h, c=17, l=6): m = (x >= a) & (x < a + w) & (y >= b - h) & (y < b); lit(m, c, l, 2); s.put(m & (y == b - h), l); s.put(m & (y == b - h + 5), 2)
    def book(a, b, n): [lit((x >= a + i * 5) & (x < a + i * 5 + 4) & (y >= b - 15 - (i * 7) % 5) & (y < b), (18, 20, 17, 5)[i % 4], (19, 21, 6, 7)[i % 4], 2) for i in range(n)]
    def cage(a, b): [s.line(p, 2, 1) for p in ([(a - 7, b), (a - 7, b - 11), (a - 3, b - 18), (a + 3, b - 18), (a + 7, b - 11), (a + 7, b)], [(a - 2, b), (a - 2, b - 18)], [(a + 2, b), (a + 2, b - 18)], [(a - 7, b - 11), (a + 7, b - 11)])]; s.put((np.abs(x - a) < 9) & (y >= b - 2) & (y < b), 5)
    def mask_(a, b): m = s.M(sp([(a - 7, b - 3), (a - 7, b - 11), (a, b - 14), (a + 8, b - 10), (a + 15, b)], 5) + [(a + 3, b - 4), (a - 3, b)]); s.put(m, 22); s.put(m & (y > b - 5), 6); s.put(s.O(a - 1, b - 8, 2, 2), 1)
    shelf(388, 524, 508); book(394, 508, 6); cage(436, 508); jar(456, 508, 12, 17, 20, 21); mask_(474, 508); jar(502, 508, 13, 22)
    shelf(388, 524, 566); jar(398, 566, 15, 24); box(412, 566, 20, 14); jar(442, 566, 10, 15, 18, 19); box(452, 566, 13, 24); book(472, 566, 4); jar(506, 566, 16, 19, 20, 21)
    shelf(200, 316, 552); box(206, 552, 18, 17); jar(236, 552, 13, 23, 20, 21); mask_(254, 552); book(278, 552, 5); jar(309, 552, 9, 13)
    for a, b, l in ((214, 470, 0), (250, 486, 0), (288, 466, 0), (430, 462, 0), (494, 458, 0)):         # the little lamps he has for sale: out, all of them
        s.put(o & (np.abs(x - a) < 1) & (y < b), 3); m = (np.abs(x - a) < 6) & (y >= b) & (y < b + 14); s.put(m, 9); s.put((np.abs(x - a) < 7) & ((y == b) | (y == b + 1) | (y == b + 13)), 3); s.put(m & (x == (a + 4 if a < FX else a - 4)) & (y > b + 2) & (y < b + 12), 13); s.put((np.abs(x - a) < 3) & (y >= b - 3) & (y < b), 3); s.put(m & (np.abs(x - a) < 1) & (y > b + 8) & (y < b + 13), 22)
    for a, hs in ((210, (16, 21, 13, 18)), (328, (10, 17, 22, 14, 8))):         # candle ends on the floor, where they always stood
        for i, h in enumerate(hs): q = (x >= a + i * 7) & (x < a + i * 7 + 4) & (y >= FL - 1 - h) & (y < FL - 1); s.put(q, 22); s.put(q & (x == a + i * 7 + 3), 6); s.put(q & (y == FL - h), 15); i % 2 and (s.put((np.abs(x - a - i * 7 - 1.5) < 1) & (y >= FL - h - 5) & (y < FL - 1 - h), 23), s.put((x == a + i * 7 + 1) & (y >= FL - h - 3) & (y < FL - 1 - h), 15))
    for n, (a, b, c, e) in parts().items(): p = Dots(c - a, e - b, SP, None, False); p.a = s.a[b:e, a:c]; p.save(f'{OUT}/{n}.png')
    return s, o
NP = '060b10 0a1219 0f1a22 15242c 1d3138 28424a e2b25c 0b1016 050709'.split()
def outside():
    s = Dots(640, 440, NP, 0)                            # night over the glass roof
    for y, c, l in ((90, 1, ((120, 150, 22), (430, 190, 30))), (180, 2, ((60, 130, 20), (330, 170, 34), (580, 90, 14))), (260, 3, ((200, 190, 26), (520, 140, 22))), (330, 4, ((90, 150, 18), (400, 180, 24))), (392, 3, ((240, 200, 20), (560, 110, 12)))):
        e = np.full(s.w, float(y)); X = np.arange(s.w)
        for cx, w, h in l: d = np.minimum(np.abs(X - cx), s.w - np.abs(X - cx)); e -= h * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))
        s.put(s.yy >= np.round(e)[None], c)
    s.clean(12); s.save(f'{OUT}/back_open_0.png')
    s = Dots(1300, 440, NP)                              # the ribs of the great roof, and the other lamps of the street, far off. Three burn
    for i, x in enumerate(range(30, 1300, 130)): s.stroke(sp([(x - 30, 450), (x - 6, 300), (x + 34, 150), (x + 110, -10)], 10), 5, 1); s.stroke(sp([(x - 27, 450), (x - 3, 300), (x + 37, 150), (x + 113, -10)], 10), 1, 3)
    for y in (70, 190, 310, 400): s.put((np.abs(s.yy - y) < 2), 1); s.put(s.yy == y + 2, 3)
    for i, (x, y) in enumerate(((90, 210), (260, 120), (420, 250), (560, 170), (700, 96), (850, 236), (990, 150), (1180, 220))): s.line([(x, -4), (x, y)], 8, 2); m = s.M([(x - 5, y), (x + 5, y), (x + 12, y + 9), (x + 9, y + 30), (x - 9, y + 30), (x - 12, y + 9)]); s.put(m, 8); s.put(m & (np.abs(s.xx - x) < 7) & (s.yy > y + 11) & (s.yy < y + 27), 6 if i in (1, 3, 6) else 2); s.put(m & (s.xx == x), 8)
    s.save(f'{OUT}/back_open_1.png')
    s = Dots(1400, 440, NP)                              # close to the glass: two ropes and a stay of iron
    for x in (140, 840): s.put((np.abs(s.xx - x) < 3), 8); s.put((s.xx == x + 2), 2); s.line([(x, 60), (x + 110, -10)], 8, 4); s.put((np.abs(s.xx - x - 66) < 1) & (s.yy % 6 < 5), 8)
    s.save(f'{OUT}/back_open_2.png')
if __name__ == '__main__': ground(); outside()
