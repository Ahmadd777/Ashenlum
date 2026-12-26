# The hanging shelf of books: outside in the tied-down sky (sky.py) and round the passage through it (throat.py), so both draw the same books.
import numpy as np
import worlds as w; from worlds import noise
D = 16
# A shelf in chains, high up in the sky, and a worm has eaten its way through every book on it. Left edge, width, how high above the middle, colour, and what kind of gold is on its back
TOMES = ((-20., 7.4, 12.6, 0, 1), (-12.6, 5.6, 10.2, 1, 0), (-7., 8., 13.8, 2, 2), (1., 4.4, 9.6, 3, 1), (5.4, 6.8, 12., 4, 0), (12.2, 5.2, 14.4, 1, 2), (17.4, 6.2, 11.2, 0, 1))
SKIN = (('8e2c2e', '5c1a26', 'c4553f'), ('2c4c86', '1b2d5a', '5c86bc'), ('40684a', '263f36', '7a9a62'), ('a8742c', '6e4420', 'd9a850'), ('5c3a68', '38234a', '8f6698'))
def cabinet(p, x, y):                                     # its back wall and its roof: nothing of what lies behind it may show, for that is another place on the other side
    b = (x > -19.6) & (x < 23.9) & (y > -10) & (y < 16.4); i = np.floor((x + 40) * D / 46.).astype(int); g = np.random.default_rng(15).random(80)[i]; n = noise(9, 1, 5); p.put(b, '3a2830'); p.put(b & (g > .6), '46303a'); p.put(b & (g < .25), '30212c'); p.put(b & (np.floor((x + 40) * D) % 46 < 2), '20161f'); p.put(b & (n > .84), '2c1e28')
    t = (x > -20.6) & (x < 24.9) & (y > 15.4) & (y < 17.); p.put(t, '6a4a34'); p.put(t & (y > 16.7), 'c09a62'); p.put(t & (y < 15.8), '38262c'); s = b & (y > 14.2) & ~t; p.put(s, '20161f')
def spines(p, x, y):                                     # x, y: where every dot is, counted from the middle of the passage. The books from outside, as they stand on their shelf
    yy = w.yy; r = np.random.default_rng(4)
    k = np.random.default_rng(6).random(w.W + 40); wob = (3 * np.sin(yy / 70.) + 2 * np.sin(yy / 23. + 1)).astype(int); leafs = k[np.clip(w.xx + wob, 0, w.W + 39)]
    for i, (l, W_, top, c, kind) in enumerate(TOMES):
        c, cd, cl = SKIN[c]; u = (x - l) / W_
        if i == 0: b = (u >= 0) & (u < 1) & (y < top - .5) & (y > -9.2); p.put(b, 'b89a62'); p.put(b & (leafs > .55), 'cdb27c'); p.put(b & (leafs > .82), 'e0ca98'); p.put(b & (leafs < .22), '8c6c44'); p.put(b & (leafs < .08), '4c3a3c'); q = (u >= 0) & (u < 1) & (y < top) & (y > -9.4) & ((u > .9) | (y > top - .5)); p.put(q, c); p.put(q & (u > .96), cd); p.put(q & (y > top - .14), cl); p.put(q & ((1 - u) * W_ * D < 2), '1c1220'); continue
        b = (u >= 0) & (u < 1) & (y < top - .5 * np.abs(u - .5) ** 2 * 4) & (y > -9.4); p.put(b, c); p.put(b & (u > .70), cd); p.put(b & (u > .13) & (u < .24), cl); p.put(b & ((u * W_ * D < 1) | ((1 - u) * W_ * D < 2)), '1c1220'); n = noise(13, 2, i + 40); p.put(b & (n > .82), cd); p.put(b & (u > .13) & (u < .22) & (n < .4), c)
        for v in (top - 1.6, top - 3.1, -5.2, -6.6): q = b & (np.abs(y - v) < .22); p.put(q, 'd6992a'); p.put(q & (y > v + .12), 'f4d470'); p.put(q & (y < v - .14), '8c561c'); p.put(q & (u > .72), '8c561c')
        cx, cy = l + W_ / 2, top - 5.2
        if kind == 0: q = b & (np.abs(x - cx) < W_ * .30) & (np.abs(y - cy) < 1.1); p.put(q, 'e8d5a8'); p.put(q & (np.abs(y - cy) < .8) & (np.floor(y * 3.2) % 2 == 0) & (np.abs(x - cx) < W_ * .22), '6a4e3c')
        elif kind == 1: a_ = np.hypot(x - cx, y - cy); t = np.arctan2(y - cy, x - cx); p.put(b & (a_ < 1.0 + .45 * np.cos(t * 8)), 'd6992a'); p.put(b & (a_ < .5), 'f4d470')
        else: [p.put(b & (np.abs(x - cx) + np.abs(y - cy - k) * 1.2 < .75), 'd6992a') for k in (-1.4, 0, 1.4)]
def shelf(p, x, y, chains=True):                         # the plank under them, and what it hangs on
    b = (x > -21.4) & (x < 26.4) & (y <= -9.2) & (y > -10.8); p.put(b, '6a4a34'); p.put(b & (y > -9.5), 'c09a62'); p.put(b & (y < -10.4), '38262c'); p.put(b & (noise(40, 1, 3) > .7) & (y < -9.6), '58392c'); [p.put(b & (np.abs(x - v) < .45), '9a7a3c') for v in (-20.6, 25.5)]
def tops(p): x, y = (w.xx + .5) / D - 26, 17.5 - (w.yy + .5) / D; cabinet(p, x, y); spines(p, x, y)       # what of it is higher than the picture of the passage
