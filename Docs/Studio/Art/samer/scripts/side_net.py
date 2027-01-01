# THE UPRIGHT NET: here the ground ends.   python3 side_net.py -> Town/side_net.png, side_net_top.png, side_net_foot.png, and side_net_look.png
import sys; sys.dont_write_bytecode = True
from town2 import *                                      # only its palette and its sheet of dots; nothing is written by this
import reals_view as V; from view import at, figure, load
def weave(s, y0=0):                                      # the same small knotted meshes as the nets he stands on, but slack and close, between two hanging ropes that swing in and out. Runs on for ever in steps of 64
    y = (s.yy - y0) % 64; x = s.xx; w_ = np.round(1.1 * np.sin(y * np.pi / 32)).astype(int); L = 1 + np.maximum(w_, 0); R = 14 + np.minimum(np.round(1.1 * np.sin(y * np.pi / 32 + 2)).astype(int), 0); ins = (x >= L) & (x <= R); u = x - 7 + np.round(.9 * np.sin(y * np.pi / 16)).astype(int)
    for sg, c in ((1, 1), (-1, 1)): s.put(ins & ((u + sg * y) % 8 == 0), c)
    for dx, dy in ((0, 0), (4, 4)): q = ((u - dx + 4) % 8 - 4, (y - dy + 4) % 8 - 4); k = ins & ((np.abs(q[0] + .5) < 1) & (np.abs(q[1] + .5) < 1)); s.put(k, 1); s.put(k & (q[0] < 0) & (q[1] <= 0), 5)
    for E_, o in ((L, 0), (R, 3)): b = (x >= E_ - 1) & (x <= E_ + 1); s.put(b, 0); m = x == E_; s.put(m, 1); s.put(m & ((y + o) % 8 < 5), 3); s.put(m & ((y + o) % 8 == 0), 4)
def tile(): s = P(16, 64); weave(s); return s
def top():                                               # 16 x 32: a rope (8 dots of it go into the wood), an iron eye, and the net gathered on a rope that hangs through. The last row runs on into the tile
    s = P(16, 32); weave(s, 32); x, y = s.xx, s.yy; sag = np.round(18 + 3 * (1 - ((x - 7.5) / 7.5) ** 2)); s.a[y < sag] = -1
    for a, b in (((7, 12), (2, 19)), ((8, 12), (13, 19))): s.line([a, b], 0, 3); s.line([a, b], 3, 1)
    b = (y >= sag - 1) & (y < sag + 3); s.put(b, 0); q = (y >= sag) & (y < sag + 2); s.put(q, 2); s.put(q & ((x + y) % 5 < 3), 4)
    for a in (1, 13): z = (np.abs(x - a - .5) < 2) & (np.abs(y - 19) < 3); s.put(z, 0); s.put((np.abs(x - a - .5) < 1) & (np.abs(y - 19) < 2), 4)
    z = (np.abs(x - 7.5) < 2) & (y < 9); s.put(z, 0); z = (x == 7) & (y < 9); s.put(z, 3); s.put(z & (y % 6 > 3), 1); s.put((x == 8) & ((y + 3) % 6 < 2) & (y < 9), 2)
    r = np.hypot(x - 7.5, y - 11); s.put(r < 4.4, 0); s.put(r < 3.4, 17); s.put((r < 3.4) & (x + y < 18), 19); s.put(r < 1.6, 0)
    return s
def foot():                                              # 16 x 16: gathered on one thick rope, and loose ends go down from it. Tied round a net, or hanging in the air: both are right
    s = P(16, 16); x, y = s.xx, s.yy; g = np.round(2 * (1 - ((x - 7.5) / 7.5) ** 2)); v = y - g; b = (v >= 0) & (v < 5); s.put(b, 0); q = (v > 0) & (v < 4); s.put(q, 2); s.put(q & ((x + y) % 6 < 3), 3); s.put(q & (v == 1) & ((x + y) % 6 < 3), 4)
    for p in ([(2, 5), (1, 9), (3, 13)], [(7, 7), (8, 11), (7, 15)], [(13, 5), (14, 8), (12, 12)]): m = s.S(sp(p, 6), 2); s.put(m & (s.a < 0), 1); s.put(s.S(sp(p, 6), 1) & (y > 6), 3); e = p[-1]; s.put((np.abs(x - e[0]) < 2) & (np.abs(y - e[1] + 2) < 2) & (y > 7), 0); s.put((np.abs(x - e[0]) < 1) & (np.abs(y - e[1] + 2) < 2) & (y > 7), 4)
    return s
def column(H):                                           # the top, the tile laid from under it downwards and cut where it must, the foot over its end
    t, m, f = (q.image() for q in (top(), tile(), foot())); o = Image.new('RGBA', (16, H)); [o.paste(m, (0, y)) for y in range(32, H - 10, 64)]; c = Image.new('RGBA', (16, 16)); o.paste(c, (0, H - 13)); o.paste(t, (0, 0), t); o.paste(f, (0, H - 16), f); return o
def look():
    sc = lambda eye, x, y0, y1, hero, flip=False: (lambda v: (at(v, column(round((y1 - y0) * 16) + 8), eye, x - .5, y0), figure(v, 'Hero', 'idle_0', eye, *hero, flip=flip), v)[2])(V.scene(eye).convert('RGBA')).convert('RGB')
    S = [sc((38, 11.5), 34, 7.5, 13, (35.6, 6.9), True), sc((121, 13), 125, 9, 57.8, (119.7, 8.9)), sc((119, 43), 125, 9, 57.8, (122, 40.5)), sc((119, 53), 125, 9, 57.8, (122, 50.5))]
    o = Image.new('RGB', (1290, 1100), (18, 16, 20)); [o.paste(v, (i % 2 * 645, i // 2 * 365)) for i, v in enumerate(S)]
    for i, (v, b) in enumerate(((S[0], (190, 130, 330, 250)), (S[1], (300, 130, 440, 250)), (S[3], (300, 90, 440, 210)))): o.paste(v.crop(b).resize((420, 360), 0), (i * 430, 735))
    o.save(f'{os.path.dirname(OUT)}/side_net_look.png')
if __name__ == '__main__':
    for n, q in (('side_net', tile()), ('side_net_top', top()), ('side_net_foot', foot())): q.image().save(f'{OUT}/{n}.png', optimize=True)
    a = tile().a; b = P(16, 192); weave(b); assert (np.concatenate([a] * 3) == b.a).all(); q = P(16, 400); weave(q, 32); assert (np.asarray(column(400))[26:380] == np.asarray(q.image())[26:380]).all(); print('no seam: tile on tile, top on tile'); look()
