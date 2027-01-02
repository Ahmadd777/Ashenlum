# The Weigher as a puppet: her own drawing code (Tools/art/pixel/weigher.py) taken apart, so that every number of a pose can be moved a little.
# With the numbers of the old poses it draws the old pictures, dot for dot (weigher_flow.py checks that). New numbers:
#   bx: body forward over the feet   drop: neck lower than `lean` makes it   fy: how high each foot is lifted (near, far)   toe: how far the toes of a lifted foot hang
#   wo 0..1: how far the wings are open, wa: their angle (up +, down -), ws 1 fingers swept up, -1 swept down, wr: their reach; fa, fs: the same angle and sweep for the far wing, if it does something else
#   hk: how much of the bill is seen from the side, 1 to -1 (she looks back over herself)   yaw: 1 from the side, through 0, to -1 (body turned away)
#   s1, s2: angle of the one or two irons she has tapped out of their row (0: hanging in the row)
#   iron: how far the four irons swing (dots at their foot), ilift: how high they fly   tail, crest: how far those lag   puff: feathers on end   ch: chest out   bl: length of the bill
import os, sys; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..')); sys.path.insert(0, f'{ROOT}/Tools/art/pixel')
real = os.makedirs; os.makedirs = lambda *a, **k: None
import weigher as G; os.makedirs = real
import numpy as np; from scipy import ndimage as nd; w = G.w; CW, CH, PX, PY = G.CW, G.CH, G.PX, G.PY; Pic, edge, curve = G.Pic, G.edge, G.curve; K, D, M, L = G.K, G.D, G.M, G.L
YY, XX = np.mgrid[0:CH, 0:CW]
REST = dict(up=0., lean=0., drop=0., bx=0., hx=0., hy=0., tip=.42, gape=0., wo=0., wa=-.6, ws=1., wr=1., fa=None, fs=None, n=-8., f=9., ny=0., fy=0., toe=0., irons=4, sway=0., eye='open', tuck=0., back=5., iron=0., ilift=0., tail=0., crest=0., puff=0., ch=0., bl=1., hk=1., yaw=1., s1=0., s2=0.)
def old(**k):                                           # an old pose in the new numbers
    q = dict(REST); a = k.pop('arm', 'shut'); b = k.pop('beat', 0.); h = k.pop('head', (0., 0.)); f = k.pop('feet', (-8., 9.)); k.pop('belt', 0); q.update(k); q.update(hx=h[0], hy=h[1], n=f[0], f=f[1])
    if a != 'shut': q.update(wo=1., wa=b if a == 'up' else -b, ws=1. if a == 'up' else -1.)
    return q
class Turned(Pic):                                      # everything is drawn from the side and squeezed towards the middle of the feet
    c, ax = 1., PX
    def t(s, P): return [(s.ax + (x - s.ax) * s.c, y) for x, y in P]
    def line(s, p, c, w_=1): return super().line(s.t(p), c, w_)
    def poly(s, p, c=None): return super().poly(s.t(p), c)
def iron(p, x, y, sh):                                  # her iron, and it can swing: every row is pushed a little more than the one over it
    q = lambda P: [(a + sh * max(0, b - y) / 12., b) for a, b in P]
    p.line(q([(x - 2, y), (x - 2, y + 3), (x + 2, y + 3), (x + 2, y), (x - 2, y)]), G.IR); b = p.poly(q([(x - 3, y + 4), (x + 3, y + 4), (x + 5, y + 12), (x - 5, y + 12)]), G.IR)
    p.put(edge(b, 1), G.IL); xx = w.xx - sh * np.clip(w.yy - y, 0, 99) / 12.; p.put(b & (xx < x - 1) & (w.yy > y + 5) & (w.yy < y + 11) & (xx > x - 4), G.IL)
def flown(p, x, y, a, l, hot=False):                     # an iron thrown out on its strap: a 0 hangs, 1.57 level in front, l: strap
    c, s = np.cos(a), np.sin(a); q = lambda P: [(x + u * c + v * s, y - u * s + v * c) for u, v in P]
    k = 1. + .45 * min(1., abs(a) / .7)                 # it flies towards us: nearly half as big again, or nobody sees it
    p.line(q([(0, 0), (0, l)]), '5d2f20', 2); p.line(q([(-2 * k, l + 3), (-2 * k, l), (2 * k, l), (2 * k, l + 3)]), G.IR, 2); b = p.poly(q([(-3 * k, l + 3), (3 * k, l + 3), (6 * k, l + 3 + 10 * k), (-6 * k, l + 3 + 10 * k)]), G.IR); p.put(edge(b, 1), G.IL); p.line(q([(-2 * k, l + 5), (-3 * k, l + 1 + 9 * k)]), G.IL, 2)
    if hot or abs(a) > .55: p.put(edge(b, 1, 1), 'fff6dc')
def leg(p, hip, foot, far, back, toe):
    c, d = (G.LEGD, G.LEGD) if far else (G.LEG, G.LEGD); kx, ky = (hip[0] + foot[0]) / 2 - back, (hip[1] + foot[1]) / 2 - 1
    p.line([hip, (kx, ky)], c, 4); p.line([(kx, ky), foot], c, 3); p.put(np.hypot(w.xx - kx, w.yy - ky) < 2.7, d if not far else c)
    for dx, dy in ((9, 1), (6, -1), (-5, 1)): p.line([foot, (foot[0] + dx * (1 - .35 * toe), foot[1] + dy + toe * (5 if dx > 0 else 1))], c, 2)
def wing(p, x, y, o, a, s, R, far=False):
    if o <= .08: return None if far else G.wing(p, x, y, 'shut')
    a = -1. + (a + 1.) * min(1., o * 1.6) if o < .62 else a; A0, A1 = .40 * a, -.16 * s; A1 = A1 if abs(A0 - A1) >= .2 else A0 - .2 * (1 if A0 >= A1 else -1)      # never shut like a knife: that is a line of loose dots
    R = R * min(1., .62 + .38 * o / .9); f = [(x + 4, y + 3)]
    for i in range(7):
        t = i / 6.; r = (58 - 20 * t - 3 * (i % 2)) * R; g = np.pi * (1.02 + A0 * (1 - t) + A1 * t); e = s if abs(s) > .3 else .3 * (1 if s >= 0 else -1)
        f += [(x - 2 + r * np.cos(g), y + r * np.sin(g)), (x - 2 + (r - 13 * R) * np.cos(g - .09 * e), y + (r - 13 * R) * np.sin(g - .09 * e))]
    b = p.poly(f + [(x - 6, y + 12)], D); z = np.hypot(w.xx - x, w.yy - y); p.put(b & (z < 29 * R), M); p.put(b & (np.abs(z - 29 * R) < .8), K); p.put(edge(b, 1), L); return b
def bill(p, x, y, a, gape, k, q):                       # q: length
    sg = 1 if k > 0 else -1; v_ = abs(k) ** .3
    at = lambda P, g=0.: [(x + u * q * k * np.cos(a + g) - v * np.sin(a + g) * v_ * sg, y + u * q * v_ * np.sin(a + g) + v * np.cos(a + g)) for u, v in P]
    low = p.poly(at([(-2, 2), (6, 5), (18, 7), (27, 4), (29, 2), (10, 0), (-2, 0)], gape), G.HD); p.put(edge(low, -1), G.HK)
    up = p.poly(at([(-3, -8), (4, -9), (12, -6), (20, -6), (28, -5), (33, 0), (33, 6), (30, 7), (28, 3), (14, 3), (4, 4), (-3, 3)]), G.HM); p.put(edge(up, 1), G.HL); p.put(up & ~np.roll(up, -2, 0), G.HD)
    for u, v, r in ((9, -1, 1.7), (17, -3, 1.2), (23, 0, 1.0)): z = at([(u, v)])[0]; p.put(up & (np.hypot((w.xx - z[0]) / 1.5, w.yy - z[1]) < r), G.HD)
    z = at([(32, 4)])[0]; p.put(up & (np.hypot(w.xx - z[0], w.yy - z[1]) < 4.4), G.HK)
def draw(up, lean, drop, bx, hx, hy, tip, gape, wo, wa, ws, wr, fa, fs, n, f, ny, fy, toe, irons, sway, eye, tuck, back, iron_=0., ilift=0., tail=0., crest=0., puff=0., ch=0., bl=1., hk=1., yaw=1., s1=0., s2=0.):
    w.size(CW, CH); p = Turned(); gx, gy = PX, PY; p.c = yaw if abs(yaw) > .58 else .58 * (1 if yaw >= 0 else -1)      # from the front she is hardly thinner: a sack is round
    if p.c != 1: w.xx = PX + (XX - PX) / p.c
    hip = (gx - 1. + bx, gy - 32. - up); nk = (hip[0] + 13 + lean, hip[1] - 32 + abs(lean) * .35 + drop); sh = (hip[0] + 3 + lean * .7, hip[1] - 23 + abs(lean) * .3 + drop * .7); N, F = (gx + n, gy - tuck - ny), (gx + f, gy - tuck - fy)
    if wo > .08: wing(p, sh[0] + 6, sh[1] - 2, wo, wa if fa is None else fa, ws if fs is None else fs, wr, True); p.put(p.m, K)
    leg(p, (hip[0] + 5, hip[1] + 6), F, True, back, toe if fy + tuck > 2 else 0.)
    p.poly([(hip[0] - 14, hip[1] - 2), (hip[0] - 30, hip[1] + 13 + tail), (hip[0] - 25, hip[1] + 16 + tail), (hip[0] - 6, hip[1] + 9)], K)
    leg(p, (hip[0] - 3, hip[1] + 6), N, False, back, toe if ny + tuck > 2 else 0.)
    b = p.poly(curve([(nk[0] - 6, nk[1] - 5), (nk[0] + 5 + ch * .4, nk[1] + 2), (nk[0] + 7 + ch, nk[1] + 14), (hip[0] + 15 + ch * .6, hip[1] - 2), (hip[0] + 4, hip[1] + 9), (hip[0] - 13, hip[1] + 6), (hip[0] - 19, hip[1] - 10), (sh[0] - 13, sh[1] - 3 - ch * .3), (nk[0] - 6, nk[1] - 5)]), M)
    fl = min(1., max(0., drop) / 12.); p.put(b & (w.xx + (w.yy - hip[1]) * .35 > hip[0] + 11 + lean * .5 + fl * 40), D); fl > .3 and p.put(b & (w.yy > hip[1] - 1 - (w.xx - hip[0]) * .35), D); p.put(edge(b, 1, 1), L)      # lying flat she is dark underneath, standing she is dark in front
    if puff > .1:                                       # the feathers of neck and back stand up
        A, B, C = (nk[0] - 6, nk[1] - 5), (sh[0] - 13, sh[1] - 3), (hip[0] - 19, hip[1] - 10)
        for i in range(8):
            u = i / 7.; P, Q = (A, B) if u < .45 else (B, C); v = u / .45 if u < .45 else (u - .45) / .55; x, y = P[0] + (Q[0] - P[0]) * v, P[1] + (Q[1] - P[1]) * v; r = puff * (9 if i % 2 else 6); p.poly([(x + 4, y - 3), (x - r * .75, y - r), (x - 1, y + 4)], D if i % 2 else M)
    a = p.poly([(nk[0] + 5 + ch * .5, nk[1] + 11), (hip[0] + 17 + ch * .5, hip[1] - 5), (hip[0] + 14 + sway, hip[1] + 20 - ilift * .6), (hip[0] + 1 + sway, hip[1] + 22 - ilift * .6), (hip[0] - 1, hip[1] - 4)], G.CM); p.put(a & (w.xx > hip[0] + 11), G.CL); p.put(a & (w.xx < hip[0] + 4 + sway * .5), G.CD); p.line([(hip[0] + 8, hip[1] + 4), (hip[0] + 8 + sway, hip[1] + 20 - ilift * .6)], G.CD)
    s = p.line([(hip[0] - 18, hip[1] - 5), (hip[0] - 4, hip[1] + 1), (hip[0] + 17, hip[1] - 4)], '5d2f20', 3); p.put(edge(s, 1), '9a5a34')
    for i in range(int(irons)):
        if i == 3 and s1 or i == 2 and s2: continue      # this one flies, it is drawn last
        iron(p, hip[0] - 14 + i * 9 + sway * (.6 + .1 * i), hip[1] - 1 + (2, 4, 4, 1)[i] - ilift * (1, .7, .9, .6)[i], iron_ * (1.1, .9, 1.05, .8)[i])
    wing(p, sh[0], sh[1], wo, wa, ws, wr)
    p.m &= w.yy <= gy + 2                                # nothing of wing or feather goes through the floor
    if p.c != 1: nk = (PX + (nk[0] - PX) * p.c, nk[1]); p.c = 1.; w.xx = XX
    sg = 1 if hk > 0 else -1; q = max(.35, abs(hk)) if hk != 1 else 1.; X, Y = nk[0] + (8 * (hk if hk != 1 else 1) + hx), nk[1] - 5 + hy
    p.line([(nk[0] - 2, nk[1] + 3), (X - 3 * sg * q, Y + 2)], M, 13)
    for dx, dy in ((-13, -7), (-14, -3), (-11, -10)): p.line([(X - 5 * sg * q, Y - 3), (X + dx * sg * q, Y + dy + crest - puff * 3)], D, 2)
    h = np.hypot((w.xx - X) / 1.08, w.yy - Y) < 9.2; p.put(h, M); p.put(h & (w.yy > Y + 3), D); p.put(edge(h, 1), L)
    bill(p, X + 7 * hk, Y + 2, tip, gape, hk if abs(hk) > .22 else .22 * sg, bl); ex, ey = X + (3 if abs(hk) > .6 else 5 if hk != 1 else 3) * sg, Y - 2
    if s2: flown(p, hip[0] + 6 + sway * .5, hip[1] + 1, s2, 19, s2 < .6)
    if s1: flown(p, hip[0] + 12 + sway * .5, hip[1], s1, 13, s1 < .6)
    if eye == 'shut': p.line([(ex - 3, ey + 1), (ex + 3, ey + 1)], K)
    else:
        z = np.hypot(w.xx - ex, w.yy - ey); p.put(z < 3.6, K); p.put(z < 2.4, {'open': 'ffe9a0', 'glint': 'fff6dc'}.get(eye, 'ff9a3c')); p.put(np.hypot(w.xx - ex - .6 * sg, w.yy - ey) < .9, K); p.line([(ex - 4 * sg, ey - 4), (ex + 4 * sg, ey - 2)], K, 2)
        if eye == 'glint': p.put((np.abs(w.xx - ex) < 6) & (np.abs(w.yy - ey) < .6) | (np.abs(w.yy - ey) < 6) & (np.abs(w.xx - ex) < .6), 'fff6dc')
    o = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); l, k = nd.label(o[..., 3] > 0, np.ones((3, 3))); z = np.bincount(l.ravel()); o[(z[l] < 7) | (l == 0)] = 0; return o      # no crumbs of a feather beside her
def pose(q): q = dict(q); q['iron_'] = q.pop('iron'); q = {k: v for k, v in q.items() if k in draw.__code__.co_varnames}; return draw(**q)
if __name__ == '__main__':
    bad = []
    for m, l in G.MOVES.items():
        for i, k in enumerate(l):
            a = G.weigher(**k); a[a[..., 3] == 0] = 0; b = pose(old(**k)); d = int((a != b).any(2).sum())
            if d: bad.append((f'{m}_{i}', d))
    print('old poses that differ:', bad)
