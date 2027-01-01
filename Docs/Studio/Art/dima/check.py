# patches under three dots, and the cells on three grounds
from kit import *
def patches(im):
    a = np.array(im).astype(int); k = np.where(a[..., 3] > 0, a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2], -1); seen = np.zeros(k.shape, bool); out = []
    for y, x in np.argwhere(k >= 0):
        if seen[y, x]: continue
        st = [(y, x)]; seen[y, x] = True; n = 0
        while st:
            b, c = st.pop(); n += 1
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    Y, X = b + i, c + j
                    if 0 <= Y < k.shape[0] and 0 <= X < k.shape[1] and not seen[Y, X] and k[Y, X] == k[y, x]: seen[Y, X] = True; st.append((Y, X))
        if n < 3: out.append('%06x' % k[y, x])
    return out
for n in ('Scavenger', 'Pegion'):
    j = json.load(open(f'{HERE}/{n}.json')); im = Image.open(f'{HERE}/{n}.png'); w, h = j['cw'], j['ch']; o = json.load(open(f'{ROOT}/Tools/art/pixel/sheets/foes/{n}.json')); assert o['names'] == j['names'] and set(o) == set(j); assert set(np.unique(np.array(im)[..., 3])) == {0, 255}
    for i, m in enumerate(j['names']): c = im.crop((i % j['cols'] * w, i // j['cols'] * h, i % j['cols'] * w + w, i // j['cols'] * h + h)); b = c.getbbox(); print(m, 'x', b[0] - j['px'], b[2] - 1 - j['px'], 'up', j['py'] - b[1], 'down', b[3] - 1 - j['py'], patches(c))
