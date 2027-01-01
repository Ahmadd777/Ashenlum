# The knot that holds the tray: two thick turns of pale rope drawn tight, the rope goes on below it under load. Cut: a short frayed end.    python3 knot.py n
import os, sys; sys.dont_write_bytecode = True; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(D), os.path.dirname(D) + '/keys']
from kit import *; import keys as ky
INK = '1a0f14'; A, B, C, E = 'fff0cc', 'e0bd80', 'a87a48', '6b4630'; R1, R2 = 'b8323a', '74202c'; T1, T2 = '8d6844', '5c4030'
def new(): return Pic(23, 36, 0, 35)
def rope(p, pts, w=5, cols=(A, B, C), ends=True):           # one strand, over what lies there: its own black edge, light from the left above, and the twist of the yarn
    q = smooth(pts, False); o = new(); o.tube(pts, w + 2, w + 2, INK); m = o.full(); p.a[m] = INK; o = new(); o.tube(pts, w, w, cols[1]); m = o.full(); p.a[m] = cols[1]
    d = np.gradient(q, axis=0); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; Y, X = np.nonzero(m)
    for y, x in zip(Y, X):
        v = np.array([x, 35 - y]); i = int(np.argmin(((q - v) ** 2).sum(1))); t = d[i] / (np.hypot(*d[i]) + 1e-9); s = (v - q[i]) @ np.array([-t[1], t[0]]); s = s if (np.array([-t[1], t[0]]) @ np.array([-.7, .7])) > 0 else -s; k = (L[i] + s * .9) % 4
        p.a[y, x] = (cols[1] if s > 0 else cols[2]) if k < 1 else cols[0] if s > -.9 else cols[1]
def tied():                                                # sky shows through it: that makes it a rope and not a ball
    p = new(); rope(p, [(11, 38), (11, 24)], 3, (C, T1, T2)); rope(p, [(11, 10), (11, -3)], 3, (C, T1, T2))
    p.blob([(17, 12), (20.6, 10), (22, 3, 1), (19.4, 5, 1), (17.6, 1.6, 1), (15.4, 8)], R1); p.blob([(19, 10), (21, 9), (22, 3, 1), (19.4, 5)], R2, p.a == R1)
    rope(p, [(7, 12), (3.6, 8), (2.6, 4.6)], 3); [p.line(l, A) for l in ([(1, 5), (1, 3)], [(3, 5), (4, 2)])]
    rope(p, [(11, 27), (17.6, 25.6), (19.4, 20), (18, 13.4), (11, 10.6)], 4); rope(p, [(12, 27), (4.6, 25.6), (2.8, 19), (4.6, 13), (11, 10.6)], 4)      # one turn all the way round
    rope(p, [(11, 29), (10.6, 23), (12.6, 17), (17, 12)], 4); rope(p, [(5, 12), (10, 16), (17.6, 20.6)], 4)                                            # and the two ends drawn through it, one over the other
    return p
def loose():
    p = new(); rope(p, [(11, 36), (11, 20), (11, 16)], 3, (C, T1, T2))
    for l in ([(11, 16), (8, 13), (7, 9)], [(12, 16), (12, 12), (13, 8)], [(13, 16), (16, 13), (16, 10)]): o = new(); o.tube(l, 2, 1.9, A); outline(o, INK); m = o.full(); p.a[m] = o.a[m]
    return p
if __name__ == '__main__':
    n = sys.argv[1]; K = {k: image(f()) for k, f in (('knot_tied', tied), ('knot_loose', loose))}; [im.save(f'{D}/{k}.png') for k, im in K.items()]; print({k: (i.size, i.getbbox(), len(i.getcolors()) - 1) for k, i in K.items()})
    S_ = [Image.open(f'{ROOT}/Docs/Studio/Art/samer/Town/{k}.png').convert('RGBA') for k in K]; o = Image.new('RGB', (112, 38), (206, 130, 60)); [paste(o, i, 2 + k * 28, 1) for k, i in enumerate(S_ + list(K.values()))]; big(o, 10).save(f'{D}/look_{n}.png')
