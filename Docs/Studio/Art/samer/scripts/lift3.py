# THE KNOT GIVES WAY: three strains, three snaps, a few threads left.   python3 lift3.py -> lift/lift_knot_*, lift_hooks_*, hold_strain_*, lift_fibre_*, lift.json, lift_strain.gif, look3.png
import sys; sys.dont_write_bytecode = True
import lift2 as L; from lift2 import *
def scars(s):                                            # the post stands five dots higher, and people have struck it before
    p = HX + 19; t = L.HH - 34; box(s, p - 2, t - 1, p + 6, t + 9, -1); box(s, p - 1, t + 3, p + 5, t + 10, K); box(s, p, t + 3, p + 4, t + 10, IR1); box(s, p, t + 3, p + 1, t + 10, IR3); box(s, p + 3, t + 3, p + 4, t + 10, IR)
    box(s, p - 2, t - 1, p + 6, t + 3, K); box(s, p - 1, t, p + 5, t + 2, IR2); box(s, p - 1, t, p + 3, t + 1, IR3)
    for y0, d in ((t + 5, 1), (t + 8, -1), (t + 17, 1), (t + 21, -1)):
        for i in range(4): yy = y0 + (i // 2) * d; s.a[yy, p + i] = K; s.a[yy + 1, p + i] = IR3 if i < 3 else IR2
    return s
DROP = {0: [], 1: [6, 17], 2: [6, 10, 17], 3: [4, 7, 17, 19], 4: [4, 7, 15, 17, 19]}          # tighter: these columns go
def knot(n, b=0):                                        # n: -1 at rest, 0 tight, 1 2 3 one strand less each time; b: the second shiver picture
    a = np.asarray(load(KN + 'knot_tied.png').convert('RGBA')).copy(); a[:5, 8:15] = 0; a[27:, 8:15] = 0; col = {tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)): k for k, c in enumerate(C)}
    for c in np.unique(a[a[..., 3] > 0][:, :3], axis=0):
        if tuple(c) not in col: col[tuple(c)] = int(np.argmin([sum((int(c[i // 2]) - int(h[i:i + 2], 16)) ** 2 for i in (0, 2, 4)) for h in C]))
    q = np.full((36, 23), -1); [q.__setitem__((y, x), col[tuple(a[y, x, :3])]) for y in range(36) for x in range(23) if a[y, x, 3]]
    drop = DROP[n + 1]; keep = [x for x in range(23) if x not in drop]; w = len(keep); x0 = 12 - sum(k < 12 for k in keep); t = np.full((36, 23), -1); t[:, x0:x0 + w] = q[:, keep]; q = t; x1 = x0 + w
    down = (0, 1, 1, 2, 3)[n + 1]; s = P(23, 36); yc = lambda x: 12.5 + (x - x0) * .3                       # the line of the old cut, falling to the right
    L_, R_, o = {-1: (x0 + 8, 99, 1.6), 0: (x0 + 9, 99, 2.3), 1: (12, 99, 2.8), 2: (13, 17, 3.6), 3: (99, 99, 4)}[n]; edge_ = []
    for x in range(23):
        torn = x < L_ or x >= R_; c = yc(x); h = o if x < L_ - 3 else o * .6; h = o if n == 3 or x >= R_ else h
        for y in range(36):
            up, lo = y <= c - h * torn, y > c + down + h * torn
            s.a[y, x] = q[y, x] if up else q[y - down, x] if lo else (-1 if torn else q[int(min(y, c)), x])
        if torn and x0 <= x < x1: edge_.append((x, int(np.floor(c - h)), int(np.floor(c + down + h)) + 1))
    for x, u, d in edge_:                                # dark inside the wound, torn ends standing into it
        solid = s.a[max(0, u - 1), x] >= 0 or s.a[min(35, d + 1), x] >= 0
        if not solid: continue
        for y in range(u + 1, d): s.a[y, x] = K if n < 2 else (K if y in (u + 1, d - 1) else -1)
        fresh = WHI if n >= 0 else B3
        if (x + n) % 2 == 0: s.a[u + 1, x] = fresh; n > 0 and x % 4 == 0 and s.a.__setitem__((u + 2, x), fresh)
        else: s.a[d - 1, x] = CRE if n >= 0 else B2
    curl = lambda p: (s.put(nd.binary_dilation(m := s.S(sp(p, 6), 1)) & ~m & (s.a < 0), K), s.put(m, WHI))
    if n >= 2: e = s.a >= 0; z = (s.yy > yc(s.xx) - o - 1) & (s.yy < yc(s.xx) + down + o + 2); s.put(nd.binary_dilation(e) & ~e & z, K)          # a dark edge round both halves
    if n >= 1: n == 1 and curl([(x0 + 1, 11), (x0 - 1, 11), (1, 14), (2, 17)]); curl([(x0 + 2, 17 + down), (1, 21 + down), (1, 25 + down), (3, 27 + down)])          # what has snapped hangs
    if n >= 2: curl([(x1 - 2, 12), (21, 9), (20, 5), (18, 4)]); n == 2 and curl([(x1 - 2, 21), (21, 23), (21, 27)])          # only the last one springs up
    if n == 3:
        for i, x in enumerate((10, 13, 15)): j = b * (1, -1, 1)[i]; u, d = int(yc(x) - o), int(yc(x) + down + o) + 1; p = [(x, u), (x + j, (u + d) // 2), (x + .5, d)]; s.line(p, K, 3); s.line(p, WHI if i != 1 else B5)
        if b: m = s.a[:, :8].copy(); s.a[:-1, :8] = np.where(np.arange(35)[:, None] > 17, m[1:], m[:-1])
    yarn(s, 11, 26 + down, 36); return s
def strain(b):                                           # the rope to the net, as tight as it gets: its belly jumps one dot to and fro
    s = L.hold(True); q = s.a.copy(); d = 1 if b else -1
    s.a[24:60] = np.roll(q[24:60], d, 1)
    for y, e in ((27, 1), (45, -1), (62, 1)): x = LC + (2 if e > 0 else -2); s.line([(x, y), (x + 3 * e, y - 4 - b)], WHI)
    return s
def fibre(k): s = P(4, 4); s.line([[(0, 3), (3, 1)], [(0, 1), (3, 2)], [(1, 0), (1, 2)]][k], WHI if k < 2 else B5); return s
# ---- the sign: dima's plate, his mouse, the game's own small letters
def sign():
    S_ = f'{os.path.dirname(ART)}/dima/keys/'; im = load(S_ + 'Keys.png'); J = {i['name']: i for i in json.load(open(S_ + 'Keys.json'))['items']}; cut_ = lambda n: im.crop((J[n]['x'], J[n]['y'], J[n]['x'] + J[n]['w'], J[n]['y'] + J[n]['h']))
    src = open(f'{V.ROOT}/Tools/art/pixel/fonts.py').read(); i = src.index('SMALL = {'); F = eval(src[i + 8:src.index("\nSMALL['", i)]); W_, H_ = 64, 25; p = cut_('plate'); o = Image.new('RGBA', (W_, H_)); xs = [*range(10), *[10 + i % (p.width - 20) for i in range(W_ - 20)], *range(p.width - 10, p.width)]; ys = [*range(9), *[9 + i % (p.height - 18) for i in range(H_ - 18)], *range(p.height - 9, p.height)]
    o = Image.fromarray(np.asarray(p)[np.ix_(ys, xs)]); o.alpha_composite(cut_('mouse_left'), (10, 4)); x = 28
    for c in 'Strike':
        g = F[c]; top = len(g) - len(g.lstrip('-')); r = g[top:].split('/'); [o.putpixel((x + i, 8 + top + y), (240, 228, 196, 255)) for y, l in enumerate(r) for i, ch in enumerate(l) if ch == '#']; x += max(map(len, r)) + 1
    return o
# ---- on the real screen, 4 px a dot. Middle of the lift 304, floor row 247
MX, FL_ = 304, 247; KNX, KNY = MX + 21 - 12, FL_ - 31; SG = (KNX + 26, KNY + 6)
def plate_(I):
    r = np.asarray(Image.open('/root/tg/tongue/st_005.png').convert('RGB'))[2::4, 2::4]; v = r.copy(); sub = (slice(KNY - 4, FL_ + 6), slice(309, 337)); yy = np.arange(KNY - 4, FL_ + 6); v[sub] = r[yy, 338][:, None]
    cloth = (slice(200, 223), slice(320, 333)); v[cloth] = r[204, 320:333][None]; v = Image.fromarray(v).convert('RGBA')
    v.alpha_composite(I['lift_basket'].crop((26, 0, 52, 28)), (MX, FL_ - FL)); return r, v
def screen(I, k, h, off=(0, 0), sg=True, bits=()):
    r, v = I['_']; v = v.copy(); v.alpha_composite(I[h].crop((0, 0, 40, 104)), (MX + 21 - LC, FL_ + 5)); v.alpha_composite(I['lift_hooks_0'].crop((43, 20, 76, 66)), (MX - HX + 43, FL_ - 46)); v.alpha_composite(I[k], (KNX + off[0], KNY + off[1]))
    a = np.asarray(v).copy(); A = r.astype(int); m = np.zeros(A.shape[:2], bool); z = (slice(236, 245), slice(304, 321)); c = (A[..., 2] > 195) & (A[..., 2] >= A[..., 0]); m[z] = c[z]; d = (A.sum(-1) < 110); m |= d & (np.roll(m, 1, 0)) & (np.arange(640) < 319); a[m, :3] = r[m]; hero = np.zeros_like(m); hero[200:250, :309] = True; a[hero, :3] = r[hero]; v = Image.fromarray(a)
    for i, (x, y) in enumerate(bits): v.alpha_composite(I[f'lift_fibre_{i % 3}'], (round(x), round(y)))
    sg and v.alpha_composite(I['sign'], SG); return v.convert('RGB')
SNAP = (.5, 2.0, 3.5); FLY = [[(-34, -60), (-20, -85), (-48, -30)], [(40, -62), (-36, -50), (22, -80)], [(-44, -58), (36, -74), (-14, -95)]]; FROM = [(1, 14), (20, 17), (9, 16)]
def film(I, t):
    n = sum(t >= s for s in SNAP); u = t - SNAP[n - 1] if n else 9; on = u < .6; f = int(round(t * 20)); k = f'lift_knot_strain_{n}' + ('b' if n == 3 and (f % 2 if on else f // 3 % 2) else ''); bits = [(KNX + FROM[n - 1][0] + vx * u, KNY + FROM[n - 1][1] + vy * u + 130 * u * u) for vx, vy in FLY[n - 1]] if n and u < .55 else []
    return screen(I, k, f'hold_strain_{f % 2}' if on else 'hold_tight', (0, 0), t >= .5, bits)
if __name__ == '__main__':
    I = {f'lift_hooks_{k}': scars(hooks2(k)).image() for k in range(3)}; I['lift_knot_tied'] = knot(-1).image(); I.update({f'lift_knot_strain_{k}': knot(k).image() for k in range(4)}); I['lift_knot_strain_3b'] = knot(3, 1).image(); I.update({f'hold_strain_{k}': strain(k).image() for k in (0, 1)}, **{f'lift_fibre_{k}': fibre(k).image() for k in range(3)})
    [i.save(f'{OUT}/{n}.png', optimize=True) for n, i in I.items()]; I.update(lift_basket=basket().image(), hold_tight=L.hold(True).image(), lift_knot_loose=cut().image(), sign=sign()); I['_'] = plate_(I)
    o = Image.new('RGB', (1290, 1830), (205, 125, 58)); o.paste(Image.fromarray(I['_'][0]), (0, 0)); o.paste(screen(I, 'lift_knot_strain_3', 'hold_tight'), (650, 0)); box_ = (265, 180, 407, 290)
    for i, k in enumerate(('tied', 'strain_0', 'strain_1', 'strain_2', 'strain_3', 'strain_3b')): o.paste(screen(I, 'lift_knot_' + k, 'hold_tight' if i < 2 else f'hold_strain_{i % 2}', sg=i > 1).crop(box_).resize((426, 330), 0), (i % 3 * 432, 370 + i // 3 * 336))
    x = 10
    for k in ('tied', 'strain_0', 'strain_1', 'strain_2', 'strain_3', 'strain_3b', 'loose'): q = I['lift_knot_' + k]; q = q.resize((23 * 7, 252), 0); o.paste(q, (x, 1050), q); x += 180
    x = 10
    for k in ('hold_tight', 'hold_strain_0', 'hold_strain_1', 'lift_hooks_0'): q = I[k]; q = q.resize((q.width * 4, q.height * 4), 0).crop((0, 0, q.width * 4, 420)); o.paste(q, (x, 1330), q); x += q.width + 20
    o.save(f'{OUT}/look3.png', optimize=True); fr = [film(I, i / 20).crop((215, 150, 415, 310)).resize((800, 640), 0) for i in range(120)]; pal = Image.new('RGB', (800, 1280)); pal.paste(fr[0], (0, 0)); pal.paste(fr[-1], (0, 640)); pal = pal.quantize(255, dither=0)
    g = [f.quantize(palette=pal, dither=0) for f in fr]; g[0].save(f'{OUT}/lift_strain.gif', save_all=True, append_images=g[1:], duration=50, loop=0, optimize=False)
    j = json.load(open(f'{OUT}/lift.json')); j['lift_knot'].update(files=['lift_knot_tied', *[f'lift_knot_strain_{k}' for k in ('0', '1', '2', '3', '3b')], 'lift_knot_loose'], when=dict(rest='lift_knot_tied', steps_in='lift_knot_strain_0', **{'0.5': 'lift_knot_strain_1', '2.0': 'lift_knot_strain_2', '3.5': 'lift_knot_strain_3'}), shiver=dict(files=['lift_knot_strain_3', 'lift_knot_strain_3b'], seconds_while_straining=.05, seconds_after=.15), steps_out='lift_knot_tied')
    j['hold'].update(strain=dict(files=['hold_strain_0', 'hold_strain_1'], seconds_each=.05, lasts=.6)); j['lift_fibre'] = dict(files=['lift_fibre_0', 'lift_fibre_1', 'lift_fibre_2'], size=[4, 4], order=5, lasts=.55, fall=round(260 / 16, 2), from_knot_top_left=[[round(a / 16, 3), round(-b / 16, 3)] for a, b in FROM], speed=[[[round(a / 16, 2), round(-b / 16, 2)] for a, b in q] for q in FLY])
    j['sign'] = dict(text='Strike', size=[64, 25], middle=[round(X + (SG[0] + 32 - MX) / 16, 3), round(LINE + (FL_ - SG[1] - 12.5) / 16, 3)], shows='from the first strain until the knot is cut', order='over everything'); json.dump(j, open(f'{OUT}/lift.json', 'w'), indent=1)
