# The bar as a fuse: what he has lost is not gone, it lies there as coal and feeds the fire on his skull.   python3 life.py n
import os, sys, json, re; import numpy as np; from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{D}/../../../../..'); W, H = 88, 4
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
PAL = {k: hx(v) for k, v in dict(w='f9eecb', b='d0ab80', s='7a5058', k='0a090d', y='ffc94a', o='f07a1c', r='b5301c', W='fff4c4', L='f2e6c8', i='8a7c68', c='1a0d0c', d='2a1310', e='3f1a13', f='57200f', g='7a2a14').items()}
def pic(rows): rows = [r for r in rows.strip().split('\n')]; w = max(map(len, rows)); a = np.zeros((len(rows), w, 4), np.uint8); [a.__setitem__((y, x), PAL[ch]) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in PAL]; return a
SK = re.search(r"SKULL = grid\('''\n?(.*?)'''", open(f'{ROOT}/Tools/art/pixel/small.py').read(), re.S).group(1)
FIRE = {0: ('''
....r.......
....o.......
...oo..r....
..oyo.......
.oyyoo......
.oyWyyo.....
oyyWWyyo....
oyWWWWyoo...''', '''
.....r......
...o........
...oo.r.....
..oyyo......
.oyyyo......
.oyWyyoo....
oyyWWyyo....
oyWWWWyoo...'''), 1: ('''
.....r.......
..r..o.......
.....oo..r...
.o..ooo......
.oo.oyo..o...
..oooyyo.o...
.ooyyyyooo...
.oyyWWyyoyo..
ooyWWWWyyyo..
oyWWWWWWyyoo.
oyWWWWWWWyyo.''', '''
......r......
.r...oo......
....oo....r..
..o.oyo......
..oooyoo.o...
.oo.oyyo.oo..
.ooyyyyoooo..
.oyyWWyyyyo..
ooyyWWWyyyoo.
oyWWWWWWyyo..
oyWWWWWWWyyo.'''), 2: ('''
......r.........
..r...o....r....
......oo........
...o..oo..o.....
r..oo.oyo.o...r.
...oo.oyoooo....
..ooyooyyooo.o..
..oyyoyyyyoo.oo.
.ooyyyyWyyyooyo.
.oyyWyyWWyyyoyo.
ooyWWWWWWWyyyyoo
oyyWWWWWWWWyyyo.
oyWWWWWWWWWWyyo.
oyWWWWWWWWWWWyo.''', '''
.......r........
.r....o.........
.....oo....r....
.....oyo..o.....
..o..oyo..oo...r
r.oo.oyyo.oo....
..ooooyyoooo..o.
.ooyooyyyyoo.oo.
.oyyyyyWyyyooyo.
.ooyWyWWWyyyyoo.
oyyWWWWWWWyyyyo.
oyyWWWWWWWWyyyo.
oyWWWWWWWWWWyyo.
oyWWWWWWWWWWWyo.''')}
CRACK = ((4, 0), (5, 1), (5, 2), (6, 2), (7, 3), (3, 1))
def skull(t, f):                                           # 24 x 26; the skull itself never moves between the tiers
    a = np.zeros((26, 24, 4), np.uint8); fl = pic(FIRE[t][f]); sk = pic(SK); oy = 15; ox = 5; y0 = oy + (3, 3, 3)[t] - fl.shape[0]; x0 = ox - (1, 2, 4)[t]; n_ = (9, 11, 13)[t]; fl[-4:, n_:] = 0                  # low down the fire keeps to the left: the last dots of life lie right beside it
    for s, y, x in ((fl, y0, x0), (sk, oy, ox)): m = s[..., 3] > 0; a[y:y + s.shape[0], x:x + s.shape[1]][m] = s[m]
    if t: [a.__setitem__((oy + y, ox + x), PAL['k' if t == 1 else 'o' if i % 2 else 'W']) for i, (x, y) in enumerate(CRACK)]
    m = a[..., 3] > 0; n = np.zeros_like(m); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; a[n & ~m] = PAL['k']; return a
def coal(t, f):                                            # lumps of it, lower than the bone: the upper row stays black
    r = np.random.default_rng(5); a = np.zeros((H, W, 4), np.uint8); a[:] = PAL['c']; lo, hi = (('d', 'e'), ('e', 'f'), ('f', 'g'))[t]; x = 0; spots = []
    while x < W:
        w = int(r.integers(3, 7)); h = int(r.integers(2, 4)); a[H - h:, x:x + w - 1] = PAL[lo]; a[H - h, x:x + w - 2] = PAL[hi]; spots.append((x + int(r.integers(0, max(1, w - 2))), H - int(r.integers(1, h + 1)), r.random())); x += w
    for i, (x, y, q) in enumerate(spots):
        on = (i + f) % 3 != 0; lim = (.30, .6, .8)[t]
        if q < lim and x < W - 1: a[y, x] = PAL[(('g', 'e'), ('r', 'g'), ('o', 'r'))[t][0 if on else 1]]; t == 2 and on and q < .2 and a.__setitem__((y, x + 1), PAL['y'])
    return a
def back(): a = np.zeros((H + 2, W + 2, 4), np.uint8); a[:] = PAL['k']; return a
S = dict(back=back(), life=np.broadcast_to(np.array(PAL['L'], np.uint8), (H, W, 4)).copy())
S.update({f'coal_{t}_{f}': coal(t, f) for t in range(3) for f in range(3)}); S.update({f'skull_{t}_{f}': skull(t, f) for t in range(3) for f in range(2)})
S.update(front_0=pic('bo\nby\nro\nbr'), front_1=pic('by\nro\nbo\nro'), front_2=pic('ro\nbo\nby\nbo'), notch=pic('.k.\n.k.\n.k.\n.k.\nkkk\nkik\n.k.'), notch_lit=pic('.k.\n.k.\n.k.\n.k.\nkkk\nkok\n.k.'))
def rim(c): a = np.zeros((H + 4, W + 4, 4), np.uint8); a[0, 1:-1] = a[-1, 1:-1] = a[1:-1, 0] = a[1:-1, -1] = PAL[c]; return a
S.update(last_0=rim('r'), last_1=rim('o'))
AT = dict(bar=(29, 14), skull=(14, 0))                     # dots from the upper left corner of the screen: the first dot of the life; the corner of the skull's cell
def put(v, n, x, y, cut=None): i = Image.fromarray(S[n]); i = i.crop(cut) if cut else i; v.paste(i, (x, y), i)
def draw(v, hp, f=0):
    t = 0 if hp > 66 else 1 if hp > 33 else 2; n = W if hp >= 100 else max(1, int(W * hp / 100)); x, y = AT['bar']
    hp <= 20 and put(v, f'last_{f // 2 % 2}', x - 2, y - 2); put(v, 'back', x - 1, y - 1); put(v, f'coal_{t}_{f % 3}', x + n, y, (n, 0, W, H)) if n < W else 0; put(v, 'life', x, y, (0, 0, n, H)); n < W - 2 and put(v, f'front_{f % 3}', x + n, y)
    for q in (66, 33): put(v, 'notch_lit' if hp <= q else 'notch', x + round(W * q / 100) - 1, y)
    put(v, f'skull_{t}_{f % 2}', *AT['skull']); return v
def sheet():
    w = 92; items = []; x = y = h = 0; o = Image.new('RGBA', (w, 200))
    for n, a in S.items():
        if x + a.shape[1] > w: x, y, h = 0, y + h + 1, 0
        o.paste(Image.fromarray(a), (x, y)); items.append(dict(name=n, x=x, y=y, w=a.shape[1], h=a.shape[0], px=.5, py=.5)); x += a.shape[1] + 1; h = max(h, a.shape[0])
    o = o.crop((0, 0, w, y + h)); o.save(f'{D}/Life.png', optimize=True); json.dump(dict(w=w, h=y + h, at=AT, items=items), open(f'{D}/Life.json', 'w'))
SH = [(n, Image.open(f'/root/real/{f}.png').convert('RGB').resize((640, 360), 0)) for n, f in (('forest', 's_1_first_screen'), ('arcade', 's_4_arcade_scavenger'), ('town', 's_5_lift_top'))]
def clean(s):                                              # the old bar is painted out with what lies left and under it
    a = np.array(s); g = a[20:31, 34:48].copy(); a[0:31, 12:120] = a[0:31, 130:238]; a[20:31, 34:48] = g; return Image.fromarray(a)
if __name__ == '__main__':
    sheet(); HP = (100, 66, 50, 33, 20, 5); k = 3; w, h = 124, 32; o = Image.new('RGB', (3 * (w * k + 6), 6 * (h * k + 4) + 6 * 34 + 10), (12, 11, 16))
    for c, (n, s) in enumerate(SH):
        for r, hp in enumerate(HP): v = draw(clean(s), hp, r).crop((8, 0, 8 + w, h)); o.paste(v.resize((w * k, h * k), 0), (c * (w * k + 6), r * (h * k + 4))); ImageDraw.Draw(o).text((c * (w * k + 6) + w * k - 40, r * (h * k + 4) + h * k - 14), f'{hp} %', fill=(255, 255, 255)); o.paste(v, (c * (w * k + 6), 6 * (h * k + 4) + 6 + r * 34))
    o.save(f'{D}/look_{sys.argv[1]}.png'); o.save(f'{D}/life_look.png')
    b = Image.new('RGB', (26 * 6, 27), (70, 84, 84)); [b.paste(Image.fromarray(S[n]), (i * 26, 0), Image.fromarray(S[n])) for i, n in enumerate(k_ for k_ in S if 'skull' in k_)]; b.resize((b.width * 7, b.height * 7), 0).save('/tmp/sk.png')
    L = lambda c: .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; print('brightness: life', round(L(PAL['L'])), 'coal mean', [round(np.mean([L(p) for p in S[f'coal_{t}_0'].reshape(-1, 4)])) for t in range(3)], 'hot dots %', [round(100 * np.mean([L(p) > 75 for p in S[f'coal_{t}_0'].reshape(-1, 4)]), 1) for t in range(3)])
