# A foe killed while he burns is cinders in .6 s. One picture of noise, one rule, every foe.   python3 cinders.py n
import os, sys, json; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(D); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
T0, T1 = .12, .84                                          # where the first dots go and the last
GOLD, ORANGE, RED, CHAR, ASH = map(hx, ('ffe9a0', 'f07a1c', '8a2416', '1c1315', '6b625c')); STEPS, TIME = 8, .6
sys.path.insert(0, A); from kit import hero
def noise(seed=3):                                         # lumps of 3-6 dots with a little grain on top, tiles on all sides, sixteen hard steps, every step equally common
    r = np.random.default_rng(seed); z = np.zeros((64, 64)); Y, X = np.mgrid[0:64, 0:64]
    for n, w in ((8, 1.), (16, .6), (32, .2)):
        g = r.random((n, n)); s = 64 // n; fy, fx = Y / s, X / s; y0, x0 = fy.astype(int), fx.astype(int); a, b = fy - y0, fx - x0; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); y1, x1 = (y0 + 1) % n, (x0 + 1) % n
        z += w * ((g[y0, x0] * (1 - b) + g[y0, x1] * b) * (1 - a) + (g[y1, x0] * (1 - b) + g[y1, x1] * b) * a)
    k = np.empty(4096, int); k[np.argsort(z.ravel(), kind='stable')] = np.arange(4096) // 256; return k.reshape(64, 64)
NOISE = noise(); Image.fromarray((NOISE * 17).astype('u1')).save(f'{D}/cinder_noise.png')
def sh(m, dx, dy): o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]; return o
near = lambda m: sh(m, 1, 0) | sh(m, -1, 0) | sh(m, 0, 1) | sh(m, 0, -1)
def when(a, side=-1, mix=.26):                             # for each dot: the moment it goes, 0..1. The struck side first, the lower part a little before the upper
    m = a[..., 3] > 0; y, x = np.nonzero(m); Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]; u = (X - x.min()) / max(1, np.ptp(x)); u = u if side < 0 else 1 - u; v = (y.max() - Y) / max(1, np.ptp(y)); return (1 - mix) * (.85 * u + .15 * v) + mix * NOISE[Y % 64, X % 64] / 15
def burn(a, p, side=-1, plain=False):                      # p: 0..1 of the way. The whole rule the shader needs
    w = when(a, side); m = a[..., 3] > 0; t = T0 + p * (T1 - T0); live = m & (w > t); o = a.copy(); o[~live] = 0
    if plain: o[live & (w < t + .05), :3] = ORANGE; return o, live
    char = live & (w < t + .20); g = (a[..., :3] @ np.array([.3, .59, .11]) / 255)[..., None]; o[char, :3] = (np.array(CHAR) + g[char] * 34).astype('u1')             # before the fire there is black
    gone = m & ~live; e1 = live & near(gone); e2 = live & ~e1 & near(e1); e3 = live & ~e1 & ~e2 & near(e2); k = NOISE[np.mgrid[0:a.shape[0], 0:a.shape[1]][0] % 64, np.mgrid[0:a.shape[0], 0:a.shape[1]][1] % 64]
    o[e3 & (k % 2 == 0), :3] = RED; o[e2, :3] = ORANGE; o[e2 & (k % 4 == 0), :3] = RED; o[e1, :3] = GOLD; o[e1 & (k % 3 == 0), :3] = ORANGE; return o, live
CN = ['.gg.\ngGGo\nroo.', '.g.\noGo\n.r.', 'go\n.r', 'o\nr', 'r', 'a']; CC = dict(g=GOLD, G=(255, 246, 216), o=ORANGE, r=RED, a=ASH)
def cin(i): r = CN[i].split('\n'); z = np.zeros((len(r), max(map(len, r)), 4), 'u1'); [z.__setitem__((y, x), CC[c] + (255,)) for y, l in enumerate(r) for x, c in enumerate(l) if c in CC]; return Image.fromarray(z)
C = [cin(i) for i in range(6)]
def write(): o = Image.new('RGBA', (sum(c.width + 1 for c in C), 3)); x = 0; it = []; [(o.paste(c, (xx, 0)), it.append(dict(name=f'cinder_{i}', x=xx, y=0, w=c.width, h=c.height, px=.5, py=.5))) for i, c in enumerate(C) for xx in [sum(q.width + 1 for q in C[:i])]]; o.save(f'{D}/Cinders.png'); json.dump(dict(w=o.width, h=o.height, items=it), open(f'{D}/Cinders.json', 'w'))
WV = '/root/real/cur/Docs/Studio/Animation/foes/Weaver/Weaver.json'            # her table lies with her own animator
def foe(n, f): j = json.load(open(WV if n == 'Weaver' else f'{A}/{n}.json')); i = j['names'].index(f); w, h = j['cw'], j['ch']; c = Image.open(f'{A}/{n}.png').convert('RGBA').crop((i % j['cols'] * w, i // j['cols'] * h, i % j['cols'] * w + w, i // j['cols'] * h + h)); return np.array(c.crop(c.getbbox()))
def parts(a, side=-1, n=22, seed=1):                       # a cinder is born where the edge is, at the moment the dot goes; flies up and with the blow
    r = np.random.default_rng(seed); w = when(a, side); ys, xs = np.nonzero(a[..., 3]); n = int(np.clip(len(ys) / 22, 16, 36)); k = r.choice(len(ys), n, replace=False); return [(xs[i], ys[i], float(np.clip((w[ys[i], xs[i]] - T0) / (T1 - T0), 0, 1)) * TIME, r.uniform(4, 22) * -side, r.uniform(26, 62), r.uniform(.32, .6), r.choice([0, 0, 1, 2]), r.random() * 6) for i in k]
def frame(bg, a, P, x, y, t, side=-1):                     # x y: upper left dot of the foe
    v = bg.copy()
    if t < 0: i = Image.fromarray(a); v.paste(i, (x, y), i)
    elif t < TIME: q = Image.fromarray(burn(a, (int(t / TIME * STEPS) + 1) / STEPS, side)[0]); v.paste(q, (x, y), q)
    for px, py, b, vx, vy, life, s, ph in P:
        d = t - b
        if 0 <= d < life: c = C[min(5, int(s + d / life * (6 - s)))]; v.paste(c, (round(x + px + vx * d + 1.5 * np.sin(ph + d * 9)), round(y + py - vy * d + 14 * d * d)), c)
    return v
FO = [('Scavenger', 'walk_0', 's_4_arcade_scavenger', (440, 182)), ('Pegion', 'fly_0', 's_1_first_screen', (300, 150)), ('Kiwi', 'run_1', 's_8_market', (285, 166)), ('Weaver', 'hang_0', 's_7_house_torn', (380, 20))]
if __name__ == '__main__':
    write(); W_, H_ = 120, 84; L = []
    for i, (n, f, s, (sx, sy)) in enumerate(FO):
        bg = Image.open(f'/root/real/{s}.png').convert('RGB').resize((640, 360), 0).crop((sx, sy, sx + W_, sy + H_)); a = foe(n, f); i == 0 and (lambda h: bg.paste(h, (2, 77 - h.height), h))(hero('idle_0')); L.append((bg, a, parts(a, -1, seed=i), (36, 34, 40, 40)[i], H_ - a.shape[0] - 8))
    cols = [-1, *[(k + .5) / STEPS * TIME for k in range(STEPS)], .72, .9]; o = Image.new('RGB', (len(cols) * 122, 5 * 86 + 70), (12, 11, 16))
    for r, l in enumerate(L): [o.paste(frame(*l, t), (c * 122, r * 86)) for c, t in enumerate(cols)]
    bg, a, P, x, y = L[0]
    for c, t in enumerate(cols): v = bg.copy(); q = Image.fromarray(a if t < 0 else burn(a, min(1, (int(t / TIME * STEPS) + 1) / STEPS), plain=True)[0]); v.paste(q, (x, y), q) if t < TIME else 0; o.paste(v, (c * 122, 4 * 86))
    ImageDraw.Draw(o).text((4, 4 * 86 + 2), 'noise alone', fill=(255, 255, 255)); z = Image.fromarray((NOISE * 17).astype('u1')).convert('RGB'); o.paste(z, (0, 432)); o.paste(z, (64, 432)); [o.paste(c.resize((c.width * 8, c.height * 8), 0), (160 + i * 44, 440), c.resize((c.width * 8, c.height * 8), 0)) for i, c in enumerate(C)]
    o.resize((o.width * 2, o.height * 2), 0).save(f'{D}/cinders_look.png'); o.resize((o.width * 2, o.height * 2), 0).save(f'{D}/look_c{sys.argv[1]}.png')
    fs = []; du = []; T = [-1] + [k * .0375 + .001 for k in range(32)]
    for t in T:
        v = Image.new('RGB', (W_ * 2 + 2, H_ * 2 + 2), (12, 11, 16)); [v.paste(frame(*l, t), (i % 2 * (W_ + 2), i // 2 * (H_ + 2))) for i, l in enumerate(L)]; fs.append(v.resize((v.width * 3, v.height * 3), 0).quantize(200, dither=0)); du.append(800 if t < 0 else 40)
    du[-1] = 600; du[1:-1] = [40 if i % 4 else 30 for i in range(len(du) - 2)]; fs[0].save(f'{D}/cinders.gif', save_all=True, append_images=fs[1:], duration=du, loop=0, disposal=1); print('burn in the gif', sum(du[1:17]), 'ms; cinders each', [len(l[2]) for l in L])
