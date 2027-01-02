# the menu as it should live: layers, ash, lettering. 24 s, one whole round.   python3 menu_live.py out.mp4
import sys, json, math, os, subprocess
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{H}/../../dima/letters')
from letters import title, plate, grow, text, pic, SKULL, PL, measure
L = f'{H}/../menu/layers/'; J = json.load(open(L + 'layers.json')); Z = 3; FPS = 30
big = lambda f: (lambda i: i.resize((i.width * Z, i.height * Z), 0))(Image.open(L + f).convert('RGBA'))
lay = [(l['order'], l, [big(f) for f in l['files']]) for l in J['layers']]; ash = [(a['order'], a, big(a['file'])) for a in J['ash']]
words = ('Continue', 'New Game', 'Saves', 'Options', 'Quit')
def ui(chosen, mark):
    v = Image.new('RGBA', (640, 360)); put = lambda a, x, y: v.alpha_composite(Image.fromarray(a), (int(x), int(y))); t = title()[0]; put(t, 320 - t.shape[1] // 2, 52)
    for i, w in enumerate(words):
        y = 151 + round(i * 33.3); c = i == chosen; put(grow(plate('chosen' if c else 'normal'), 164, PL, 12, 0, 12, 0), 238, y); text(v, w, 320, y + 6, 'ember' if c else 'bone', 1, True)
        if c: put(pic(SKULL[mark]), 320 - measure(w.upper()) // 2 - 21, y + 4)
    return v.resize((1920, 1080), 0)
U = {(c, m): ui(c, m) for c in range(5) for m in (0, 1)}; order = [0, 1, 2, 3, 4, 3, 2, 1]
def frame(t):
    dx, dy = 8 * math.sin(2 * math.pi * t / 24), 3 * math.sin(2 * math.pi * t / 12 + 1)
    v = Image.new('RGBA', (1920, 1080))
    for o, l, f in sorted(lay + ash, key=lambda q: q[0]):
        if 'move' in l: i = f[int(t / l['seconds']) % len(f)] if l['seconds'] else f[0]; v.alpha_composite(i.crop((a := 60 + round(dx * l['move'] * Z), b := 30 + round(dy * l['move'] * Z), a + 1920, b + 1080)))
        else:
            ox, oy = int(t * l['drift_dots_per_second']) * Z % f.width, int(t * l['fall_dots_per_second']) * Z % f.height
            for x in range(ox - f.width, 1920, f.width):
                for y in range(oy - f.height, 1080, f.height): s = f.crop((max(0, -x), max(0, -y), f.width, f.height)); v.alpha_composite(s, (max(0, x), max(0, y))) if s.width and s.height else None
    v.alpha_composite(U[order[int(t / 3) % 8], int(t / .18) % 2]); return v.convert('RGB')
if __name__ == '__main__':
    p = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r {FPS} -i - -c:v libx264 -crf 16 -pix_fmt yuv420p'.split() + [sys.argv[1]], stdin=subprocess.PIPE)
    for k in range(24 * FPS): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
