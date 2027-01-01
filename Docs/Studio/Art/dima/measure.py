# every frame against the limits. Height: rows from the sole line up (flying: all rows). Length: columns; for the dive the longest straight line through the bird, nail included, smear left out
from kit import *; import pegion as pg
bad = 0
def row(n, what, v, lo, hi): global bad; ok = lo <= v <= hi; bad += not ok; print(f'{n:18}{what:22}{v:6.1f}   {lo}..{hi}   {"ok" if ok else "TOO MUCH" if v > hi else "TOO LITTLE"}')
for s in ('Scavenger', 'Pegion'):
    j = json.load(open(f'{HERE}/{s}.json')); im = Image.open(f'{HERE}/{s}.png'); w, h, c = j['cw'], j['ch'], j['cols']
    for i, n in enumerate(j['names']):
        b = im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)).getbbox(); H, L, tip = b[3] - b[1], b[2] - b[0], b[2] - 1 - j['px']; m = n[:4]
        if s == 'Scavenger':
            row(f'{s[:4]} {n}', 'height', j['py'] + 13 - b[1] + 1, 0, {'walk': 32, 'idle': 32}.get(m, 54)); m in ('walk', 'idle') and row(f'{s[:4]} {n}', 'length', L, 0, 60); m == 'walk' and row(f'{s[:4]} {n}', 'beak ahead', tip, 0, 38); n in ('bite_0', 'bite_1') and row(f'{s[:4]} {n}', 'beak ahead', tip, 48, 50); assert b[3] - 1 - j['py'] == 13
        elif m != 'dive': row(f'{s[:4]} {n}', 'height', H, 0, 38)
        else: y, x = np.nonzero(pg.dive(int(n[-1]), False).full()); q = np.stack([x, y], 1); row(f'{s[:4]} {n}', 'longest line', np.sqrt(((q[:, None] - q[None]) ** 2).sum(-1)).max() + 1, 0, 46)
j = json.load(open(f'{HERE}/Kiwi.json')); im = Image.open(f'{HERE}/Kiwi.png'); w, h, c = j['cw'], j['ch'], j['cols']; LOOSE = [(240, 192, 80), (168, 116, 46), (255, 246, 216)]    # flying grain and the glint are not the bird
import kiwi as kw
for i, n in enumerate(j['names']):
    p = kw.MOVES[n](); a = np.array(im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))); k = a[..., 3] > 0; seen = np.zeros_like(k); st = [(j['py'] - 4 + 0, j['px'] - 4)]; seen[st[0]] = True; assert k[st[0]], n
    while st:
        y, x = st.pop()
        for Y, X in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= Y < h and 0 <= X < w and k[Y, X] and not seen[Y, X] and tuple(a[Y, X, :3]) != LOOSE[2]: seen[Y, X] = True; st.append((Y, X))
    y, x = np.nonzero(seen); m = n[:4]; row(f'Kiwi {n}', 'height', j['py'] + 9 - y.min() + 1, 0, 32 if m == 'warn' else 24); row(f'Kiwi {n}', 'length', x.max() - x.min() + 1, 0, 50 if n in ('run_0', 'run_2', 'stab_1') else 46); row(f'Kiwi {n}', 'lowest row', y.max() - j['py'], 9, 9); print(' ' * 18, 'beak ahead', x.max() - j['px'])
print('all pass' if not bad else f'{bad} FAIL')
