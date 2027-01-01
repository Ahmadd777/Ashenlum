# The thorns of Emberfall: old beaks and ribs in the ground, 64x42, runs on sideways.   python3 thorns.py -> Emberfall/thorns.png
import os; from dots import *
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Emberfall')
PAL = '0c1016 1d2630 3a4048 6e6a66 a89c88 d8ccae fff6dc 8e2f2c'.split()       # black line, root, stem, bone in the shade, bone, bone in the light, the point, old blood
def main():
    s = Dots(640, 42, PAL, None, True)          # ten times side by side, one is cut out: so it runs on
    def spike(x, h, w_, lean, c0):                       # from the ground up: a dark root, and only the last half is pale
        b = 42; tip = (x + lean, b - h); q = lambda t, side: (x + lean * t ** 1.8 + side * w_ / 2 * (1 - t) ** 1.15, b - h * t); T = np.linspace(0, 1, 12); P = [q(t, -1) for t in T] + [q(t, 1) for t in T[::-1]]; m = s.M(P)
        s.put((s.move(m, 1, 0) | s.move(m, -1, 0)) & (s.yy > b - h * .93), 0); c = np.interp(s.yy, [b - h * t for t in T[::-1]], [x + lean * t ** 1.8 for t in T[::-1]]); u = (b - s.yy) / h; d = s.xx - c; d = np.where(d > 320, d - 640, np.where(d < -320, d + 640, d))
        s.put(m, 2); s.put(m & (d > .5), 1); k = m & (u > .34 + .05 * (s.xx % 3)); s.put(k, 4); s.put(k & (d > .6), 3); s.put(k & (d < -w_ * .12) , 5); e = m & (u > .78); s.put(e, 6); s.put(e & (d > 1), 5)
        c0 and s.put(m & (u > .42 + .06 * (s.xx % 2)) & (u < .74) & (d > -.5) & (d < 1.5), 7)          # it ran down one side
    for q in ((8, 24, 7, -6, 0), (25, 27, 7, 5, 0), (41, 20, 7, -5, 0), (57, 30, 7, 6, 0), (1, 34, 8, 4, 0), (16, 42, 9, -4, 1), (32, 36, 8, 7, 0), (47, 41, 9, -5, 1), (28, 13, 7, -5, 0), (62, 16, 7, -5, 0), (11, 12, 6, 5, 0), (53, 12, 6, 4, 0), (38, 11, 6, 3, 0)): [spike(q[0] + 64 * j, *q[1:]) for j in range(10)]
    g = s.yy >= 40 - (np.abs((s.xx % 16) - 8) < 4); s.put(g, 0); p = Dots(64, 42, PAL, None, False); p.a = s.a[:, 320:384]; p.save(f'{OUT}/thorns.png')
if __name__ == '__main__': main()
