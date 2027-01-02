# The 'wick' on the life bar is his sword: it stands on the mark at 33 %, cold iron above it, ablaze below (strength, not danger).   python3 wick.py -> Wick.png, Wick.json, wick_look.png, wick.gif
import sys; sys.dont_write_bytecode = True
from PIL import Image; import numpy as np, json, os
D = os.path.dirname(os.path.abspath(__file__)); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
C = {k: hx(v) for k, v in dict(k='0a090d', q='33303b', F='5b5666', s='8d7a5f', b='cbb891', d='6e5c4b', c='2a1310', g='7a2a14', r='b5301c', o='f07a1c', y='ffc94a', W='fff4c4', m='9a9186', n='6c6660').items()}
CW, CH, MX, MY = 13, 19, 6, 13                              # the mark: column 6, row 13 = the upper rim of the bar
C.update({k: hx(v) for k, v in dict(A='b3b0b2', B='85828a', D='55525e', h='3a2a24', h_='ffffff').items()})
TIP, FOOT = 2, 11                                           # rows of the blade
def iron(hot=0, chips=True):                                # the blade asleep; hot: how many rows from the top still glow dull red
    a = np.zeros((CH, CW, 4), 'u1')
    for y in range(TIP, FOOT + 1): a[y, 5:8] = [C['A'], C['B'], C['D']]
    a[TIP, 5] = a[TIP, 7] = 0; a[TIP, 6] = C['A']
    if chips: a[5, 7] = 0; a[8, 5] = C['D']
    for y in range(TIP, TIP + hot): m = a[y, :, 3] > 0; a[y][m] = C['r']; a[y, 6] = C['o'] if y < TIP + hot - 1 else C['r']
    return a
def hilt(a, lit=False):
    a[12, 3:10] = [C[c] for c in ('bWWWWWb' if lit else 'FssssFF')]; a[13:17, 6] = C['h']; a[14, 6] = a[16, 6] = C['F']; a[17, 6] = C['b' if lit else 's']; return a
def finish(a, smoke=()):
    m = a[..., 3] > 0; n = np.zeros_like(m); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; a[n & ~m] = C['k']
    for x, y, c in smoke: a[y, x] = C[c]
    return a
SAW = [0, 1, 1, 2, 3, 2]                                    # a lick: narrow above, wide below; it climbs
TIPS = (('.......o', '.....or.o', '.....oWo'), ('......o.r', '....o.oo', '.....oWo'), ('.....o', '....ro.o', '.....oWo.r'), ('....r..o', '......oo', '.....oWo'))
def blaze(f, top=0, wide=0, base=FOOT, tip=True):           # the blade stays a blade, white-hot and straight; red and orange licks tear away from both its edges
    a = np.zeros((CH, CW, 4), 'u1')
    for y in range(max(TIP + 1, top), base + 1):
        cap = {FOOT: 0, FOOT - 1: 1, FOOT - 2: 2}.get(y, 3) + wide
        for side, x0 in ((-1, 5), (1, 7)):
            n = min(SAW[(y + f * 2 + (3 if side > 0 else 0)) % 6] + wide, cap, 4)
            for k in range(1, n + 1): a[y, x0 + side * k] = C['y' if k == 1 and n > 2 else 'r' if k == n and n != 2 else 'o']
        a[y, 5:8] = [C['h_'], C['W'], C['y']]
    if tip:
        for y, l in enumerate(TIPS[f % 4]):
            for x, c in enumerate(l):
                if c in C: a[y, x] = C[c]
    return a
P = {n: finish(hilt(iron())) for n in ('cold', 'near_0', 'near_1')}
for i in range(4): P[f'burn_{i}'] = finish(hilt(blaze(i), True))
def climb(f, top):                                          # fire has come up to row top, above it still iron
    a = iron(); b = blaze(f, top, tip=False); m = b[..., 3] > 0; a[m] = b[m]; a[top - 1, 5:8] = C['y']; a[top - 2, 6] = C['o']; return a
P['catch_0'] = finish(hilt(climb(0, 10), True)); P['catch_1'] = finish(hilt(climb(1, 6), True))
def flash():                                                # one white blink: the whole sword, and a cross of light at its tip
    a = np.zeros((CH, CW, 4), 'u1'); a[0:12, 5:8] = C['W']; a[0, 5] = a[0, 7] = 0; a[3, 1:12] = C['W']; a[2, 4:9] = a[4, 4:9] = C['W']; a[7:12, 4] = a[7:12, 8] = C['y']; a[3, 1] = a[3, 11] = C['y']; return a
P['catch_2'] = finish(hilt(flash(), True)); P['catch_3'] = finish(hilt(blaze(1, wide=1), True)); P['catch_4'] = finish(hilt(blaze(3), True))
def leave(f, rows, hot):                                    # the fire lets go and drops
    a = iron(hot); b = blaze(f, rows, tip=False); m = (b[..., 3] > 0); m[:, 5:8] &= np.arange(CH)[:, None] > rows; a[m] = b[m]; return a
P['out_0'] = finish(hilt(leave(0, 6, 4), True)); a = iron(6); a[9, 3] = a[10, 9] = C['o']; a[10, 3] = C['y']; P['out_1'] = finish(hilt(a)); a = iron(3); a[11, 3] = C['r']; P['out_2'] = finish(hilt(a), ((8, 1, 'm'), (9, 0, 'n'))); P['out_3'] = finish(hilt(iron()), ((8, 0, 'n'),))
MS = dict(near=[300, 300], catch=[60] * 5, burn=[110] * 4, out=[80] * 4)
def save():
    cols = 8; n = list(P); o = np.zeros((-(-len(n) // cols) * CH, cols * CW, 4), 'u1'); [o.__setitem__((slice(i // cols * CH, i // cols * CH + CH), slice(i % cols * CW, i % cols * CW + CW)), P[k]) for i, k in enumerate(n)]; Image.fromarray(o).save(f'{D}/Wick.png', optimize=True)
    json.dump(dict(cw=CW, ch=CH, cols=cols, names=n, mark=[MX, MY], pivot=[(MX + .5) / CW, (CH - MY) / CH], ms=MS, at=dict(screen_dots=[58, 13], cell_upper_left=[52, 0]), about='mark: dot of the cell (from the upper left) that lies on the upper rim of the bar at 33 %; pivot: the same place, its upper edge, in parts of the cell from the lower left. The last six rows are the clamp across the bar: it takes the place of notch / notch_lit. Same place for today\'s bar and for the one in Life.png.'), open(f'{D}/Wick.json', 'w'), indent=0)
# ---- looking ----
FOREST = Image.open('/root/real3/Docs/Studio/Test/real_screens_3/b_0.png').convert('RGB').resize((640, 360), 0); TOWN = Image.open('/root/r4/Docs/Studio/Test/round4/cold/032.jpg').convert('RGB').crop((0, 480, 2560, 1920)).resize((640, 360), 0) if Image.open('/root/r4/Docs/Studio/Test/round4/cold/032.jpg').width == 2560 else Image.open('/root/r4/Docs/Studio/Test/round4/cold/032.jpg').convert('RGB').crop((0, 240, 1280, 960)).resize((640, 360), 0)
LJ = json.load(open(f'{D}/Life.json')); LI = Image.open(f'{D}/Life.png').convert('RGBA'); part = lambda n: next(LI.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])) for i in LJ['items'] if i['name'] == n)
def bar(bg, life, wick, new=False, f=0):
    v = bg.copy(); x = round(88 * life / 100)
    if new:                                                 # the ember bar of Life.png over today's
        t = 0 if life > 66 else 1 if life > 33 else 2; q = part('back'); v.paste(q, (28, 13), q); v.paste(part(f'coal_{t}_{f % 3}'), (29, 14)); v.paste(part('life').crop((0, 0, x, 4)), (29, 14)); q = part(f'front_{f % 3}'); life < 100 and v.paste(q, (29 + x - 1, 14), q); s = part(f'skull_{t}_{f % 2}'); v.paste(s, (14, 0), s)
    else:
        a = np.array(v); cream = bg is FOREST; keep = a[14:18, 29:33].copy(); a[14:18, 32:117] = (123, 44, 38) if cream else (27, 26, 36); a[14:18, 32:29 + x] = (242, 230, 200) if cream else (213, 142, 62); a[14:18, 29:32] = keep[:, :3]; v = Image.fromarray(a)
    w = Image.fromarray(P[wick]); v.paste(w, (52, 0), w); return v
def look():                                                 # four real screens at 1x; then the bar at 2x: life 100, 40, 30; then at 4x: 40 and 30
    R = [(FOREST, 0), (TOWN, 0), (FOREST, 1), (TOWN, 1)]; o = Image.new('RGB', (1300, 1320), (14, 12, 16))
    for j, (bg, n) in enumerate(R):
        o.paste(bar(bg, 30, 'burn_0', n), (j % 2 * 650, j // 2 * 365))
        for i, (l, w) in enumerate(((100, 'cold'), (40, 'near_1'), (30, 'burn_0'))): o.paste(bar(bg, l, w, n).crop((0, 0, 130, 34)).resize((260, 68), 0), (i * 270, 736 + j * 74))
        for i, (l, w) in enumerate(((40, 'cold'), (30, 'burn_1'))): o.paste(bar(bg, l, w, n).crop((8, 0, 88, 34)).resize((320, 136), 0), (j % 2 * 650 + i * 325, 1040 + j // 2 * 140))
    s = Image.open(f'{D}/Wick.png'); b = Image.new('RGBA', s.size, (70, 84, 88, 255)); b.alpha_composite(s); o.paste(b.convert('RGB').resize((s.width * 4, s.height * 4), 0), (830, 736)); o.save(f'{D}/wick_look.png')
def film():
    fr = []; B = 4
    def add(l, w, ms, k): fr.append((l, w, ms, k))
    for l in (100, 78, 58): [add(l, 'cold', 250, k) for k in range(2)]
    for _ in range(2): add(42, 'near_0', 300, 0); add(42, 'near_1', 300, 1)
    [add(26, f'catch_{i}', 60, i) for i in range(5)]; [add(26, f'burn_{i % B}', 110, i) for i in range(16)]; [add(l, f'burn_{i % B}', 110, i) for i, l in enumerate((28, 30, 32))]; [add(36 + i * 4, f'out_{i}', 80, i) for i in range(4)]; [add(60, 'cold', 300, k) for k in range(3)]
    im = []
    for l, w, ms, k in fr:
        o = Image.new('RGB', (644, 360), (14, 12, 16))
        for j, (bg, n) in enumerate(((FOREST, 0), (TOWN, 1))): v = bar(bg, l, w, n, k); o.paste(v.crop((0, 0, 107, 34)).resize((321, 102), 0), (j * 323, 0)); o.paste(v.crop((0, 60, 321, 314)), (j * 323, 106))
        im.append(o)
    im[0].save(f'{D}/wick.gif', save_all=True, append_images=im[1:], duration=[f[2] for f in fr], loop=0)
if __name__ == '__main__': save(); look(); film()
