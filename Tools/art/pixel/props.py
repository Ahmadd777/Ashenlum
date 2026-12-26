# Small things that stand in every new place and look the same everywhere, so he knows them again.
import numpy as np
import worlds as w
from worlds import Pic, edge
def money(k):                                            # his money grows as a small cluster of amber: whole, chipped, half gone, a stump. Hero size, never a wall
    def f(p):
        xx, yy = w.xx, w.yy; b = 27
        def shard(x, h, wd, lean, c, lit, dark):
            t = (x + lean, b - h); m = p.poly([(x - wd, b), (t[0] - wd * .7, t[1] + wd * 1.2), t, (t[0] + wd * .7, t[1] + wd * 1.2), (x + wd, b)], c); p.put(m & (xx > x + lean * np.clip((b - yy) / h, 0, 1) + .6), dark); p.put(edge(m, 1), lit); p.put(m & (np.abs(xx - (x + lean * np.clip((b - yy) / h, 0, 1)) + wd * .35) < .8) & (yy > t[1] + 4) & (yy < b - 3), 'ffe9a8')
        for x, h, wd, lean, least in ((9, 12, 3, -4, 2), (24, 13, 3, 4, 1), (20, 17, 3.4, 2, 2), (13, 16, 3.4, -2, 3), (16.5, 22, 4, 0, 4)):
            h_ = h if k < least else 4
            if k < 3 or h_ == h: shard(x, h_, wd, lean if h_ == h else 0, 'd98a35', 'ffd27a', '9c5422')
        m = p.poly([(3, 31), (6, 26), (12, 25), (21, 25), (27, 26), (30, 31)], '3a2c2a'); p.put(edge(m, 1), '6f5a4c'); p.put(m & (yy > 29), '241b1c')
    return f
def add(piece): [piece(f'money_{k}', 33, 31, money(k)) for k in range(4)]
