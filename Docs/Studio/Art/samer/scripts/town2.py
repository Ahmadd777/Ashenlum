# ONE PALETTE FOR THE REST OF THE TOWN: ropes, planks, wheels, the scales, the small things.   python3 town2.py   -> Town/*.png
import glob, json
from branch import *
HOUSE = '1b0f16 43282b 74503f 8c6348 a87d57 c69a66 dcae6c 87434a a85a58 c9b896 f0a848 ffdc8c 7c4b42 99594a b56d55 d09570'.split()           # as in town.py of this folder
H2 = HOUSE + '2a2530 5b5156 7f7473 a79b92 fff3d0 b8303a 7d1f30'.split()           # 16-19 iron, 20 the palest rope, 21 22 the red cloth
def old(n): return np.asarray(Image.open(f'{OLD}{n}.png').convert('RGBA'))[..., 3] > 0
def P(w_, h): return Dots(w_, h, H2, None, False)
def done(s, n, mask=None):
    if mask is not None: assert (s.a[mask] >= 0).all(), (n, 'holes', int((s.a[mask] < 0).sum())); s.a[~mask] = -1
    assert s.a.shape == old(n).shape if os.path.exists(f'{OLD}{n}.png') else True, n; s.image().save(f'{OUT}/{n}.png', optimize=True)
def twine(s, m, c=None):                                 # two strands laid round each other: dark, and the side that has the light
    s.put(m, 0); return m
def cord(s, a, b, w_=3):                                 # a rope between two points, strands across it
    q = along([a, b], 1.); v = A(b, float) - A(a, float); horizontal = abs(v[0]) > abs(v[1])
    for i, (x, y) in enumerate(q):
        x, y = round(x), round(y)
        for j in range(w_): X, Y = (x, y - w_ // 2 + j) if horizontal else (x - w_ // 2 + j, y); k = (i + j * 2) % 6; c = 0 if j in (0, w_ - 1) and w_ > 3 else (4 if k < 2 else 2 if k < 5 else 1); 0 <= X < s.w and 0 <= Y < s.h and s.a.__setitem__((Y, X), c)
def ropes():
    for n in sorted({os.path.basename(f)[:-4] for f in glob.glob(f'{OLD}hang_*.png') + glob.glob('/tmp/tr/Assets/Sprites/Pixel/Places/Town/hang_*.png')}):
        L = int(n[5:]); s = P(3, L); y = np.arange(L)[:, None]; s.a[:] = 0; s.a[:, :1] = np.where(y % 6 < 4, 3, 1); s.a[:, 1:2] = np.where((y + 3) % 6 < 2, 2, 0); s.image().save(f'{OUT}/{n}.png', optimize=True)
    s = P(2, 16); s.a[:] = 0; y = np.arange(16); s.a[:, 0] = np.where(y % 4 < 2, 3, 1); done(s, 'rope')
def strips():
    m = old('strip_bridge'); s = P(20, 25); s.put(m, 0)
    for i, (c, l) in enumerate(((3, 6), (4, 6), (3, 5), (2, 6))): x = i * 5; b = m & (s.xx >= x) & (s.xx < x + 4) & (s.yy >= 20); s.put(b, c); s.put(b & (s.yy == 20), l); s.put(b & (s.yy == 21) & (s.xx < x + 3), min(5, c + 1)); s.put(b & (s.yy == 24), 1)
    s.put(m & (s.yy == 22) & (s.xx % 5 == 4), 9); s.put(m & (s.yy == 0), 3); s.put(m & (s.yy == 0) & (s.xx % 4 == 3), 1); s.put(m & (s.yy == 1), 0); s.put(m & (s.xx == 2) & (s.yy < 20), 1); s.put(m & (s.xx == 2) & (s.yy % 4 == 2) & (s.yy > 1) & (s.yy < 20), 2); done(s, 'strip_bridge', m)
    m = old('strip_net'); s = P(24, 27); s.put(m, 2); s.put(m & (s.yy < 9), 3); s.put(m & (s.yy > 17), 1); s.put(m & (s.yy < 3), 0); s.put(m & (s.yy == 0), 6); s.put(m & (s.yy == 1), 3); s.put(m & (s.yy == 1) & (s.xx % 4 == 3), 1); [s.put(m & (np.abs(s.xx - a) < 2) & (np.abs(s.yy - b) < 2), 4) for a, b in ((0, 12), (24, 12), (6, 6), (6, 18))]; [s.put(m & (s.xx == a) & (s.yy == b - 1), 6) for a, b in ((0, 12), (6, 6), (6, 18))]; done(s, 'strip_net', m)
def small():
    m = old('hook'); s = P(10, 14); r = np.hypot(s.xx - 4.5, s.yy - 6); s.put(m, 0); s.put(m & (r < 3.5), 3); s.put(m & (r < 3.5) & (s.xx + s.yy < 10), 5); s.put(m & (r < 3.5) & (s.xx + s.yy > 13), 2); s.put(m & (r < 1.6), 0); done(s, 'hook', m)
    for t in (1, 0):                                     # THE KNOT. The palest rope in the whole town, tied with the one clean red
        s = P(23, 36); cord(s, (11, 0), (11, 12)); [s.a.__setitem__((slice(0, 12), x), 0) for x in (9, 13)]
        if t:
            s.stroke([(8, 24), (6, 29), (7, 35)], 4, 0); s.stroke([(14, 24), (16, 28), (15, 34)], 4, 0); s.stroke([(8, 24), (6, 29), (7, 34)], 2, 20); s.stroke([(14, 24), (16, 28), (15, 33)], 2, 11)
            b = s.O(11.5, 18, 10.4, 8.8); s.put(b, 0); k = s.O(11.5, 18, 9.2, 7.6); s.put(k, 11)
            for o in (-12, -6, 0, 6, 12): q = np.abs((s.xx - 11.5) * .8 + (s.yy - 18) - o) < 1.9; s.put(k & q, 20); s.put(k & s.move(k & q, 0, 2) & ~q, 10); s.put(k & (np.abs((s.xx - 11.5) * .8 + (s.yy - 18) - o - 3.4) < .6), 2)
            s.put(k & (s.xx > 17), 4); g = (np.abs(s.yy - 18 - np.round((s.xx - 11.5) * -.12)) < 2.3) & b; s.put(g, 22); s.put(g & (np.abs(s.yy - 17.4 - np.round((s.xx - 11.5) * -.12)) < 1.4), 21); s.put(g & (s.xx < 9) & (s.yy == 17), 8)
            q = s.M([(17, 19), (22, 23), (20, 25), (22, 29), (18, 26), (15, 20)]); s.put(q, 21); s.put(q & (s.xx > 19), 22)
        else: [(s.stroke(sp(p, 5), 4, 0), s.stroke(sp(p, 5), 2, c)) for p, c in (([(11, 11), (7, 15), (5, 22)], 20), ([(11, 11), (16, 15), (17, 20)], 11), ([(11, 11), (12, 17), (11, 26)], 20))]; s.put((s.yy >= 11) & (s.yy < 14) & (np.abs(s.xx - 11) < 3), 22)
        done(s, 'knot_tied' if t else 'knot_loose')
    m = old('iron'); s = P(25, 23); s.put(m, 16); r = m & (s.yy < 7); s.put(r, 17); s.put(r & (s.yy < 2), 19); s.put(r & (s.xx < 11), 18); b = m & (s.yy >= 7); s.put(b & (s.xx < 11 - (s.yy - 7) * .25), 17); s.put(b & ~s.move(b, 1, 0), 19); s.put(b & (s.yy == 7), 18); s.put(b & (s.yy == 21), 0); s.put(b & (np.abs(s.xx - 13) < 2) & (s.yy > 11) & (s.yy < 18), 10); s.put(b & (s.xx == 14) & (s.yy > 11) & (s.yy < 18), 2); s.put(b & (s.xx == 19) & (s.yy > 14) & (s.yy < 18), 7); done(s, 'iron', m)
    m = old('jar'); s = P(28, 36); s.put(m, 13); u = s.xx - 14; b = m & (s.yy >= 9); s.put(b & (u < -3), 14); s.put(b & (u < -8) & (s.yy > 13) & (s.yy < 28), 15); s.put(b & (u > 4), 12); s.put(b & (u > 9), 1); s.put(b & (s.yy > 31), 12); [s.put(b & (s.yy == y + (np.abs(u) < 6)), 12) for y in (16, 21)]; q = b & (s.yy > 17) & (s.yy < 21) & (s.xx % 6 < 3) & (u < 7); s.put(q, 15)
    r = m & (s.yy >= 5) & (s.yy < 9); s.put(r, 14); s.put(r & (s.yy == 5), 15); s.put(r & (s.yy == 8), 1); c = m & (s.yy < 5); s.put(c, 9); s.put(c & (s.xx % 4 == 1), 4); s.put(c & (s.yy == 4), 3); s.line([(20, 9), (17, 14), (21, 19), (19, 23)], 0, 1, b); done(s, 'jar', m)
    for i in range(3): m = old(f'shard_{i}'); s = P(9, 8); s.put(m, 13); s.put(m & ~s.move(m, 0, 1), 15); s.put(m & ~s.move(m, 0, -1), 1); done(s, f'shard_{i}', m)
def wheels():
    for i in range(4):
        m = old(f'wheel_{i}'); s = P(36, 36); x, y = s.xx - 17.5, s.yy - 17.5; r = np.hypot(x, y); an = np.arctan2(y, x); s.put(m, 0); g = m & (r < 16.4) & (r > 11); s.put(g, 3); s.put(g & (x + y < -7), 4); s.put(g & (x + y > 9), 2); s.put(m & (np.abs(r - 14) < .8), 1); s.put(g & (r > 15.3) & (x + y < 0), 5)
        ph = i * np.pi / 6; [s.put(g & (np.abs(((an - ph - k * 2.0944 + np.pi) % (2 * np.pi)) - np.pi) < .05), 0) for k in (.5, 1.5, 2.5)]
        for k in range(3):
            a = ph + k * 2.0944; d = x * np.cos(a) + y * np.sin(a); e = -x * np.sin(a) + y * np.cos(a); q = m & (d > 2) & (d < 12.4) & (np.abs(e) < 2); s.put(q, 3); s.put(q & (np.where(np.cos(a) > 0, e, -e) < -.6), 5); s.put(m & (np.hypot(d - 13.6, e) < 1.3), 17)
        s.put(m & (r < 5), 0); s.put(m & (r < 4), 17); s.put(m & (r < 4) & (x + y < -1), 19); s.put(m & (r < 1.6), 0); s.put(m & (s.a == -1), 0); done(s, f'wheel_{i}', m)
def scales():
    m = old('pan'); s = P(220, 28); u = (s.xx - 110) / 104.; s.put(m, 3); s.put(m & (u < -.35), 4); s.put(m & (u > .4), 2); loc = s.a.copy(); dep = np.round(5 * (1 - np.clip(u * u, 0, 1)))           # straw laid round and round, as on the houses
    for j, y in enumerate(range(2, 30, 5)): v = s.yy - y - dep; s.put(m & (v == 0), 1); k = m & (v == 1) & (u < .3) & (((s.xx + j * 17) // 23) % 4 > 0); s.a[k] = np.minimum(5, loc[k] + 1); k = m & (v > 1) & (v < 5) & ((s.xx + v * 2 + j * 7) % 15 < 2); s.a[k] = np.maximum(1, loc[k] - 1)
    b = m & ~s.move(m, 0, -1) & (s.yy > 6); s.put(b, 0); s.put(m & ~s.move(m, 0, -2) & (s.yy > 6) & ~b, 1); r = m & (s.yy < 5); s.put(r, 4); s.put(r & (s.yy == 0), 6); s.put(r & (s.yy == 1), 5); s.put(r & (s.yy == 4), 1); s.put(r & (s.yy > 0) & (s.yy < 4) & ((s.xx + s.yy) % 11 < 2), 2)
    for c in (30, 70, 150, 190): q = m & (np.abs(s.xx - c) < 3) & (s.yy < 11); s.put(q, 7); s.put(q & (s.xx < c - 1), 8); s.put(q & (s.yy == 10), 0)
    q = m & (np.abs(s.xx - 110) < 3) & (s.yy < 12); s.put(q, 9); s.put(q & (s.xx < 109), 20); s.put(q & (s.yy == 11), 2); done(s, 'pan', m)
    m = old('pan_ropes'); s = P(220, 98); s.put(m, 0); mid = s.move(m, 1, 0) & s.move(m, -1, 0) & m & (s.yy > 9); s.put(mid, 2); s.put(mid & (s.yy % 6 < 3), 4); thin = m & ~(np.abs(np.abs(s.xx - 110) - 6 - 94 * s.yy / 97.) < 4) & (s.yy > 9); s.put(thin, 1); s.put(thin & (s.yy % 6 < 2), 2); r = np.hypot(s.xx - 110, s.yy - 4); s.put(m & (r < 5), 17); s.put(m & (r < 5) & (s.xx + s.yy < 112), 19); s.put(m & (r < 2), 0); done(s, 'pan_ropes', m)
    m = old('gate'); s = P(20, 304); s.put(m, 2); k = ((s.xx + s.yy) % 12 < 2) & m; s.put(k, 3); s.put(k & (s.xx < 10), 4); s.put(m & ((np.abs(s.xx - 1.5) < 1.5) | (np.abs(s.xx - 18) < 1.5)), 0); s.put(m & (s.xx == 1) & (s.yy % 6 < 4), 3); s.put(m & (s.xx == 18) & (s.yy % 6 < 4), 2)
    for y in (3, 300): r = np.hypot(s.xx - 9.5, s.yy - y); s.put(m & (r < 4), 17); s.put(m & (r < 4) & (s.xx < 9), 19); s.put(m & (r < 1.5), 0)
    done(s, 'gate', m)
    m = old('way_rope'); s = P(17, 232); s.put(m, 0); y = s.yy; c = np.round(8 + 1.2 * np.sin(y / 19.)); s.put(m & (s.xx == c - 1), 3); s.put(m & (s.xx == c - 1) & (y % 5 < 2), 5); s.put(m & (s.xx == c) & (y % 5 == 3), 3)
    for y0 in range(26, 232, 34): k = m & (np.abs(y - y0) < 3) & (np.abs(s.xx - 8) < 5); s.put(k, 4); s.put(k & (y == y0 - 2), 6); s.put(k & ((s.xx + y) % 4 == 0), 2); s.put(m & (np.abs(y - y0 - 3) < 1) & (np.abs(s.xx - 8) < 5), 0)
    done(s, 'way_rope', m)
if __name__ == '__main__': ropes(); strips(); small(); wheels(); scales(); print(len(os.listdir(OUT)), 'files')
