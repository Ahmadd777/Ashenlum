# What the camera would see, put together outside Unity.   py -3 look.py Region x,y x,y ... (camera middle in units; hero drawn on the floor below it)   -> Temp/shots/look.png
import sys, json, numpy as np
from PIL import Image
name = sys.argv[1]; o = f'Assets/Sprites/Pixel/World/{name}'; B = json.load(open(f'Tools/art/pixel/world_{name}.json')); U = 16; W, H = 640, 360
geo = json.load(open(f'Temp/geo/{name}.json', encoding='utf-8-sig')); rooms = [(r['name'], r['box']) for r in geo['rooms']]; X0, YB, X1, Y1 = B['box']
hero = Image.open('Assets/Resources/Pixel/Hero.png').convert('RGBA'); pic = {}; Q = json.load(open('Tools/art/pixel/Hero.json'))['items'][0]
def im(n): pic.setdefault(n, Image.open(f'{o}/{n}.png').convert('RGBA')); return pic[n]
def shot(cx, cy):
    scr = Image.new('RGBA', (W, H), (0, 0, 0, 255)); room = next((n for n, b in rooms if b[0] <= cx <= b[2] and b[1] <= cy <= b[3]), ''); st = 'under' if room in B['under'] and any(b['set'] == 'under' for b in B['back']) else 'open'
    for b in B['back']:
        if b['set'] != st: continue
        s = im(b['name']); off = int(round(cx * U * (1 - b['follow']))) % b['w']; v = int(round((b['h'] - H) * np.clip((Y1 - cy) / (Y1 - YB), 0, 1)))
        for k in (-1, 0, 1, 2): scr.alpha_composite(s.crop((0, v, b['w'], v + H)), (max(0, k * b['w'] - off), 0), (max(0, off - k * b['w']), 0)) if -b['w'] < k * b['w'] - off < W and off - k * b['w'] < b['w'] else None
    L, T = round((cx - X0) * U - W / 2), round((Y1 - cy) * U - H / 2)
    for q in B['black']: x, y = round((q[0] - X0) * U) - L, round((Y1 - q[1] - q[3]) * U) - T; scr.paste((*B['dark'], 255), (x, y, x + int(q[2] * U), y + int(q[3] * U)))
    for q in B['squares']:
        x, y = round((q['at'][0] - X0) * U) - L, round((Y1 - q['at'][1] - q['at'][3]) * U) - T; s = im(q['name'])
        if x < W and y < H and x + s.width > 0 and y + s.height > 0: t = Image.new('RGBA', (W, H)); t.paste(s, (x, y)); scr.alpha_composite(t)
    m = max((a for a in geo['maps'] if a['solid']), key=lambda a: len(a['rows'])); g = m['rows']; gx = int(cx - m['x']); gy = int(cy - m['y'])
    while gy > 0 and 0 <= gx < len(g[0]) and g[gy][gx] != '#': gy -= 1
    fy = round((Y1 - (m['y'] + gy + 1)) * U) - T; h = hero.crop((Q['x'], Q['y'], Q['x'] + Q['w'], Q['y'] + Q['h'])); bb = h.getbbox(); scr.alpha_composite(h.crop(bb), (W // 2 - 20, max(0, min(H - 1, fy - (bb[3] - bb[1])))))
    return scr.convert('RGB')
at = [tuple(map(float, a.split(','))) for a in sys.argv[2:]]; n = len(at); k = 2 if n <= 4 else 1; cols = 2 if n > 1 else 1; out = Image.new('RGB', (cols * (W * k + 6), ((n + cols - 1) // cols) * (H * k + 6)))
for i, p in enumerate(at): out.paste(shot(*p).resize((W * k, H * k), Image.NEAREST), ((i % cols) * (W * k + 6), (i // cols) * (H * k + 6)))
out.save('Temp/shots/look.png')
