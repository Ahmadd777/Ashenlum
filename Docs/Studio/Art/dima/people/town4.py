# THE FOUR WHO ARE LEFT: Boy, Baker, Rope Man, Washer.      python3 town4.py n
from folk import *
# ---- the Boy: a half-grown sparrow with five stones on him. Sits on the edge; the line he sits on counts as the floor, his legs hang under it
BI = '2b1e22'; C1, C2 = '8a5a3e', '5b3a30'; K1, K2 = 'dac6a4', 'a98f74'; BIB = '3c2d30'; T1, T2 = 'd9cfb8', 'a59c90'; ST1, ST2, ST3 = 'a6a6a4', '74757a', '4b4b54'; STR = 'd6c294'; CO1, CO2, CO3 = '86a9c6', '547a9e', '35506f'; BK = '6e5c52'
def face(p, h, a, shut=False, tuft=True):                 # round brown cap, pale cheek, short thick beak, a tired eye
    t = at(h, a); m = p.blob([t(q) for q in ((-5, 0), (-3.6, 4), (.4, 5.4), (4, 3.4), (4.8, 0), (2, -3.4), (-2.6, -3.6))], K1); p.blob([t(q) for q in ((-6, -.6), (-4, 5), (.4, 6.4), (5, 3, 1), (4.4, 1.4, 1), (0, 1.8), (-2.6, -1), (-3.4, -4.4))], C1, m); p.blob([t(q) for q in ((-6, 0), (-4.4, 4), (-2.6, 1), (-3.2, -4.4))], C2, m)
    p.blob([t(q) for q in ((2, -1.2, 1), (5, -1, 1), (4, -4), (1, -4))], BIB, m); p.blob([t(q) for q in ((4, 1.4, 1), (6, .6), (7.6, -1, 1), (4.4, -1.6, 1))], BK); tuft and p.line([t((-2, 5)), t((-4.6, 6.8))], C1)
    p.blob([t(q) for q in ((-1.6, -.4), (.2, .2), (.6, -2), (-1.4, -2.4))], C2, m); eye(p, t((2.6, .9)), BI, None, shut)
def stone(p, x, y, r): m = p.blob([(x - r, y), (x - r * .5, y + r * .9), (x + r * .6, y + r * .8), (x + r, y - .2), (x + r * .5, y - r), (x - r * .7, y - r * .8)], ST2); p.blob([(x - r, y + .6), (x - r * .4, y + r), (x + r * .5, y + r), (x, y + .2)], ST1, m); p.blob([(x, y - r * .5), (x + r, y), (x + r, y - r), (x - r * .4, y - r)], ST3, m)
def boy_sit(tie=0):
    p = blank(.88); stones = ((-6, -17, 2.9), (0, -23, 3.1), (5.4, -16.5, 2.5), (10.4, -23, 3.1), (15, -15.5, 2.8)); knots = ((1, -6), (1.6, -7), (5, -7), (8, -7), (9, -6))
    [stone(p, *q) for q in stones]; later(p, lambda: [p.line([k, (x, y + r - 1)], STR) for (x, y, r), k in zip(stones, knots)])
    for a, b, c, w in (((0, 2), (4, -1), C2, 2), ((3, 2), (9, 0), K2, 2.4)):        # the legs go over the edge
        f = (b[0] - .4, -11); p.tube([a, b], 4.6, 3.4, C2 if c == C2 else C1); p.tube([b, f], w, w, c); [p.line([f, (f[0] + d, -12.4)], BK) for d in (-2, 3)]; later(p, lambda f=f: p.line([(f[0] - 1.4, -6.4), (f[0] + 1.6, -6.4)], STR))
    # the back is bent by what hangs on the legs
    bd = p.blob([(-7, -.4, 1), (-8, 6), (-5, 13), (0, 15.5), (4, 13), (5, 6), (4, -.4, 1)], T1); p.blob([(-9, -1, 1), (-9, 7), (-5, 14), (-3, 13), (-4.4, 7), (-3, -1, 1)], T2, bd); p.blob([(-6, 2), (-12, 1, 1), (-13.5, -2, 1), (-6, -1, 1)], C2)
    if tie: p.tube([(0, 12), (5, 6), (8, -1)], 4, 2.6, C1); p.line([(8, -2), (8, -5)], K2); face(p, (6, 13.6), -50, True)
    else: p.tube([(-2, 12), (0, 5.6), (5, 2.4)], 4, 2.8, C1); p.line([(5, 2.4), (8, 2)], K2); face(p, (4.6, 17.4), -26, False)
    return done(p, BI, (BI, C2))
def boy_up(coat=False, hop=0):
    p = blank(.86); h = hop; c1, c2 = (CO1, CO2) if coat else (T1, T2)
    for x, c in ((-3, C2), (2.4, K2)): p.tube([(x, 8 + h), (x - 1, 4 + h), (x + .6, 1 + h)], 2.2, 1.6, c); [p.line([(x + .6, 1 + h), (x + .6 + d, h)], BK) for d in (-1, 3)]
    T = lambda q: (q[0], q[1] + h) + tuple(q[2:]); p.blob([T(q) for q in ((-4, 9), (-12, 4, 1), (-11, 7, 1), (-5, 13))], C2)
    bd = p.blob([T(q) for q in ((-5.6, 6, 1), (-5.4, 13), (-3, 18), (2, 18.5), (5, 14), (5, 6, 1))], c1); p.blob([T(q) for q in ((-6, 5, 1), (-6, 14), (-3, 19), (-2, 13), (-2, 5, 1))], c2, bd)
    if coat:
        p.blob([T(q) for q in ((-6.4, 4, 1), (-5.4, 8), (5, 8), (5.8, 4, 1))], CO2); p.line([T((2, 17)), T((2.4, 5))], CO3, None); [p.dot(4, y + h, STR) for y in (9, 12, 15)]; p.blob([T(q) for q in ((-3, 19, 1), (4, 19.6, 1), (4.6, 17, 1), (-2, 16.4, 1))], CO1)
    if not coat: p.blob([T(q) for q in ((1, 17, 1), (4.4, 16), (5.4, 12), (3, 9, 1))], K1, bd); p.line([T((-6, 9)), T((5, 9))], C2, bd)
    p.tube([T((-1, 16)), T((-2, 11)), T((0, 7.5))], 4, 3, CO3 if coat else C1); p.line([T((0, 7)), T((1, 5))], K2)
    face(p, T((1.5, 22.5)), 17 if not coat else 8); return done(p, BI, (BI, STR, C2))
BOY = dict(sit=lambda: boy_sit(), sit_tie=lambda: boy_sit(1), tall=lambda: boy_up(), coat=lambda: boy_up(True), coat_hop=lambda: boy_up(True, 6))
# ---- the Baker: a broad dove, white down to the elbows, grey with ash below them
WI = '3a2a2c'; W1, W2, W3 = 'efe6d4', 'c9bba6', '95877c'; AS1, AS2 = '77727a', '4f4b55'; AP1, AP2 = 'b0704a', '7b4a38'; BR, BRL = 'c08440', 'e8b468'; BRASS = 'd2a850'; WB = '8a6a5c'; HC1, HC2 = '8c4a42', '5f3236'
def baker(look=0):
    p = blank(.96)
    for x in (-5, 4): p.tube([(x, 5), (x, 1)], 2.4, 2, WB); p.line([(x - 1, 0), (x + 3, 0)], WB)
    p.blob([(-10, 8), (-16, 4, 1), (-15, 8, 1), (-9, 15)], W3)
    b = p.blob([(-10, 6), (-11.5, 13), (-8, 21), (-1, 24.5), (6, 22), (10, 15), (9, 7), (4, 3.4), (-5, 3.4)], W1); p.blob([(-12, 5), (-13, 14), (-8, 22), (-4, 20), (-7, 12), (-4, 3), (-8, 3)], W2, b); p.blob([(-12, 4), (-12, 11), (-8, 9), (-4, 3)], W3, b)
    a = p.blob([(-3, 17, 1), (8, 17.5, 1), (11, 12), (9.4, 4, 1), (3, 2.6), (-4, 3, 1), (-4.4, 11)], AP1); p.blob([(-5, 2, 1), (-4.4, 12), (-1, 9), (1, 2, 1)], AP2, a); p.tube([(-10.6, 12.4), (0, 11), (10, 12.6)], 2, 2, AP2, p.full())
    # the small scale on her belt
    p.line([(-7, 9), (-1, 9)], BRASS); p.line([(-4, 11), (-4, 9)], BRASS); [p.line([(x, 9), (x, 6.4)], BRASS) for x in (-7, -1)]; [p.tube([(x - 1.4, 5.6), (x + 1.4, 5.6)], 1.8, 1.8, BRASS) for x in (-7, -1)]
    def loaf(x, y): m = p.blob([(x - 5, y, 1), (x - 4, y + 3), (x, y + 4.4), (x + 4, y + 3), (x + 5, y, 1)], BR); p.blob([(x - 4, y + 2.4), (x, y + 4.6), (x + 4, y + 2.4), (x, y + 2.8)], BRL, m); [p.line([(x + k, y + 4), (x + k - 1, y + 2)], HC2, m) for k in (-1, 2)]
    if look: el, hd = (7, 11), (11, 15); loaf(9, 16.4)
    else: el, hd = (8, 12), (16, 13); loaf(18, 14)
    p.tube([(0, 20), el], 6, 4.6, W1); p.tube([(-1.6, 18), (el[0] - 2, el[1] - 1)], 2, 1.5, W2); p.tube([(el[0] - 1, el[1] + 1), hd], 4.6, 3, AS1); p.tube([(el[0] - 1, el[1] - .6), (hd[0], hd[1] - 1)], 1.6, 1.4, AS2); [p.line([hd, (hd[0] + 3, hd[1] + d)], AS2) for d in (0,)]
    # head in a cloth
    h = (2, 26.5); d = -1 if look else 1; t = (lambda q: (h[0] + q[0] * d, h[1] + q[1]) + tuple(q[2:])); m = p.blob([t(q) for q in ((-5, 0), (-3.6, 4), (.6, 5), (4.4, 3), (5, 0), (2, -3.6), (-3, -3.6))], W1); p.blob([t(q) for q in ((-6, -4, 1), (-6, 2), (-3.4, 5.4), (1, 6), (4.6, 3.4, 1), (1, 3), (-1.4, 0), (-2, -4.6, 1))], HC1); p.blob([t(q) for q in ((-6, -4, 1), (-6, 2), (-4, 3), (-3.6, -4.6, 1))], HC2); p.blob([t(q) for q in ((-5, -2), (-9, -3, 1), (-8, -6, 1), (-4, -4))], HC1)
    p.blob([t(q) for q in ((4, 1.2, 1), (7, .4), (8.6, -1.4, 1), (4.2, -1, 1))], WB); eye(p, (h[0] + 2.4 * d, h[1] + .6), WI); return done(p, WI, (WI, BRASS))
BAKER = dict(offer=lambda: baker(), look=lambda: baker(1))
# ---- the Rope Man: a cormorant who has not let go
RI = '17191f'; D1, D2, D3 = '55656b', '35434b', '232b34'; V1, V2 = '8a6244', '5a3f34'; Y1, Y2 = 'd0a860', '8a6c42'; PW = 'f0e6d2'; RB = 'a89a84'; TH = 'c9a45c'
def rope(pull=0):
    p = blank(.87); RX = 13 / .87; u = pull * 2; hx, hy = 12.4 - pull * 3, 14 + pull * 3
    p.tube([(hx + 1, hy), (RX, 8 if pull else 5), (RX + .3, 0), (RX, -42)], 1.9, 1.9, Y1); later(p, lambda: ([p.dot(RX + k / p.k, (y + k) / p.k, Y2) for y in range(-24 + int(u), 2, 4) for k in (0, 1)], p.a.__setitem__(slice(p.oy + 24, None), '')))
    p.line([(hx - 2, hy - 1), (-4, 4), (-9, 1), (-3, 0)], Y1, None, True)      # the loose end lies behind his feet
    for x, c in ((-6, D3), (3, D2)): p.tube([(-1 if x > 0 else -3, 11), (x - 1, 6), (x, 1)], 5, 3, c); p.blob([(x - 2, -.5, 1), (x, 2), (x + 6, -.5, 1)], RB)
    b0 = -5 * pull; T = lambda q: (q[0] + b0 * q[1] / 22, q[1]) + tuple(q[2:])
    p.blob([T(q) for q in ((-5, 12), (-11, 3, 1), (-8, 2, 1), (-2, 9))], D3)
    b = p.blob([T(q) for q in ((-6, 9), (-7.6, 16), (-4, 23), (1, 24), (4, 20), (4, 12), (1, 8))], D2); p.blob([T(q) for q in ((-7, 8), (-8.6, 16), (-5, 23), (-4, 16), (-3, 8))], D3, b)
    v = p.blob([T(q) for q in ((-6.6, 10, 1), (-7, 17), (-4, 22.6), (1, 23), (1, 15), (2, 9, 1))], V1); p.blob([T(q) for q in ((-7, 9, 1), (-8, 17), (-4.6, 22), (-4, 15), (-3, 9, 1))], V2, v); p.tube([T((-7, 11)), T((4, 11))], 1.8, 1.8, V2, p.full())
    # long neck, hooked beak, eyes on the rope
    h = T((5, 31 - pull)); p.tube([T((0, 21)), T((3.4, 25)), T((1.4, 29)), h], 5.6, 4, D2); p.tube([T((2, 21)), T((5, 25)), T((3.4, 28))], 2, 1.5, D1)
    t = at(h, -26 - 8 * pull); p.blob([t(q) for q in ((-4, 0), (-3, 2.8), (1, 3), (4, 1.4), (4, -1.4), (0, -2.6), (-3, -2))], D2); p.blob([t(q) for q in ((-3, 1.6), (-1, 3.2), (3, 2.2), (0, 1.4))], D1); p.line([t((-3, 2)), t((-6, 3))], D2); p.line([t((-3.4, .6)), t((-6, .8))], D2)
    p.blob([t(q) for q in ((2, -.2, 1), (4, .2), (4, -3), (1, -3))], TH); p.blob([t(q) for q in ((4, 1.2, 1), (9, .8), (12, .2), (12.4, -2.6, 1), (10.6, -1), (4, -1.2, 1))], RB); eye(p, t((2, .8)), RI, PW)
    for s, k in (((-3, 20), 0), ((-1, 20), 1)):             # both hands, one over the other, rubbed white
        g = (hx - 3 + 3 * k, hy - 1.4 + 1.4 * k); q = T(s); p.tube([q, ((q[0] + g[0]) / 2 - 1, (q[1] + g[1]) / 2 - 2.4), g], 4.6, 3, (D3, D1)[k]); p.blob([(g[0] - .6, g[1] - 1.4), (g[0] - .4, g[1] + 1.8), (g[0] + 2, g[1] + 1.6), (g[0] + 2.2, g[1] - 1.2)], PW)
    return done(p, RI, (PW, Y2, Y1))
ROPE = dict(hold=lambda: rope(), pull=lambda: rope(1))
# ---- the Washer: a wagtail, seen from behind. She does not turn round
SI = '262129'; N1, N2 = '3b3743', '2b2833'; G1, G2, G3 = 'a7a3a0', '7c7880', '56535f'; SH1, SH2 = 'b98f7a', '85604f'; WE = '4a5f72'; WH = 'ece4d6'; TU1, TU2 = '9a6d44', '624434'; WA = 'b9d3dc'
def coat(p, x, y, wr=0):
    if wr:                                                # wrung: a thick blue twist between two fists, hanging and dripping
        m = p.tube([(x - 1, y + 2), (x + 3.4, y + .6), (x + 5, y - 4), (x + 4, y - 8)], 5, 4, CO2, mid=5.4); p.tube([(x - 1, y + 3), (x + 3, y + 2)], 2, 2, CO1, m); [p.line([(x + 2, y - k), (x + 7, y - k + 2.4)], c, m) for k, c in ((1, CO3), (4, CO1), (6, CO3))]; later(p, lambda: [p.line([(x + 4, y - 9 - k), (x + 4, y - 10 - k)], WA) for k in (1,)]); return
    m = p.blob([(x - 3, y + 1, 1), (x + 3, y + 1, 1), (x + 8, y - 5, 1), (x + 5.6, y - 7.4, 1), (x + 4, y - 5, 1), (x + 5, y - 13, 1), (x - 5, y - 13, 1), (x - 4, y - 5, 1), (x - 5.6, y - 7.4, 1), (x - 8, y - 5, 1)], CO2, sharp=True); p.blob([(x - 9, y - 5), (x - 3, y + 2), (x - 1, y + 2), (x - 1.6, y - 14), (x - 6, y - 14), (x - 4, y - 5)], CO1, m, True); p.line([(x, y), (x, y - 13)], CO3, m); p.tube([(x - 5, y - 12), (x + 5, y - 12)], 2, 2, CO3, m); [p.dot(x + 2, y - k, WH) for k in (3, 6, 9)]
def washer(hold=0):
    p = blank(.94); tx = 15                                  # the tub stands at her right
    m = p.blob([(tx - 7, 5.6, 1), (tx + 7, 5.6, 1), (tx + 6.6, 2), (tx + 4, -.5, 1), (tx - 4, -.5, 1), (tx - 6.6, 2)], TU1); p.blob([(tx - 8, 6, 1), (tx - 3, 6, 1), (tx - 3, -1, 1), (tx - 7, -1, 1)], TU2, m, True); p.line([(tx - 7, 2), (tx + 7, 2)], TU2, m); p.tube([(tx - 6, 6), (tx + 6, 6)], 1.9, 1.9, WA)
    for x in (-3, 3): p.tube([(x, 5), (x, 1)], 1.9, 1.6, N2); p.line([(x - 1, 0), (x + 1, 0)], N2)
    b = p.blob([(-6.4, 3.4, 1), (-5.4, 12), (-5.6, 20), (-2, 24.6), (3, 24.6), (5.6, 20), (5, 12), (6, 3.4, 1), (0, 2.6)], G2); p.blob([(-9.4, 2, 1), (-7, 12), (-6.6, 20), (-3, 20), (-3, 10), (-4, 3, 1)], G3, b); p.blob([(4, 4, 1), (3.6, 12), (4, 20), (7, 20), (9, 2, 1)], G1, b)
    if hold: coat(p, 16, 28)
    else: coat(p, 12, 16, 1)
    for s, c in ((-1, 0), (1, 1)):                        # wet sleeves
        e = ((9, 21), (12.4, 27)) if hold else ((9, 15), (12.6, 18.5)); e = tuple((x + (3 if c and hold else 0) - (0 if c else 1), y - (0 if c else 1)) for x, y in e); c and p.tube([(4.6, 21), e[0], e[1]], 4.6, 2.8, WE); c and p.line([e[1], (e[1][0] + 1, e[1][1] + 1)], WH)
    hold and p.line([(11, 28), (12, 29)], WH)
    sh = p.blob([(-7, 14, 1), (-6.6, 20), (-3, 25), (3, 25), (6.4, 20), (6.4, 15.4, 1), (0, 9, 1)], SH1); p.blob([(-8, 13, 1), (-7, 21), (-3, 24), (-2, 17), (0, 9, 1)], SH2, sh); [p.line([(x, 12 + abs(x) * .9), (x, 9.6 + abs(x) * .9)], SH2) for x in (-4, 3)]
    # the long tail, down to the boards
    wag = -1 if hold else 0                               # the long tail stands off behind her, white at both edges
    p.blob([(-3, 13), (-9, 7 + wag * .5), (-17, 1.6 + wag, 1), (-15.4, -.6 + wag * .4, 1), (-7, 3), (-1, 9)], N1); later(p, lambda: p.line([(-6, 9 + wag * .4), (-16, 1.6 + wag)], WH))
    a = 0 if hold else -1.4; h = (1.6, 29 + a); p.blob([(h[0] - 4.6, h[1] - 5), (h[0] - 4.6, h[1] + 1), (h[0] - 1, h[1] + 4.4), (h[0] + 3.4, h[1] + 3), (h[0] + 4.4, h[1] - 1), (h[0] + 2.6, h[1] - 5.4)], N1); p.blob([(h[0] - 5, h[1] - 5), (h[0] - 4.6, h[1] + 1), (h[0] - 2, h[1] + 3), (h[0] - 2, h[1] - 5)], N2, p.full()); p.blob([(h[0] + 2, h[1] - 1), (h[0] + 5, h[1] - .4), (h[0] + 4, h[1] - 4.4), (h[0] + 1.4, h[1] - 4)], WH); p.line([(h[0] + 5, h[1] + .2), (h[0] + 8, h[1] - .4 + (1.4 if hold else -1.4))], N2)
    return done(p, SI, (WH, WA))
WASH = dict(wring=lambda: washer(), hold=lambda: washer(1))
ALL = dict(Boy=BOY, Baker=BAKER, RopeMan=ROPE, Washer=WASH)
if __name__ == '__main__':
    o = []
    for n, m in ALL.items(): fr = write(n, m); key(n.lower(), fr, sys.argv[1], 7, (200, 150, 110)); o.append(Image.open(f'{HERE}/looks/{n.lower()}_{sys.argv[1]}.png'))
    q = Image.new('RGB', (max(o[0].width, o[1].width + o[2].width + o[3].width), o[0].height + max(i.height for i in o[1:])), (200, 150, 110)); q.paste(o[0], (0, 0)); x = 0
    for i in o[1:]: q.paste(i, (x, o[0].height)); x += i.width
    q.save('/tmp/v/four.png')
