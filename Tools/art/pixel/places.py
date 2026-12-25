# Rooms that are drawn as places (stage.py) and laid into the world: one picture behind him with the light in it, one in front of him.
#   py -3 places.py Emberfall          -> Assets/Sprites/Pixel/World/<Region>/p_*.png and the list in Tools/art/pixel/places_<Region>.json
import sys, os, json; sys.path.insert(0, 'Tools/art/pixel')
from stage import *
U = 16; ROOT = 'Assets/Sprites/Pixel/World'
def noise0(s, k, seed, x): return s.noise(k, 2, seed)[0, np.clip(np.asarray(x) + s.ox, 0, s.w - 1).astype(int)]

# ---------- Emberfall, THE FIRST HEARTH: what is left of a hall of the mourners. The fire is the only warm thing; the great dead tree stands behind it in the fog.
# 0,0 lies at 44.1875 / 23.6875 in the world, the floor on row 299 (y = 5). It goes from x = 27, where the great shaft ends, to x = 92, where the floor breaks off. Rock: over the passage from y = 16, over the hall from y = 25, on the right from y = 20.
def first_hearth():
    IN, OUT = 48, 40; W, H, ox, oy, F = 1040 + IN + OUT, 520, 275 + IN, 60, 299; HX = 301; s = Stage(W, H, 5, ox, oy); xx, yy = s.xx, s.yy; L, R0, T, B = -275, 765, -oy, H - oy      # IN, OUT: so far its broken edges reach over the ground of the neighbours
    wall = s.box(L, T, 700, F); n = s.noise(38, 3, 2); broken = yy < -16 + 215 * np.clip((xx - 336) / 236, 0, 1) ** .85 + np.round(30 * (n - .5) / 7) * 7; wall &= ~broken
    bays = ((150, 236, 176), (252, 352, 150), (368, 454, 176), (470, 556, 184))
    for a, b, y in bays: hole, d, _ = s.arch(a, b, y, 1.15); wall &= ~(hole | s.box(a, y, b, F))
    wall &= xx < 566; s.bricks(wall, 'wall', .27, seed=4)
    for a, b, y in bays: s.ring(a, b, y, keep=wall | (s.k < 0) & ~broken, base=.40)
    low = s.box(150, F - 30, 236, F) | s.box(368, F - 26, 454, F) & (yy > F - 26 + np.where(np.abs(xx - 411) < 24, 0, 12 * s.noise(9, 1, 3))); s.bricks(low, 'wall', .24, 13, 6, .4, 9); s.add(low & ~np.roll(low, 1, 0), .20)
    for x, y, t in ((143, 168, 1), (244, 142, 1), (360, 142, 1), (462, 168, 1), (562, 214, 0)): s.column(x, y, F - 3, 15, base=.40, top=bool(t))
    s.mourner(193, F - 30, 62, 1); s.mourner(411, F - 26, 62, -1)
    for x, y1 in ((208, 74), (338, 52), (428, 96)): s.chain(x, T, y1); s.cage(x, y1 + 4, full=x != 338)
    ban = s.poly([(352, 172), (369, 172), (369, 232), (365, 224), (361, 240), (357, 226), (352, 234)]); s.put(ban, 'cloth', np.where(xx < 357, .56, np.where(xx < 364, .44, .30))); s.add(ban & (yy < 175), .14); s.put(s.box(349, 170, 373, 172), 'iron', .5)
    # the way in: a low passage under the rock, held up by three arches, each with something in it
    pas = s.box(L, 118, 141, F)
    ways = ((-238, -164, 200), (-150, -76, 200), (-62, 12, 200))
    for a, b, y in ways: hole, d, _ = s.arch(a, b, y, 1.1); pas &= ~(hole | s.box(a, y, b, F - 22))
    s.bricks(pas, 'wall', .27, seed=8)
    for a, b, y in ways: s.ring(a, b, y, 1.1, base=.38); s.put(s.box(a, F - 23, b, F - 20), 'wall', .42)
    for x in (-245, -157, -69, 26): s.column(x, 186, F - 3, 13, base=.38)
    step = np.round(s.noise(8, 1, 12) * 3) / 3; jag = s.box(L - 22, 120, L + 6, F) & (xx > L - 4 - 14 * step * np.clip((yy - 150) / 150, .25, 1)); s.bricks(jag, 'wall', .36, seed=11); s.add(jag & ~np.roll(jag, 1, 1), .22)
    s.column(L + 9, 132, F - 3, 26, base=.46); s.put(s.box(L - 16, 124, L + 36, 134), 'wall', .46); s.add(s.box(L - 16, 124, L + 36, 126), .20); s.add(s.box(L - 16, 132, L + 36, 134), -.18); s.add(s.box(L + 20, 124, L + 36, 134), -.10)      # the mouth of the passage
    left = s.box(L - IN, T, 141, 126) & (xx > L - 6 - 40 * np.round(s.noise(26, 2, 14)[:, :1] * 9) / 9 * np.clip((132 - yy) / 90, .2, 1)); left &= ~((yy > 104 + 14 * s.noise(13, 2, 6)) | (xx > 134 + 6 * s.noise(9, 1, 6))); s.mass(left, .20)
    roof = (s.box(130, T, R0 + OUT, -21) | s.box(685, T, R0 + OUT, 59)) & (xx < R0 + 4 + 34 * np.round(s.noise(22, 2, 15)[:, :1] * 9) / 9) & ~((yy > -35 + 14 * s.noise(13, 2, 8)) & (xx < 680)) & ~((yy > 40 + 20 * s.noise(15, 2, 8)) | (xx < 693 - 9 * s.noise(9, 1, 7)) & (yy > -30)); s.mass(roof, .16, seed=6)
    def tree(X, k, seed):
        P = lambda *p: [(X + (a - 604) * k, F + 7 + (b - 306) * abs(k)) for a, b in p]; kk = abs(k); s.limb(P((612, 306), (604, 262), (609, 214), (598, 168), (603, 120), (590, 78)), 11 * kk, 3 * kk, 'root', .30, .0, 3, 6 + seed)
        for pts, a in ((P((606, 208), (582, 186), (560, 182), (536, 164)), 4), (P((600, 160), (622, 138), (630, 110)), 4), (P((602, 128), (578, 108), (570, 84), (548, 70)), 3), (P((612, 292), (586, 300), (560, 302)), 5), (P((612, 290), (640, 304)), 6)): s.limb(pts, a * kk, 1, 'root', .30, .0, 5, int(a + len(pts) + seed))
    tree(604, 1., 0); tree(716, -.86, 3); q = s.k == NAMES.index('root'); s.add(q & ~np.roll(q, 2, 1), .24); s.add(q & ~np.roll(q, -3, 1), -.14); s.add(q & (s.noise(5, 1, 7) > .8), -.08)
    s.floor(L - 30, R0, F, drop=B - F); rag = np.random.default_rng(16).random(s.h // 13 + 2)[(yy + oy + 3 * (xx // 7 % 2)) // 13]; far = (xx < L - 6 - 20 * rag * np.clip((yy - F) / 40, .4, 1)) & (yy > F + 5) | (xx < L - 18 - 12 * s.noise(5, 1, 17)[:, :1]) & (yy > F - 7); s.k[far] = -1; s.t[far] = 0      # its last stones lie on the neighbour's ground
    cliff = s.box(R0 - 9, F + 4, R0 + OUT, B) & (xx < R0 - 3 + 13 * np.round(s.noise(13, 2, 18)[:, :1] * 6) / 6); s.mass(cliff, .20, seed=9); s.add(cliff & ~np.roll(cliff, -1, 1), .20); s.add(s.box(R0 - 2, F - 3, R0, F + 5), -.22)
    for x, k, w, seed in ((566, 9, 40, 2), (462, 5, 18, 5), (108, 6, 22, 7), (-30, 5, 20, 3), (738, 6, 22, 4), (-200, 5, 22, 6), (L - 8, 9, 30, 9), (R0 - 14, 5, 16, 11)): s.rubble(x, F - 1, k, w, 'wall', seed)
    for x, w in ((566, 34), (300, 40), (128, 20), (420, 22), (690, 44), (-90, 40), (-210, 30)): ash = (yy < F + 3) & (yy > F - 5 * np.clip(1 - ((xx - x) / w) ** 2, 0, 1) + 1) & (np.abs(xx - x) < w); s.put(ash, 'slab', .60)
    for x, y, h in ((660, F - 3, 74), (752, F - 3, 34)): s.column(x, y - h, y, 15, base=.36, top=False)
    s.put(s.box(78, F - 5, 114, F - 1), 'slab', .42); s.add(s.box(78, F - 5, 114, F - 4), .22)
    for x, h in ((84, 5), (90, 9), (96, 7), (101, 4), (107, 6)): c = s.box(x, F - 5 - h, x + 3, F - 4); s.put(c, 'slab', .80); s.add(c & (xx == x + 2), -.2); s.put(s.box(x + 1, F - 7 - h, x + 2, F - 5 - h), 'iron', .3)
    for x, h in ((-116, 6), (-111, 9), (-104, 5), (-206, 7), (-199, 5)): c = s.box(x, F - 23 - h, x + 3, F - 22); s.put(c, 'slab', .80); s.add(c & (xx == x + 2), -.2)
    # the light: a pale sky on the right, the fire, the candles
    sky = np.clip((xx - 330) / 260, 0, 1) * np.clip((F + 10 - yy) / 90, 0, 1) * .20; sun = pool(s, 330, 118, 250); can = np.maximum(pool(s, 96, F - 16, 78, 1.1), .9 * np.maximum(pool(s, -110, F - 32, 66), pool(s, -202, F - 32, 60))); fire = pool(s, HX, F - 26, 205, 1.12); near = pool(s, HX, F - 16, 92)
    out = np.clip(1 - np.abs(xx - L) / 150, 0, 1) * np.clip((yy - 60) / 120, 0, 1); light = .62 + .16 * (xx < 141) * (yy > 118) + .42 * out + sky + .80 * can + .42 * sun * (yy < F - 20) + .92 * fire ** 1.25 + .55 * near; light = np.round(light * 9) / 9; c, on = s.done(light, np.maximum(fire * 1.25, can))
    # in front of him: black things that grow in from below and hang down from above. Never where he fights, never higher than his knee
    f = Stage(W, H, 9, ox, oy)
    for pts, a, b, tw, sd in (([(L - 20, -40), (-60, -18), (60, 4), (150, 14), (235, -8), (300, -60)], 26, 5, 8, 1), ([(R0, 50), (690, 40), (610, 10), (540, 14), (480, -8), (430, -50)], 13, 3, 14, 4)): f.limb(pts, a, b, twigs=tw, seed=sd)
    for x, a, b in ((40, 74, 22), (-20, 60, 34), (-150, 70, 26), (600, 70, 22), (700, 60, 34), (330, 130, 7), (-240, 50, 30)): m = (((f.xx - x) / a) ** 2 + ((f.yy - 366) / b) ** 2 + .5 * (f.noise(9, 2, 4) - .5)) < 1; f.put(m, 'front', .30); f.add(m & ~np.roll(m, 1, 0), .22)
    f.put(f.box(L + 6, 362, R0 - 8, B), 'front', .10); r = f.r
    for x in list(range(-270, 130, 5)) + list(range(510, 760, 5)): h = r.uniform(6, 30) * (.4 + float(noise0(f, 40, 2, x))); y = 356; f.put(f.line([(x, y), (x + 2, y - h * .5), (x + 7, y - h)]), 'front', .38)
    fc, fo = f.done(np.ones((H, W))); return dict(back=(c, on), front=(fc, fo), x=707 - ox, y=379 + oy, w=W, h=H, clear=(IN, OUT))      # x, y: the upper left corner in dots of the world
PLACES = dict(Emberfall=dict(hearth=first_hearth))
def save(region):
    o = f'{ROOT}/{region}'; lst = []; [os.remove(f'{o}/{f}') for f in os.listdir(o) if f.startswith('p_') and f.endswith('.png')]
    for name, f in PLACES[region].items():
        q = f()
        for layer, order in (('back', -9), ('front', 30)): c, on = q[layer]; n = f'p_{name}_{layer}'; Image.fromarray(np.dstack([np.clip(np.round(c), 0, 255), on * 255]).astype('u1')).save(f'{o}/{n}.png', optimize=True); a, b = q['clear']; lst.append(dict(name=n, at=[q['x'] / U, (q['y'] - q['h']) / U, q['w'] / U, q['h'] / U], order=order, clear=[(q['x'] + a) / U, (q['y'] - q['h']) / U, (q['w'] - a - b) / U, q['h'] / U]))
        print(name, q['w'], q['h'], flush=True)
    json.dump(dict(places=lst), open(f'Tools/art/pixel/places_{region}.json', 'w'))
if __name__ == '__main__': save(sys.argv[1])
