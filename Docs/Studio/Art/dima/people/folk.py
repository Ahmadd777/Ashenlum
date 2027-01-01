# What all five share: the kit, a soft outline, feathered hands, the sheet writer and the looks.
import os, sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import *
HERE = os.path.dirname(os.path.abspath(__file__))
def blank(k=1., w=90, h=90, ox=40, oy=58): return Pic(w, h, ox, oy, k)
def done(p, ink, keep=()):                             # eyes and strings are set last, dot by dot, and have no line round them
    tidy(p, 3, keep); outline(p, ink); solid(p, ink)
    for f in getattr(p, 'last', []): f()
    return p
def later(p, f): p.last = getattr(p, 'last', []) + [f]
def eye(p, e, ink, lit=None, shut=False):
    x, y = round(e[0] * p.k), round(e[1] * p.k); later(p, lambda: [p.dot((x + i) / p.k, (y + j) / p.k, c) for i, j, c in ([(0, 0, ink), (-1, 0, ink)] if shut else [(0, 0, lit or ink), (-1, 0, ink)] if lit else [(0, 0, ink), (0, 1, ink)])])
def write(name, moves, cols=5):                        # moves: name -> Pic. The middle is 13 dots over the line he stands or sits on
    fr = [(n, image(f())) for n, f in moves.items()]; bb = [q.getbbox() for _, q in fr]; x0, y0, x1, y1 = min(b[0] for b in bb) - 1, min(b[1] for b in bb) - 1, max(b[2] for b in bb) + 1, max(b[3] for b in bb) + 1; x1 += (x1 - x0) % 2; y1 += (y1 - y0) % 2
    w, h = x1 - x0, y1 - y0; cols = min(cols, len(fr)); im = Image.new('RGBA', (w * cols, h * -(-len(fr) // cols))); [im.paste(q.crop((x0, y0, x1, y1)), (i % cols * w, i // cols * h)) for i, (_, q) in enumerate(fr)]
    im.save(f'{HERE}/{name}.png', optimize=True); json.dump(dict(cw=w, ch=h, cols=cols, px=40 - x0, py=58 - 12 - y0, names=[n for n, _ in fr]), open(f'{HERE}/{name}.json', 'w')); print(name, (w, h), 'px,py', 40 - x0, 46 - y0, 'colours', len(im.getcolors(999)) - 1, {n: (59 - b[1] + 0, b[2] - b[0]) for (n, _), b in zip(fr, bb)}); return fr
def key(name, fr, n, k=8, bg=(150, 147, 123)):           # all pictures of one person, big, for looking
    b = [q.getbbox() for _, q in fr]; y0, y1 = min(c[1] for c in b) - 2, max(c[3] for c in b) + 2; o = Image.new('RGB', (sum(c[2] - c[0] + 4 for c in b), y1 - y0), bg); x = 2
    for (_, q), c in zip(fr, b): paste(o, q.crop((c[0], y0, c[2], y1)), x, 0); x += c[2] - c[0] + 4
    big(o, k).save(f'{HERE}/looks/{name}_{n}.png')
