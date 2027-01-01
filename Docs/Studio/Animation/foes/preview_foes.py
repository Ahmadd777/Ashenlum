# Old above (what the game has today: its sheets, its Clips.json), new below. The same brain and the same paths for both.    python3 preview_foes.py OUT.mp4
# (since the bite was split: the new row shows only Bite here and stands still after .28; the whole of it is in preview_stuck.py)
import os, sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont
import foes_flow as F
CW, CH, K, FL = 168, 150, 4, 138; END = 6.5
SH = os.path.join(F.ROOT, 'Tools', 'art', 'pixel', 'sheets', 'foes'); GAME = os.path.join(F.ROOT, 'Assets', 'Sprites', 'Pixel', 'Foes')
def cells(js, png): j = json.load(open(js)); im = Image.open(png).convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return {n: im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)) for i, n in enumerate(j['names'])}, j['px'], j['py']
book = lambda f: {c['clip']: c for c in json.load(open(f))['items']}
OLDC, NEWC = book(os.path.join(SH, 'Clips.json')), book(os.path.join(F.HERE, 'Clips_foes.json'))
def one(f): return dict(frames=[f], at=[0], end=10, loop=True)
OLDC.update({'Scavenger/Feed': dict(frames=[f'idle_{i}' for i in range(4)], at=[0, 18, 36, 54], end=72, loop=True), 'Scavenger/Notice': one('idle_0'), 'Scavenger/Turn': one('idle_0'), 'Scavenger/Hurt': one('hurt_0'), 'Scavenger/Dead': one('dead_0'), 'Scavenger/Stand': one('idle_0'), 'Pegion/PullUp': OLDC['Pegion/Fly'], 'Pegion/Struck': one('fly_0'), 'Pegion/Tumble': one('fly_0'), 'Pegion/Dead': one(None)}); NEWC['Scavenger/Stand'] = one('idle_0')
W = F.WEAVER; OW = dict(hang=(('hang_0', 'hang_1'), .4, 1), mend=(('hang_0', 'hang_1'), .4, 1), tell=(('tell_0', 'tell_1', 'tell_2', 'tell_3'), .2, 0), dive=(('dive_0', 'dive_1'), .06, 1), stuck=(('stuck_0', 'stuck_1', 'stuck_2', 'stuck_3'), .12, 1), climb=(('climb_0', 'climb_1'), .15, 1), hurt=(('stuck_0',), .1, 1))      # its real pace lives in TownAssets.cs, which is not in this copy: guessed
def pic(new, who, clip, t):
    if who == 'Weaver': fr, d, lo = (W[clip]['frames'], W[clip]['frameTime'], W[clip]['loop']) if new else OW[clip]; i = int(t / d + 1e-6); return fr[i % len(fr) if lo else min(i, len(fr) - 1)]
    c = (NEWC if new else OLDC)[f'{who}/{clip}']; t = t * 100 + 1e-6; t = t % c['end'] if c['loop'] else t; return c['frames'][max(i for i, a in enumerate(c['at']) if a <= t)]
def track(who, L):                                          # L: clip, seconds, where (function of seconds -> x, y up), facing
    out = []; T = 0
    for clip, d, pos, face in L: out.append((T, clip, pos, face)); T += d
    return who, out
def sc(x0, v): return lambda t: (x0 + v * t, 0)
SCA = track('Scavenger', [('Walk', .7, sc(64, -24), -1), ('Turn', .3, sc(47, 0), 1), ('Feed', .75, sc(47, 0), 1), ('Notice', .52, sc(47, 0), 1), ('Walk', .7, sc(47, 24), 1), ('Prepare', .85, sc(64, 0), 1), ('Bite', 1.17, lambda t: (64 + 8 * min(1, t / .1), 0), 1), ('Hurt', .26, lambda t: (72 - 7 * (1 - math.exp(-t * 14)), 0), 1), ('Stand', .12, sc(65, 0), 1), ('Dead', 2, lambda t: (65 - 9 * (1 - math.exp(-t * 9)), 0), 1)])
def fly(x0, y0, x1, y1, d): return lambda t: (x0 + (x1 - x0) * F.EASE['s'](min(1, t / d)), y0 + (y1 - y0) * F.EASE['s'](min(1, t / d)))
PEGI = track('Pegion', [('Fly', 1.38, fly(30, 84, 92, 100, 1.38), 1), ('Prepare', .8, lambda t: (92, 100), 1), ('Attack', .36, lambda t: (92, 100 - 192 * t), 1), ('PullUp', .34, lambda t: (92 + 40 * t, 31 + 30 * t), 1), ('Fly', .92, fly(105.6, 41, 92, 100, .92), -1), ('Prepare', .8, lambda t: (92, 100), 1), ('Attack', .16, lambda t: (92, 100 - 192 * t), 1), ('Struck', .14, lambda t: (92 - 90 * t, 69 + 60 * t), 1), ('Tumble', .47, lambda t: (79.4 - 40 * t, 77 + 40 * t - 398 * t * t), 1), ('Dead', 3, lambda t: (60.6, 7), 1)])
WEAV = track('Weaver', [('hang', .55, lambda t: (70, 118), 1), ('mend', 1.43, lambda t: (70, 118), 1), ('tell', .8, lambda t: (70 + round(math.sin(t * 60)), 118 + 8 * t / .8), 1), ('dive', .106, lambda t: (70, 126 - 416 * t), 1), ('stuck', 1.25, lambda t: (70 + math.sin(t * 7) * 8 * (1 - t / 1.25), 82 + abs(math.sin(t * 9)) * 5.6 * (1 - t / 1.25)), 1), ('climb', .32, lambda t: (70, 82 + 112 * t), 1), ('hang', .7, lambda t: (70, 118), 1), ('hurt', .18, lambda t: (70, 118), 1), ('hang', 9, lambda t: (70, 118), 1)])
H = F.S; import kit; HERO = kit.hero()
def still(t, C):
    im = Image.new('RGB', (CW * 3 + 4, CH * 2 + 4), (16, 14, 22)); said = []
    for new in (0, 1):
        for c, (who, L) in enumerate((SCA, PEGI, WEAV)):
            b = Image.new('RGB', (CW, CH), (96, 90, 104)); d = ImageDraw.Draw(b); d.rectangle((0, FL + 1, CW, CH), fill=(38, 35, 48)); d.line((0, FL + 1, CW, FL + 1), fill=(150, 140, 150)); [d.line((x, FL + 3, x, FL + 5), fill=(96, 90, 108)) for x in range(8, CW, 24)]
            T, clip, pos, face = [q for q in L if q[0] <= t + 1e-9][-1]; x, y = pos(t - T); n = pic(new, who, clip, t - T); said.append(n); hx = {'Scavenger': 128, 'Pegion': 100, 'Weaver': 116}[who]; h = HERO.transpose(Image.FLIP_LEFT_RIGHT); b.paste(h, (hx - h.width // 2, FL + 1 - h.height), h)
            if who == 'Weaver': d.line((int(x), 0, int(x), FL - int(round(y)) - 2), fill=(214, 206, 184))
            if n: g, px, py = C[new][who]; g = g[n]; g = g if face > 0 else g.transpose(Image.FLIP_LEFT_RIGHT); up = 14 if who == 'Scavenger' else 0; b.paste(g, (int(round(x)) - (px if face > 0 else g.width - px), FL - int(round(y)) - py - (12 if who == 'Scavenger' else 0)), g)
            im.paste(b, (c * (CW + 2), new * (CH + 4)))
    return im, said
def load():
    o, n = {}, {}
    for w in F.SETS: o[w] = cells(f'{SH}/{w}.json', f'{GAME}/{w}.png'); n[w] = cells(f'{F.HERE}/{w}/{w}.json', f'{F.HERE}/{w}/{w}.png')
    return o, n
if __name__ == '__main__':
    C = load()
    if sys.argv[1] == 'strip':                              # a b step [column]: to look at
        a, b, st = map(float, sys.argv[2:5]); col = int(sys.argv[5]); I = [a + i * st for i in range(int((b - a) / st + .5))]; k = 2; n = 1900 // (CW * k); o = Image.new('RGB', (n * CW * k, -(-len(I) // n) * (CH * 2 + 4) * k)); d = ImageDraw.Draw(o)
        y0, y1 = (map(int, sys.argv[6:8]) if len(sys.argv) > 7 else (0, CH)); ch = (y1 - y0) * 2; n = 10; o = Image.new('RGB', (n * CW * k, -(-len(I) // n) * (ch + 4) * k)); d = ImageDraw.Draw(o)
        for i, t in enumerate(I):
            im, said = still(t, C); z = Image.new('RGB', (CW, ch + 4)); x = col * (CW + 2); z.paste(im.crop((x, y0, x + CW, y1)), (0, 0)); z.paste(im.crop((x, CH + 4 + y0, x + CW, CH + 4 + y1)), (0, y1 - y0 + 1)); z = z.resize((CW * k, z.height * k), 0); X, Y = i % n * CW * k, i // n * z.height; o.paste(z, (X, Y)); d.text((X + 3, Y + 2), f'{t:.2f} {said[col]} / {said[3 + col]}', fill=(255, 255, 140))
        for i, t in (): im, said = still(t, C); z = im.crop((col * (CW + 2), 0, col * (CW + 2) + CW, im.height)).resize((CW * k, im.height * k), 0); X, Y = i % n * CW * k, i // n * im.height * k; o.paste(z, (X, Y)); d.text((X + 3, Y + 2), f'{t:.2f} {said[col]} / {said[3 + col]}', fill=(255, 255, 140))
        o.save('/tmp/t/fs.png'); print(o.size); sys.exit()
    w, h = (CW * 3 + 4) * K, (CH * 2 + 4) * K; w -= w % 2; f = ImageFont.load_default(26); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE); N = int(END * 60)
    for k, word in ((1, 'true speed'), (4, '1/4 speed')):
        for i in range(N):
            b = still(i / 60, C)[0].resize((w, h), 0); d = ImageDraw.Draw(b); d.text((14, 8), 'OLD', fill=(250, 240, 210), font=f); d.text((14, 8 + (CH + 4) * K), 'NEW', fill=(250, 240, 210), font=f); d.text((w - 190, 8), word, fill=(250, 240, 210), font=f); z = b.tobytes(); [p.stdin.write(z) for _ in range(k)]
    p.stdin.close(); p.wait(); print(N * 5 / 60, 's', (w, h), os.path.getsize(sys.argv[1]) / 1e6, 'MB')
