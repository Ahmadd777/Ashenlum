# what holds the ends of the nets: a yard on a long rope (first net, left), and lashings to the mesh column (right end, and the second net's left end)
import sys; sys.dont_write_bytecode = True
from PIL import Image; import numpy as np; from view import ART
P = dict(k='1a1014', d='43282b', m='74503f', l='a87d57', h='d6ac70', g='6d6872', G='a8a09c'); S2 = (57, 188)          # screen dot of the net's left end in 7_town_arrival: x -.5, y 11.5
def pic(rows):
    a = np.zeros((len(rows), max(map(len, rows)), 4), 'u1')
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in P: a[y, x] = [int(P[c][i:i + 2], 16) for i in (0, 2, 4)] + [255]
    return Image.fromarray(a)
rope = lambda y: '    klmk    ' if y % 4 < 2 else '    kmdk    '
yard = ['   kkkkk    ', '  kGGggk    ', '  kGkkgk    ', '  kggggk    ', '   kkkkk    ', '  klmmdk    ', '  khlmdk    ', '  klmmdk    ']
pole = lambda i: '  k' + 'lmmd'[:1] + ('m' if i % 9 else 'd') + ('m' if i % 7 else 'k') + 'dk    '
lash = ['  kkkkkkk   ', ' khlhlhmk   ', ' kdmdmdmkkk ', ' khlhlhmlhlk', ' kdmdmdmkkk ', '  kkkkkkk   ']; rag = ['  kkkkkk    ', '   km kd    ', '   kd  k    ', '   k        ']
net_end = pic(yard + [pole(i) for i in range(5)] + lash + [pole(i + 3) for i in range(17)] + lash + [pole(i) for i in range(4)] + rag)
def tie(n):                                               # n dots of double rope, then three turns round the column (18 wide)
    a = np.zeros((13, n + 19), '<U1'); a[:] = ' '
    for x in range(n + 1):
        s = round(1.6 * np.sin(np.pi * x / n))
        for y0, o in ((4, 0), (7, 1)): y = y0 + s * (1 + o) // 2; a[y - 1, x] = 'k' if a[y - 1, x] == ' ' else a[y - 1, x]; a[y, x] = 'lhmd'[(x + o) % 4]; a[y + 1, x] = 'k'
    for j, y in enumerate((1, 5, 9)): a[y - 1, n + 1:n + 18] = 'k'; a[y, n:n + 19] = list('k' + ''.join('hlm'[(x + j) % 3] for x in range(17)) + 'k'); a[y + 1, n:n + 19] = list('k' + ''.join('mmd'[(x + j) % 3] for x in range(17)) + 'k'); a[y + 2, n + 1:n + 18] = 'k'
    return pic([''.join(r) for r in a])
T1, T2 = tie(8), tie(25); W = lambda sx, sy: (round((sx - S2[0]) / 16 - .5, 4), round(11.5 + (S2[1] - sy) / 16, 4))
def compose():
    a = Image.open('/root/real2/Docs/Studio/Test/real_screens_2/7_town_arrival.png').convert('RGB').resize((640, 360), 0); h = Image.open(f'{ART}/Town/hang_855.png').convert('RGBA'); X, Y = S2; put = lambda i, x, y: (a.paste(i, (x, y), i), W(x, y + i.height))[1]
    top = Y - 16; r = {'hang_855 (order -9)': put(h, X - 2, top - 855 + 2), 'net_end (order 5)': put(net_end, X - 5, top), 'net_tie_0 (order 5)': put(T1, 591, 180), 'net_tie_1 (order 5)': put(T2, 574, 230)}; return a, r
if __name__ == '__main__': [i.save(f'{ART}/Town/{n}.png', optimize=True) for n, i in (('net_end', net_end), ('net_tie_0', T1), ('net_tie_1', T2))]; a, r = compose(); print(net_end.size, T1.size, T2.size, r); o = Image.new('RGB', (1500, 900)); o.paste(a.crop((0, 90, 150, 270)).resize((750, 900), 0), (0, 0)); o.paste(a.crop((490, 120, 640, 300)).resize((750, 900), 0), (750, 0)); o.save('/tmp/s/k.png')
