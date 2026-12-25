# The little that stands on the screen all the time, in dots: his skull (whole, cracked, burning), the bar, the dash marks and the two gifts.   py -3 hud.py
# A good game gives it a corner and no more (pixel_gap.md): bar 88 x 4 dots, the skull 18, everything else 9.
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from small import grid, put, SKULL
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); os.chdir(ROOT)
PAL = dict(w='f9eecb', b='d0ab80', s='7a5058', k='0a090d', y='ffc94a', o='f07a1c', r='b5301c', W='fff4c4', g='a89c86', G='5d564c', d='1b1a20', e='3a3640')
def flame(small): return grid('''
...o......
..oo..r...
..oyo.....
.oyyoo....
.oyWyyo...
oyyWWyyo..
oyWWWWyoo.
''' if small else '''
....r.........
..r..o....r...
.....oo.......
..o.oyo..o....
.oo.oyyo.oo.r.
.oyooyyyooyo..
royyyyWyyyyo..
.oyWyWWWyWyoo.
ooyWWWWWWWWyo.
''')
def face(state):
    g = np.full((22, 20), '.', '<U1'); f = flame(state < 2)
    if state == 0: put(g, f, 2, 6)
    elif state == 1: put(g, f[2:], 3, 8)
    else: put(g, f, 1, 4)
    put(g, SKULL, 3, 12)
    if state: [g.__setitem__((y, x), 'k') for y, x in ((12, 7), (13, 8), (14, 8), (14, 9), (15, 10), (13, 6))]
    if state == 2: [g.__setitem__((y, x), 'o') for y, x in ((13, 8), (14, 9), (15, 7), (15, 6))]; g[15, 7] = 'W'
    h = g.copy(); H, W = g.shape                         # one dark dot around it: it must be seen before a bright sky too
    for y in range(H):
        for x in range(W):
            if g[y, x] == '.' and any(0 <= y + b < H and 0 <= x + a < W and g[y + b, x + a] != '.' for b, a in ((0, 1), (0, -1), (1, 0), (-1, 0))): h[y, x] = 'k'
    return h
S = dict(face_0=face(0), face_1=face(1), face_2=face(2),
  frame=grid('kkkkk\nkdddk\nkdddk\nkdddk\nkdddk\nkkkkk'), dot=grid('w'),
  pip_on=grid('..k..\n.kwk.\nkwwbk\n.kbk.\n..k..'), pip_off=grid('..k..\n.kek.\nkeeek\n.kek.\n..k..'),
  burst=grid('.....k.....\n.k..kyk..k.\nkbk.kyk.kbk\nkwbkkWkkbwk\nkwwbkWkbwwk\n.kwwbWbwwk.\n..kwwWwwk..\n...kkWkk...\n....kyk....\n.....k.....'),
  shot=grid('........kk.\n......kkok.\n....kkoyok.\n..kkoyyWok.\n.kryyWWWyok\nkroyyWWyok.\n.kkroyyok..\n...kkrok...\n.....kk....'))
def main():
    w = sum(v.shape[1] + 1 for v in S.values()); h = max(v.shape[0] for v in S.values()); o = np.zeros((h, w, 4), np.uint8); x = 0; items = []
    for n, g in S.items():
        for yy in range(g.shape[0]):
            for xx in range(g.shape[1]):
                if g[yy, xx] != '.': c = PAL[g[yy, xx]]; o[yy, x + xx] = [int(c[i:i + 2], 16) for i in (0, 2, 4)] + [255]
        items.append(dict(name=n, x=x, y=0, w=g.shape[1], h=g.shape[0], px=.5, py=.5)); x += g.shape[1] + 1
    Image.fromarray(o).save('Assets/Sprites/Pixel/Hud.png'); json.dump(dict(w=w, h=h, items=items), open('Tools/art/pixel/Hud.json', 'w'))
    q = Image.new('RGB', (w + 4, h * 2 + 6), (28, 30, 38)); q.paste((120, 130, 120), (0, h + 3, w + 4, h * 2 + 6)); im = Image.fromarray(o); q.paste(im, (2, 2), im); q.paste(im, (2, h + 4), im); q.resize((q.width * 8, q.height * 8), 0).save('Temp/shots/hud_new.png')
main()
