# THE LAST OF THE LIFT: a fence behind the knot, the weight at the top, and carrion for the vulture.   python3 lift4.py -> lift/lift_fence*.png, *_far.png, lift.json, look4.png, carrion/
import sys; sys.dont_write_bytecode = True
import lift3 as T; from lift3 import *
CA = f'{ART}/carrion'; G = {n: np.asarray(Image.open(p).convert('RGB'))[2::4, 2::4] for n, p in dict(up='/root/tg/tongue/lift_up.png', k3='/root/real4/Docs/Studio/Test/real_screens_4/k_3.png', br='/root/tg/tongue/br_009.png').items()}
FW, FH = 18, 78
def fence():                                             # an old net on one cord: two sticks hold it open, a third of its meshes are gone
    s = P(FW, FH); x, y = s.xx, s.yy; c = FW // 2; box(s, c - 1, 0, c + 1, 3, B0); s.line([(c - 1, 2), (1, 10)], K); s.line([(c, 2), (FW - 2, 10)], K)
    m = (y > 11) & (y < 73) & (x > 1) & (x < FW - 2); net = m & (((x + y) % 7 == 0) | ((x - y) % 7 == 0)); hole = ((x - 12) ** 2 / 14 + (y - 27) ** 2 / 30 < 1) | ((x - 5) ** 2 / 9 + (y - 54) ** 2 / 26 < 1); s.put(net & ~hole, B0); s.put(net & ~hole & ((x + y) % 7 == 0) & ((x - y) % 7 == 0), B2)
    for e in (1, FW - 2): s.put((x == e) & (y > 10) & (y < 74), K)
    for a in (10, 42, 73): box(s, 0, a, FW, a + 2, K); box(s, 1, a, FW - 1, a + 1, B1)
    for a, l in ((3, 3), (8, 2), (14, 3)): box(s, a, 75, a + 1, 75 + l, B0)
    return s
def frope(): s = P(2, 16); box(s, 0, 0, 2, 16, K); s.put((s.xx == 1) & (s.yy % 4 < 2), B1); return s
def far(im):                                             # the same thing seen through the ash: four dark tones of the far huts
    a = np.asarray(im).copy(); l = a[..., :3].astype(int).mean(-1); q = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in ('583340', '6b4046', '7c4b4c', '8a5750')]); m = a[..., 3] > 0; a[m, :3] = q[np.searchsorted([45, 95, 150], l)[m]]; return Image.fromarray(a)
CC = '17161a 35332f 5f584c 9a8d74 c4b592 e0d3b0 3c3f48 5c6068 6e2320 451a1b'.split(); k_, d1, d2, m1, p1, p2, f1, f2, r1, r2 = range(10)
def carrion():                                           # on its side, head to the right, where no beak has been yet; the ribs are open toward the vulture
    s = Dots(30, 13, CC, None, False); x, y = s.xx, s.yy; b = 12
    w = s.M([(2, 12), (1, 9), (6, 6), (11, 6), (18, 8), (21, 12)]); s.put(w, d1)                       # the body, flat
    s.put(s.M([(10, 12), (12, 7), (18, 8), (21, 12)]), f1); s.line([(12, 8), (17, 9), (20, 11)], f2); s.line([(14, 10), (18, 11)], k_)
    s.put(s.M([(3, 12), (4, 8), (9, 7), (11, 12)]), r2); s.line([(4, 11), (9, 11)], r1)
    for a in (4, 6, 8, 10): s.line([(a, 11), (a - 1, 8), (a + 1, 6)], p1 if a < 9 else m1)
    s.line([(3, 6), (8, 5), (12, 6)], m1)                                                             # the spine
    for p in ([(13, 7), (11, 3), (8, 1)], [(14, 7), (13, 3), (11, 0)], [(15, 7), (15, 3), (14, 1)]): s.line(p, f1, 2); s.line(p[:2], f2)          # the wing that will not fold
    s.line([(20, 10), (23, 11)], d2, 2); s.put(s.M([(22, 12), (22, 10), (24, 9), (26, 10), (27, 12)]), m1); s.line([(23, 10), (25, 10)], p1); s.line([(24, 11), (25, 11)], d1); s.line([(27, 11), (29, 12)], d2)
    s.line([(1, 11), (0, 12)], d2); e = s.a >= 0; s.put(nd.binary_dilation(e) & ~e & (y < 12), k_); return s
V.CUR['lifts'][0].update(low=300, high=300); pk_ = V.pick; V.pick = lambda n: Image.new('RGBA', (4, 4)) if n.startswith('knot') else pk_(n)
def norope(v):                                           # the rope of the near weight, taken out of the real picture
    a = np.asarray(v).copy(); a[:182, 405:409] = a[:182, 404:405]; a[:182, 409:412] = a[:182, 412:413]; return Image.fromarray(a)
def clean(n):                                            # the town without its lift and with no weight hanging
    v = Image.fromarray(G[n]).convert('RGBA'); c = V.scene((76.875, 38.9375))
    for q in (((320, 88, 384, 292),) if n == 'up' else ((318, 0, 355, 292), (354, 103, 366, 292), (366, 103, 382, 292))): v.paste(c.crop(q), q[:2])
    if n == 'up': w = load(f'{ART}/Town/wheel_0.png') if os.path.exists(f'{ART}/Town/wheel_0.png') else None; v.paste(Image.fromarray(G[n][60:118, 356:396]), (356, 60))
    v.paste(c.crop((402, 182, 415, 360)), (402, 182)); return v
def top(I, n, mode, upthere):
    eye = (76.875, 38.9375); v = clean(n); fl = 260; X_ = lambda x: round((x - eye[0]) * 16) + 320
    if upthere: v.paste(Image.fromarray(G[n][182:, 402:415]), (402, 182))
    [v.alpha_composite(I['lift_fence_rope'], (X_(80.3) - 1, y)) for y in range(fl, 360, 16) if y < 344]
    if not upthere and mode != 'hide':
        f = '_far' if mode == 'far' else ''; x = X_(82.4); h = load(f'{ART}/Town/basket_hooks.png'); h = far(h) if f else h
        rp = load(f'{ART}/Town/rope.png'); rp = far(rp) if f else rp
        if f: v = norope(v)
        [v.alpha_composite(rp, (x - 1, y)) for y in range(fl - 46, -16, -16) if y >= 0]
        j = load(f'{ART}/Town/jar.png'); v.alpha_composite(far(j) if f else j, (x - 14, fl - 36)); v.alpha_composite(I['right_basket' + f], (x - 20, fl - 2)); v.alpha_composite(h, (x - 20, fl - 30))
    if mode == 'hide': v = norope(v)
    if upthere: a = (345 - 26, fl - 2); [v.alpha_composite(I['lift_rope'], (X_(78.6) - 2, y)) for y in range(fl - 66 - 16, 88, -16)]; v.alpha_composite(I['lift_basket'], (X_(78.6) - 26, fl - FL)); v.alpha_composite(I['lift_hooks_0'], (X_(78.6) - HX, fl - 66)); v.alpha_composite(I['lift_knot_loose'], (X_(78.6) + 9, fl - 31))
    strip(v, eye, dict(strip='strip_bridge', sag=.25, foot=5, **{'from': [80.2, 34], 'to': [84.5, 34]})); return v.convert('RGB')
def bottom(I, k):
    J = dict(I); J['lift_basket'] = Image.new('RGBA', (52, 28)); r, v = plate_(J); x = MX + 27; y0 = FL_ - 64
    [v.alpha_composite(I['lift_fence_rope'].crop((0, max(0, -y), 2, 16)), (x - 1, max(0, y))) for y in range(y0 - 13 - 16 + 1, -16, -16)]; v.alpha_composite(I['lift_fence'], (x - FW // 2, y0 - 12)); v.alpha_composite(I['lift_basket'].crop((26, 0, 52, 28)), (MX, FL_ - FL)); J['_'] = (r, v); J['lift_basket'] = I['lift_basket']; return screen(J, k, 'hold_tight', sg=k.endswith('3'))
def feed(k, car=True):
    a = G['br'].copy(); a[270:307, 405:466] = a[270:307, 466][:, None]; a[304:307, 418:444] = a[304:307, 470:471]; v = Image.fromarray(a).convert('RGBA'); D_ = '/root/foes/Docs/Studio/Animation/foes/Scavenger/Scavenger'; j = json.load(open(D_ + '.json')); i = j['names'].index(f'feed_{k}'); c = load(D_ + '.png').crop((i % 6 * 76, i // 6 * 56, i % 6 * 76 + 76, i // 6 * 56 + 56)); fx, fy = 428, 305
    car and v.alpha_composite(I['carrion'], (fx + 22 - 7, fy - 12)); v.alpha_composite(c, (fx - j['px'], fy - 55)); return v.convert('RGB')
if __name__ == '__main__':
    I = {n: load(f'{OUT}/{n}.png') for n in ('lift_hooks_0', 'lift_basket', 'lift_rope', 'lift_knot_tied', 'lift_knot_strain_3', 'lift_knot_loose', 'hold_tight', 'right_basket')}; N = dict(lift_fence=fence().image(), lift_fence_rope=frope().image(), right_basket_far=far(I['right_basket']), jar_far=far(load(f'{ART}/Town/jar.png')), basket_hooks_far=far(load(f'{ART}/Town/basket_hooks.png')), rope_far=far(load(f'{ART}/Town/rope.png'))); I.update(N, sign=sign(), carrion=carrion().image())
    [i.save(f'{OUT}/{n}.png', optimize=True) for n, i in N.items()]; I['carrion'].save(f'{CA}/carrion.png', optimize=True)
    o = Image.new('RGB', (1290, 3000), (60, 50, 54)); q = lambda im, c, z=3: im.crop(c).resize(((c[2] - c[0]) * z, (c[3] - c[1]) * z), 0); r0 = Image.fromarray(np.asarray(Image.open('/root/tg/tongue/st_005.png').convert('RGB'))[2::4, 2::4]); b0, b1 = bottom(I, 'lift_knot_tied'), bottom(I, 'lift_knot_strain_3')
    o.paste(b0, (0, 0)); o.paste(top(I, 'up', 'near', False), (650, 0)); [o.paste(q(f, (255, 160, 397, 290)), (i * 432, 370)) for i, f in enumerate((r0, b0, b1))]
    [o.paste(q(top(I, n, m, u), (310, 120, 450, 300)), (i % 3 * 432, 770 + i // 3 * 550)) for i, (n, m, u) in enumerate((('up', 'near', False), ('up', 'far', False), ('up', 'hide', False), ('k3', 'near', False), ('k3', 'far', False), ('up', 'near', True)))]
    o.paste(feed(0), (0, 1880)); [o.paste(q(feed(k), (395, 265, 495, 315), 4), (650 + k % 2 * 320 if k < 0 else 650, 1880 + k * 206)) for k in range(3)]; bare = G['br'].copy(); bare[270:307, 405:466] = bare[270:307, 466][:, None]; bare = Image.fromarray(bare).convert('RGBA'); bare.alpha_composite(I['carrion'], (443, 293)); o.paste(q(bare.convert('RGB'), (415, 265, 485, 315), 4), (970 + 90, 1880)); c = I['carrion']; c = c.resize((c.width * 10, c.height * 10), 0); bg = Image.new('RGB', c.size, (160, 160, 134)); bg.paste(c, (0, 0), c); o.paste(bg, (0, 2260)); f_ = I['lift_fence']; f_ = f_.resize((f_.width * 5, f_.height * 5), 0); bg = Image.new('RGB', f_.size, (222, 148, 62)); bg.paste(f_, (0, 0), f_); o.paste(bg, (400, 2260)); o = o.crop((0, 0, 1290, 2660)); o.save(f'{OUT}/look4.png', optimize=True)
    R = lambda *p: [round(a, 4) for a in p]; j = json.load(open(f'{OUT}/lift.json')); j['lift_fence'] = dict(size=[FW, FH], at=R(80.3 - FW / 32, 18.45 - (FH - 12) / 16), order=1, moves=False, closed=[80.3, 14.5, 18.5]); j['lift_fence_rope'] = dict(size=[2, 16], at=R(80.3 - 1 / 16, 18.45 + 12 / 16), up_to_y=34, tile='upward', order=1, moves=False)
    j['far_weight'] = dict(instead_of=dict(right_basket='right_basket_far', jar='jar_far', basket_hooks='basket_hooks_far', rope='rope_far'), same_sizes_and_places=True, order=-3); json.dump(j, open(f'{OUT}/lift.json', 'w'), indent=1); json.dump(dict(size=[30, 13], lowest_row_on='floor', left_edge_from_vulture_feet_dots=15, note='mirror it with the vulture; drawn behind him'), open(f'{CA}/carrion.json', 'w'), indent=1)
