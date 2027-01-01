# Keys, mouse and pad in one family: dark iron, a worn rim of bone, letters of bone. The same as the M in the corner.    python3 keys.py n
import os, sys, json, re; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{D}/../../../../..'); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = {k: hx(v) for k, v in dict(k='0d0b11', p='15131a', q='2a2730', f='24222b', F='33303b', b='cbb891', w='f0e4c4', s='8d7a5f', d='5a4b3e', y='ffc94a', o='c8782c', h='fff4c4').items()}
src = open(f'{ROOT}/Tools/art/pixel/fonts.py').read(); i = src.index('SMALL = {'); SMALL = eval(src[i + 8:src.index("\nSMALL['", i)])
def glyph(c): s = SMALL[c]; top = len(s) - len(s.lstrip('-')); r = s[top:].split('/'); a = np.zeros((9, max(map(len, r))), bool); [a.__setitem__((top + y, x), True) for y, l in enumerate(r) for x, ch in enumerate(l) if ch == '#']; return a
def text(t):                                               # the game's own small letters: 7 dots high, two more below the line
    g = [glyph(c) if c != ' ' else np.zeros((9, 2), bool) for c in t]; a = np.zeros((9, sum(q.shape[1] + 1 for q in g) - 1), bool); x = 0
    for q in g: a[:, x:x + q.shape[1]] = q; x += q.shape[1] + 1
    return a
def pic(rows): rows = rows.strip('\n').split('\n'); w = max(map(len, rows)); a = np.zeros((len(rows), w, 4), 'u1'); [a.__setitem__((y, x), P[c]) for y, r in enumerate(rows) for x, c in enumerate(r) if c in P]; return a
S = {}; SL = {}
# the cap: 5 dots of left end, 3 that repeat, 5 of right end. Seventeen high; the face is thirteen, below it the side one sees. Pressed: the side is gone and the face has gone down
S['key'] = pic('''
.kkkkkkkkkkk.
kbwwwwwwwbbbk
kwfFFFFFFFfbk
kwFfffffffFbk
kwFfffffffFbk
kwFfffffffFsk
kwFfffffffFsk
kwFfffffffFsk
kwFfffffffFsk
kwFfffffffFsk
kwFfffffffFsk
kbfFFFFFFFfsk
kbbbbbsssssdk
kdsssssssddqk
kqdddddddqqqk
kkqqqqqqqqqkk
.kkkkkkkkkkk.''')
S['key_down'] = pic('''
.............
.............
.............
.kkkkkkkkkkk.
kbyyyyyyybbbk
kykkkkkkkkkok
kykffffffffok
kyffffffffFok
kyffffffffFok
kyffffffffFok
kyffffffffFok
kyffffffffFok
kyffffffffFok
kbffffffffFok
kboooooooodsk
kkqqqqqqqqqkk
.kkkkkkkkkkk.''')
for n in ('key', 'key_down'): SL[n] = [5, 0, 5, 0]                          # left, top, right, bottom: only the width grows
def mouse(l, r):
    a = pic('''
...kkkkkkk...
.kkbwwkwbbkk.
.kwLLLkRRRbk.
kwLLLLkRRRRbk
kwLLLbkbRRRsk
kwLLLbkbRRRsk
kwLLLbkbRRRsk
kwLLLLkRRRRsk
kwkkkkkkkkksk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kbfffffffFFsk
.kbffffffFsk.
.kkbbssssdkk.
...kkkkkkk...'''.replace('L', '1').replace('R', '2')); rows = '''
...kkkkkkk...
.kkbwwkwbbkk.
.kwLLLkRRRbk.
kwLLLLkRRRRbk
kwLLLbkbRRRsk
kwLLLbkbRRRsk
kwLLLbkbRRRsk
kwLLLLkRRRRsk'''.strip('\n').split('\n')
    for y, q in enumerate(rows):
        for x, c in enumerate(q):
            if c in 'LR': on = l if c == 'L' else r; a[y, x] = P[('h' if y < 4 and x in (3, 4, 7, 8) else 'y') if on else 'f']
    return a
S['mouse'] = mouse(0, 0); S['mouse_left'] = mouse(1, 0); S['mouse_right'] = mouse(0, 1)
def disc(n, r0, cols): a = np.zeros((n, n, 4), 'u1'); Y, X = np.mgrid[0:n, 0:n] - (n - 1) / 2; R = np.hypot(X, Y); [a.__setitem__(R <= r, P[c]) for r, c in zip(r0, cols)]; return a, X, Y, R
def button(down=False):
    a, X, Y, R = disc(15, (7.4, 6.5, 5.4), 'kbf'); rim = (R <= 6.5) & (R > 5.4); a[rim & (X + Y < -2)] = P['y' if down else 'w']; a[rim & (X + Y > 3)] = P['o' if down else 's']; z = np.zeros((17, 15, 4), 'u1')
    if down: z[2:17] = a
    else: s = a.copy(); s[a[..., 3] > 0] = P['k']; z[2:17] = s; q = a.copy(); q[(a[..., 3] > 0) & (R <= 6.5)] = P['d']; z[1:16][q[..., 3] > 0] = q[q[..., 3] > 0]; m = a[..., 3] > 0; z[0:15][m] = a[m]
    return z
S['button'] = button(); S['button_down'] = button(True)
def stick(dx, dy):
    z = np.zeros((17, 17, 4), 'u1'); a, X, Y, R = disc(17, (8.4, 7.4, 6.4), 'ksk'); a[(R <= 7.4) & (R > 6.4) & (X + Y < -2)] = P['b']; z[:] = a; n, X, Y, R = disc(11, (5.4, 4.5, 3.4), 'kbf'); n[(R <= 4.5) & (R > 3.4) & (X + Y < -1)] = P['w']; n[(R <= 4.5) & (R > 3.4) & (X + Y > 2)] = P['s']; n[(R < 1.2)] = P['s']; m = n[..., 3] > 0; z[3 + dy:14 + dy, 3 + dx:14 + dx][m] = n[m]; return z
S['stick'] = stick(0, 0); S['stick_left'] = stick(-3, 0); S['stick_right'] = stick(3, 0); S['stick_down'] = stick(0, 3); S['stick_up'] = stick(0, -3)
S['shoulder'] = pic('''
...kkkkkkkk..
..kwwwwwwbbk.
.kwfFFFFFFfbk
kwfffffffffbk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kwffffffffFsk
kwfFFFFFFFfsk
kbbbbbsssssdk
kkkkkkkkkkkkk'''); SL['shoulder'] = [5, 0, 5, 0]
def plate(seed=4):                                         # flat black with an edge torn into dots: ends of 10, a middle of 24 that repeats; 25 high, top and bottom 7
    r = np.random.default_rng(seed); w, h = 44, 27; m = np.zeros((h, w), bool); m[4:-4, 6:-6] = True
    def edge(n): e = []; c = 0; [(e.append(c), None) for _ in ()]; k = 0; 
    def steps(n, lo, hi):
        o = []; c = 1
        while len(o) < n: c = int(np.clip(c + r.choice([-1, 1]), lo, hi)); o += [c] * int(r.integers(2, 6))
        return o[:n]
    for x, (t, b) in enumerate(zip(steps(w, 0, 2), steps(w, 0, 2))): m[:, x] = False; m[2 + t:h - 2 - b, x] = True
    for y, (l, g) in enumerate(zip(steps(h, 1, 5), steps(h, 1, 5))): e = 5 if y in (2, h - 3) else 3 if y in (3, h - 4) else 0; m[y, :l + e] = False; m[y, w - g - e:] = False
    for x, y in ((7, 0), (36, h - 1), (37, 0), (5, h - 1)): m[y, x:x + 2] = True
    for y, x in ((6, 0), (17, 1), (21, 0), (9, w - 1), (15, w - 2), (20, w - 1)): m[y, x] = True
    a = np.zeros((h, w, 4), 'u1'); a[m] = P['p']; return a
S['plate'] = plate(); SL['plate'] = [10, 9, 10, 9]
def grow(n, w, h=None):                                    # what the engine does with the slices: ends stay, the middle repeats
    a = S[n]; l, t, r, b = SL[n]; H, W = a.shape[:2]; xs = [*range(l), *[l + i % (W - l - r) for i in range(w - l - r)], *range(W - r, W)]; h = h or H; ys = [*range(t), *[t + i % (H - t - b) for i in range(h - t - b)], *range(H - b, H)] if t else range(H); return a[np.ix_(list(ys), xs)]
def stamp(v, a, x, y): i = Image.fromarray(a); v.paste(i, (x, y), i)
def word(v, t, x, y, c='w', line=True):                     # y: the line the letters stand on
    m = text(t); z = np.zeros((m.shape[0] + 2, m.shape[1] + 2), bool); z[1:-1, 1:-1] = m; n = z.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): n |= np.roll(np.roll(z, dy, 0), dx, 1)
    a = np.zeros((*z.shape, 4), 'u1'); a[n & line] = P['k']; a[z] = P[c]; stamp(v, a, x - 1, y - 8)
def cap(name, down=False):                                 # the picture for one key name, letters on it
    if name in ('LMB', 'RMB'): return S['mouse' if down is None else {'LMB': 'mouse_left', 'RMB': 'mouse_right'}[name]]
    if name in ('LS', 'RS'): return S['stick']
    pad = name.startswith('pad '); t = name[4:] if pad else name; sh = t in ('LB', 'RB', 'LT', 'RT'); m = text(t); w = m.shape[1]
    a = (S['button_down' if down else 'button'] if pad and not sh else grow('shoulder', max(13, w + 8)) if sh else grow('key_down' if down else 'key', max(13, w + 8) if len(t) > 1 else 13 + (w + 1) % 2 * 0)).copy(); v = Image.fromarray(a); top = (5 if down else 3) + (1 if pad and not sh else 0) + (-2 if sh else 0) if pad or sh else (7 if down else 4); x = (a.shape[1] - w + 1) // 2; word(v, t, x, top + 7, 'h' if down else 'w', False); return np.array(v)
def prompt(v, names, t, x, y, down=False):                 # x y: the middle
    c = [cap(n, down) for n in names]; w = sum(q.shape[1] + 3 for q in c) + 3 + (text(t).shape[1] if t else -4); W = w + 24; stamp(v, grow('plate', W, 27), x - W // 2, y - 13); X = x - w // 2
    for q in c: stamp(v, q, X, y - 9 + (17 - q.shape[0])); X += q.shape[1] + 3
    t and word(v, t, X + 2, y + 3)
def sheet():
    o = Image.new('RGBA', (128, 128)); x = y = h = 0; it = []
    for n, a in S.items():
        if x + a.shape[1] > 128: x, y, h = 0, y + h + 1, 0
        stamp(o, a, x, y); it.append(dict(name=n, x=x, y=y, w=a.shape[1], h=a.shape[0], px=.5, py=.5, slice=SL.get(n))); x += a.shape[1] + 1; h = max(h, a.shape[0])
    o = o.crop((0, 0, 128, y + h)); o.save(f'{D}/Keys.png'); json.dump(dict(w=128, h=y + h, slice='left, top, right, bottom; the middle repeats, it is not stretched', letters=dict(key=4, key_down=7, button=4, button_down=6, shoulder=1), items=it), open(f'{D}/Keys.json', 'w'), indent=1)
R2 = '/root/real2/Docs/Studio/Test/real_screens_2/'; L = lambda f: Image.open(f).convert('RGB').resize((640, 360), 0)
def real(k):                                               # the real screen and the same one with the new prompt
    if k == 1: a = L(R2 + '1_first_screen.png'); b = a.copy(); c = np.array(L('/root/real/s_1_first_screen.png')); z = np.array(a); z[165:262, 200:400] = c[165:262, 193:393]; b = Image.fromarray(z); prompt(b, ['A', 'D'], 'Walk', 303, 216); return a, b
    if k == 2: a = L(R2 + '2_first_bird.png'); b = a.copy(); b.paste(b.crop((462, 130, 530, 150)), (462, 159)); prompt(b, ['LMB'], 'Strike', 493, 169); return a, b
    a = L(R2 + '8_market.png'); return a, a.copy()
if __name__ == '__main__':
    sheet(); n = sys.argv[1]; G = [L(R2 + '4_lit_fire.png'), L(R2 + '1_first_screen.png'), L(R2 + '2_first_bird.png'), L(R2 + '8_market.png')]; G = [G[1].crop((330, 90, 570, 250)), G[2].crop((400, 180, 640, 340)), G[3].crop((330, 120, 570, 280))]
    for g in G: prompt(g, ['A', 'D'], 'Walk', 62, 20); prompt(g, ['SPACE'], 'Jump - hold it to go higher', 120, 54); prompt(g, ['LMB'], 'Strike', 50, 88); prompt(g, ['F'], 'Heal', 124, 88, True); prompt(g, ['SHIFT'], 'Dash', 190, 88); prompt(g, ['LS'], 'Walk', 46, 124); prompt(g, ['pad A', 'pad B'], 'Jump', 120, 124); prompt(g, ['pad LB'], 'Heal', 196, 124, False)
    o = Image.new('RGB', (1446, 320 * 2 + 170), (12, 11, 16)); [o.paste(g.resize((480 * 2 // 2, 320), 0), (i * 482, 0)) for i, g in enumerate(G)]; [o.paste(g, (i * 250, 330)) for i, g in enumerate(G)]
    z = Image.open(f'{D}/Keys.png'); q = Image.new('RGB', z.size, (120, 128, 116)); q.paste(z, (0, 0), z); o.paste(q.resize((q.width * 4, q.height * 4), 0), (800, 330)); o.save(f'{D}/keys_look.png'); o.save(f'{D}/look_{n}.png')
