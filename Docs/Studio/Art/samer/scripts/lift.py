# THE LIFT, and what is not the lift.   python3 lift.py -> lift/*.png, lift.json, look.png
import sys, json; sys.dont_write_bytecode = True
from dots import *; import reals_view as V; from view import ART, load, figure, at; import os
OUT = f'{ART}/lift'; os.makedirs(OUT, exist_ok=True); KN = f'{os.path.dirname(ART)}/dima/knot/'
C = '1b0f16 43282b 74503f 8c6348 a87d57 c69a66 dcae6c c9b896 fff3d0 b8303a 7d1f30 dc5448 2a2530 5b5156 7f7473 a79b92 f2c948 ffe88c c9922e 5a4a42 77655a 97857a b9aa98 33222a'.split()
K, B0, B1, B2, B3, B4, B5, CRE, WHI, RED, REDD, REDL, IR, IR1, IR2, IR3, LY, LYL, LYD, W0, W1, W2, W3, DK = range(24)
P = lambda w, h: Dots(w, h, C, None, False)
def box(s, x0, y0, x1, y1, c): s.put((s.xx >= x0) & (s.xx < x1) & (s.yy >= y0) & (s.yy < y1), c)
def edge(s, n=1): m = s.a >= 0; s.put(nd.binary_dilation(m, iterations=n) & ~m, K)
def cord(s, a, b, hv=False):                             # a rope: dark edges, pale yarn. Heavy ones are three dots wide
    if not hv: s.line([a, b], K); return
    m = s.S([a, b], 3.2); s.put(m, K); q = s.S([a, b], 1.4); s.put(q, B4); s.put(q & ((s.xx + s.yy) % 4 < 2), B5)
# ---- PERCHES: old wood lying flat in four cords. Grey, thin, still
def tray(b=False):
    s = P(52, 80); x, y = s.xx, s.yy; r = np.random.default_rng(5 + b)
    for e in (5, 46): s.line([(26, 1), (e + (4 if e < 26 else -4), 59)], DK)          # the two far cords, then the near ones
    for e in (2, 49): cord(s, (26, 0), (e, 61))
    if not b:                                            # a board: two planks deep, a batten under each end, its corner broken off
        box(s, 1, 60, 51, 61, W3); box(s, 1, 61, 51, 63, W2); box(s, 1, 63, 51, 65, W1); box(s, 1, 65, 51, 66, K); box(s, 1, 62, 51, 63, W1)
        for a, l in ((6, 11), (22, 9), (33, 13)): box(s, a, 61, a + l, 62, W1); box(s, a + 3, 63, a + l + 4, 64, W0)
        for a in (17, 36): box(s, a, 60, a + 1, 65, W0)
        for a in (8, 40): box(s, a, 65, a + 5, 68, W0); box(s, a, 65, a + 5, 66, K); box(s, a, 68, a + 5, 69, K); box(s, a + 1, 62, a + 2, 63, K); box(s, a + 3, 62, a + 4, 63, K)
        s.a[(x > 46) & (y > 62 + (50 - x) // 2) & (y < 70)] = -1; s.line([(50, 62), (47, 64), (45, 65)], K)
        for a, l in ((14, 5), (27, 8), (29, 4)): box(s, a, 66, a + 1, 66 + l, DK)
    else:                                                # a shutter from a window: slats in a frame, one gone, a hinge that holds nothing
        box(s, 1, 60, 51, 61, W3); box(s, 1, 61, 51, 65, W1); box(s, 1, 65, 51, 66, K)
        for a in range(5, 47, 5): box(s, a, 62, a + 3, 65, W0); box(s, a + 3, 61, a + 4, 65, W2)
        box(s, 25, 61, 29, 66, -1); box(s, 25, 64, 26, 67, K); box(s, 25, 60, 30, 61, W3); box(s, 25, 61, 30, 62, W0); box(s, 1, 61, 4, 65, W2); box(s, 48, 61, 51, 65, W2); box(s, 1, 64, 51, 65, W0); box(s, 26, 62, 29, 66, -1)
        box(s, 39, 65, 44, 67, IR); box(s, 40, 67, 42, 72, IR1); box(s, 39, 71, 43, 74, IR); box(s, 40, 72, 41, 73, IR2)
        for a, l in ((9, 4), (18, 6)): box(s, a, 66, a + 1, 66 + l, DK)
    for e in (2, 48): box(s, e - 1, 59, e + 3, 66, K); box(s, e, 60, e + 2, 65, B2); box(s, e, 62, e + 2, 63, B4)          # the cords go round the ends
    return s
# ---- THE LIFT: deep, dark-edged, two red bands, a lamp of its own
BX, FL = 6, 2                                            # in lift_basket: where the old picture begins, and the row he stands on
def basket():
    s = P(52, 28); x, y = s.xx, s.yy; u = np.abs(x - 25.5); hw = np.interp(y, [2, 5, 12, 20, 24, 26], [23.5, 23.5, 22.6, 20, 17, 15]); m = (u < hw) & (y >= 2) & (y < 26); s.put(m, B2); tone = np.where(x < 15, B3, np.where(x < 36, B2, B1)); s.a[m] = tone[m]
    w = m & ((y % 3 == 0) | ((x + (y // 3) * 3) % 6 == 0)); s.put(w, B1); s.put(w & (x > 35), B0); s.put(m & (y % 3 == 1) & (x < 30) & ((x + (y // 3) * 3) % 6 == 2), B4)
    for a, b in ((7, 12), (16, 21)):                     # the cloth, with folds, and a pale hem that cuts it out of the evening
        q = m & (y >= a) & (y < b); s.put(q, RED); f = (x + (y > a + 2)) % 9; s.put(q & (f < 2), REDD); s.put(q & (f > 4) & (f < 7) & (x < 40), REDL); s.put(q & (x > 41), REDD); s.put(m & ((y == a - 1) | (y == b)), CRE); s.put(m & ((y == a - 1) | (y == b)) & (x % 4 == 0), B1)
    rim = (u < 24.5) & (y >= 2) & (y < 6); s.put(rim, B4); s.put(rim & (y == 2), WHI); s.put(rim & (y == 3), B5); s.put(rim & (y == 5), B1); s.put(rim & ((x + y) % 6 == 0) & (y > 2), B1)
    for a in (11, 25, 39): box(s, a, 6, a + 2, 26, IR); box(s, a, 6, a + 1, 26, IR1); box(s, a, 9, a + 1, 10, IR3); box(s, a, 18, a + 1, 19, IR3)          # iron straps
    e = s.a >= 0; d = nd.binary_dilation(e, np.ones((3, 3))) & ~e & (y > 2); s.put(d, K); e = s.a >= 0; s.put(s.move(e, 0, 1) & ~e & (y > 20), K); return s
HW, HH, HX = 76, 46, 38                                  # lift_hooks: its lower edge is the line he stands on, HX its middle
def hooks(k):
    s = P(HW, HH); x, y = s.xx, s.yy; top = HH - 31
    for e in (-1, 1): cord(s, (HX - .5 + e, top + 2), (HX - .5 + e * 21, HH - 1), True)
    r = np.hypot(x - HX + .5, y - top); s.put(r < 5, K); s.put(r < 4, IR2); s.put((r < 4) & (x + y < HX + top - 2), IR3); s.put((r < 4) & (x + y > HX + top + 2), IR1); s.put(r < 1.8, K); box(s, HX - 2, 0, HX + 2, top - 4, K); box(s, HX - 1, 0, HX + 1, top - 4, B4); s.put((np.abs(x - HX + .5) < 1) & (y < top - 4) & ((x + y) % 4 < 2), B5)
    for e in (HX - 22, HX + 20): box(s, e - 1, HH - 8, e + 4, HH, K); box(s, e, HH - 7, e + 3, HH, RED); box(s, e, HH - 7, e + 1, HH, REDL); box(s, e, HH - 4, e + 3, HH - 3, CRE)          # red cloth where the ropes are tied on
    ax = HX + 25; s.stroke(sp([(ax - 2, HH - 1), (ax - 1, HH - 14), (ax + 1, HH - 24), (ax + 6, HH - 26)], 8), 3, K); s.line(sp([(ax - 2, HH - 1), (ax - 1, HH - 14), (ax + 1, HH - 24), (ax + 6, HH - 26)], 8), IR2)          # the arm
    lx, ly = ax + 6, HH - 24; box(s, lx - 1, ly - 1, lx + 1, ly + 2, K); box(s, lx - 3, ly + 2, lx + 3, ly + 3, K); box(s, lx - 5, ly + 3, lx + 5, ly + 5, K); box(s, lx - 3, ly + 3, lx + 3, ly + 4, IR2); box(s, lx - 5, ly + 5, lx + 5, ly + 15, K); box(s, lx - 4, ly + 5, lx + 4, ly + 14, LY); box(s, lx - 5, ly + 14, lx + 5, ly + 17, K); box(s, lx - 4, ly + 15, lx + 4, ly + 16, IR2)
    h = (6, 7, 5)[k]; dx = (0, 1, -1)[k]; box(s, lx - 3, ly + 13 - h, lx + 3, ly + 13, LYL); box(s, lx - 1, ly + 14 - h, lx + 1, ly + 14, WHI); s.a[ly + 13 - h, lx + dx] = WHI; box(s, lx - 4, ly + 5, lx + 4, ly + 6, LYD if k != 1 else LY)
    k == 2 and box(s, lx + 3, ly + 5, lx + 4, ly + 10, LYD); s.a = s.a[:, ::-1].copy(); return s          # the lamp is on the left: on the right the weight goes past
def rope(): s = P(4, 16); box(s, 0, 0, 4, 16, K); box(s, 1, 0, 3, 16, B4); s.put((s.xx > 0) & (s.xx < 3) & ((s.xx + s.yy) % 4 < 2), B5); return s
# ---- THE KNOT, as he knows it: dima's own dots, on the heavy rope of the lift
KH, KB = 36, 20                                          # its height, and its lower edge over the floor: the knot IS what holds the ring
def knot():
    a = np.asarray(load(KN + 'knot_tied.png').convert('RGBA')).copy(); a[27:, 8:15] = 0; return Image.fromarray(a)          # without the rope below it
def loose():                                             # untied, not cut: the rope still holds the basket, two pale ends hang down and the red rag on one of them
    s = P(23, KH); [box(s, 9, 0, 14, 20, K), box(s, 10, 0, 13, 20, B2)]; s.put((s.xx > 9) & (s.xx < 13) & (s.yy < 20) & ((s.xx + s.yy) % 4 < 2), B3)
    for p, l in (([(11, 7), (6, 7), (3, 13), (4, 25)], 7), ([(12, 7), (17, 8), (19, 14), (18, 21)], 5)):
        q = sp(p, 8); s.stroke(q, 5.4, K); s.stroke(q, 3.6, CRE); s.stroke([(a - .6, b) for a, b in q], 1.8, WHI); m = s.S(q, 3.6); s.put(m & ((s.xx * 2 + s.yy) % 6 == 0), B4); ex, ey = p[-1]
        for d in (-2, 0, 2): s.line([(ex + d, ey), (ex + d * 1.5, ey + l - abs(d) // 2)], WHI if d < 1 else B4)
    box(s, 6, 4, 17, 10, K); box(s, 7, 5, 16, 9, CRE); box(s, 7, 5, 16, 6, WHI); [box(s, a, 6, a + 1, 9, B4) for a in (9, 12, 14)]; m = s.M([(14, 21), (20, 20), (22, 30), (19, 28), (16, 33)]); s.put(nd.binary_dilation(m) & ~m, K); s.put(m, RED); s.put(m & (s.xx > 18), REDD); return s
def weight():                                            # stone in iron, flat below: it can only go down
    s = P(28, 36); x, y = s.xx, s.yy; u = x - 13.5; hw = np.interp(y, [10, 13, 33, 34], [10.5, 12.5, 12.5, 11.5]); m = (np.abs(u) < hw) & (y >= 10) & (y < 35); s.put(m, IR2); s.put(m & (x < 7), IR3); s.put(m & (x > 20), IR1); s.put(m & (y < 12), IR3); s.put(m & (y > 32), IR1)
    for p in ([(4, 20), (8, 22), (7, 25)], [(16, 19), (18, 23), (22, 24)], [(12, 21), (11, 24)]): s.line(p, IR1, 1, m)
    for a in (14, 27):                                   # two belts of iron, and two that go under it
        q = m & (y >= a) & (y < a + 4); s.put(q, IR); s.put(q & (y == a), IR1); [box(s, b, a + 1, b + 2, a + 3, IR3) for b in (3, 13, 23)]
    for a in (7, 18): box(s, a, 10, a + 3, 35, IR); box(s, a, 10, a + 1, 35, IR1)
    q = m & (y >= 19) & (y < 23); s.put(q, RED); s.put(q & (x < 9), REDL); s.put(q & (x > 19), REDD); s.put(m & (y == 23), K)
    r = np.hypot(u, (y - 5.5)); s.put((r < 5.2) & (r > 1.8), IR1); s.put((r < 4.4) & (r > 2.6), IR3); s.put((r < 4.4) & (r > 2.6) & (u > 1), IR2); box(s, 8, 8, 20, 11, IR); box(s, 9, 8, 19, 9, IR2); e = s.a >= 0; s.put(nd.binary_dilation(e) & ~e, K); return s
def place():                                             # where it comes down: two worn posts, a slack line, a red rag
    s = P(48, 24); x, y = s.xx, s.yy
    for a, t, l in ((5, 4, 1), (40, 7, -1)): m = s.M([(a - 2 + l, t), (a + 1 + l, t - 1), (a + 2 + l, t), (a + 3, 23), (a - 2, 23)]); s.put(m, B2); s.put(m & ~s.move(m, 1, 0), B4); s.put(m & ~s.move(m, -1, 0), B1); s.put(m & (y == t + 7), B0); box(s, a - 2, t + 4, a + 4, t + 6, CRE); s.put(m & (y > 20), B1)
    L = sp([(7, 9), (22, 14), (40, 12)], 10); s.line([(a, b + 1) for a, b in L], K); s.line(L, B5); rag = s.M([(6, 10), (12, 11), (14, 18), (11, 16), (9, 21), (6, 17)]); s.put(rag, RED); s.put(rag & (x > 10), REDD); s.put(rag & (x < 8), REDL); m = s.M([(28, 14), (33, 14), (32, 19), (30, 17)]); s.put(m, RED); s.put(m & (x > 30), REDD)
    e = s.a >= 0; s.put(nd.binary_dilation(e) & ~e & (y < 23), K); return s
def build(): I = dict(tray=tray(), tray_b=tray(True), lift_basket=basket(), lift_rope=rope(), lift_knot_loose=loose(), lift_weight=weight(), empty_place=place(), **{f'lift_hooks_{k}': hooks(k) for k in range(3)}); I = {k: v.image() for k, v in I.items()}; I['lift_knot_tied'] = knot(); return I
# ---- on the real pictures: lift.jpg (its left half is 1.5 px a dot, eye 80.69 12.81) and 042.jpg (2 px a dot, eye 25.88 13.81)
REAL = dict(lift=(('lift.jpg', (0, 0, 960, 540)), (80.6875, 12.8125)), net=(('cold/042.jpg', (0, 240, 1280, 960)), (25.875, 13.8125)))
def lift(v, I, bx, fl, kn='lift_knot_tied', hk=(0, 0)):
    [v.alpha_composite(I['lift_rope'].crop((0, max(0, -y), 4, 16)), (bx - 2, max(0, y))) for y in range(fl - HH - 16, -16, -16)]
    v.alpha_composite(I['lift_basket'], (bx - 26, fl - FL)); figure(v, 'Hero', 'idle_0', (0, 0), (bx - 320) / 16, (180 - fl) / 16)
    v.alpha_composite(I[f'lift_hooks_{hk[0]}'], (bx - HX, fl - HH)); v.alpha_composite(I[kn], (bx - 12, fl - KB - KH))
def scenes(I):
    import copy; out = []; keep_ = copy.deepcopy(V.CUR); V.CUR['lifts'][0]['low'] = V.CUR['lifts'][0]['high'] = 300; V.CUR['pieces'] = [p for p in V.CUR['pieces'] if p['file'] != 'tray']
    pk = V.pick; V.pick = lambda n: Image.new('RGBA', (4, 4)) if n.startswith('knot') else pk(n)          # the old lift's knot goes too
    for n, ((f, b), eye) in REAL.items():
        r = Image.open('/root/r5/Docs/Studio/Test/round5/' + f).convert('RGB').crop(b).resize((640, 360), Image.BOX); v = r.copy().convert('RGBA'); e = V.scene(eye)
        if n == 'lift':
            for q in ((262, 105, 312, 212), (286, 80, 346, 262)): v.paste(e.crop(q), q[:2])
            # the third net is younger than my copy of the town: take its part back from the real picture
            q = np.asarray(r)[252:, 245:392]; a = np.asarray(v).copy(); yy = np.arange(252, 360)[:, None]; a[262:, 245:392, :3] = np.asarray(r)[262:, 245:392]; v = Image.fromarray(a)
            v.alpha_composite(I['tray'], (291, 181)); lift(v, I, 287, 189)
        else:
            v.paste(e.crop((604, 0, 640, 110)), (604, 0)); v.alpha_composite(I['tray_b'].crop((0, 0, 31, 80)), (609, 20)); lift(v, I, 236, 126, 'lift_knot_loose', (1, 1))          # a trial place: over the net, before the huts
        out.append((r, v.convert('RGB')))
    V.CUR.update(keep_); return out
if __name__ == '__main__': [(i := f().image(), i.save(f'{OUT}/{n}.png', optimize=True)) for n, f in dict(tray=tray, tray_b=lambda: tray(True), lift_basket=basket, lift_rope=rope).items()]          # the rest, lift.json and look2.png: lift2.py. look.png is the first round
