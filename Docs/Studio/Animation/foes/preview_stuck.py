# The Scavenger's bite, both ends of it, in Emberfall.   python3 preview_stuck.py OUT.mp4 | strip A B STEP     a: he steps back, it hangs in the floor, three double blows. b: he stands, is hit, it is free at once. c: nobody strikes it
import sys, os, json, subprocess; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{HERE}/../people')
import preview_people as P; from PIL import Image, ImageDraw
G, px, py, w = P.cells(f'{HERE}/Scavenger', 'Scavenger'); C = {c['clip'].split('/')[1]: c for c in json.load(open(f'{HERE}/Clips_foes.json'))['items'] if c['sheet'] == 'Scavenger'}; PLATE = Image.open(f'{HERE}/../people/plates/passage.png').convert('RGB'); Y = 310; X0 = 292; BOX = (222, 152, 542, 332); HIT = .08
def pic(clip, t): c = C[clip]; h = t * 100 + 1e-6; h = h % c['end'] if c['loop'] else h; return c['frames'][max(i for i, a in enumerate(c['at']) if a <= h)]
def run(L, t):                                             # L: (start, clip, x, speed, flip); the last one that has begun
    q = [q for q in L if q[0] <= t + 1e-9][-1]; return q[1], t - q[0], q[2] + q[3] * (t - q[0]), q[4:]
def light(png, js): im = Image.open(png).convert('RGBA'); return [(im.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'])), q['px'] * q['w'], q['h'] - q['py'] * q['h']) for q in json.load(open(js))['items']]
ROOT = f'{HERE}/../../../..'; SPARK = {False: light(f'{ROOT}/spark/Assets/Resources/Pixel/Hit.png', f'{ROOT}/Tools/art/pixel/Hit.json'), True: light(f'{HERE}/../hero/HitDouble.png', f'{HERE}/../hero/HitDouble.json')}; WHEN = (0, .045, .095, .155, .225)
def spark(v, x, y, t, double, left, down):                 # as PixelSpark does it: flipped with the hero, upside down by chance
    k = next((i for i in range(4) if WHEN[i] <= t + 1e-9 < WHEN[i + 1]), None)
    if k is None: return
    im, a, b = SPARK[double][k]
    if left: im = im.transpose(0); a = im.width - a
    if down: im = im.transpose(1); b = im.height - b
    v.paste(im, (round(x - a), round(y - b)), im)
BLOWS = [2.02, 2.38, 2.74]; S0 = 1.73; L0 = S0 + 1.17
A = dict(len=4.5, foe=[(0, 'Walk', X0 - 9.6, 24), (.4, 'Notice', X0, 0), (.6, 'Prepare', X0, 0), (S0 - .28, 'Bite', X0, 0), (S0, 'Stuck', X0, 0), (L0, 'LiftOff', X0, 0), (L0 + .3, 'Walk', X0, 24)], blows=BLOWS, he=[(0, 'idle', 344, 0, 1), (1.2, 'run_start', 344, 120, 0), (1.47, 'turn_stand', 376, 0, 1), (1.6, 'idle', 376, 0, 1), (1.78, 'run_start', 376, -120, 1), (1.95, 'strike', 356, 0, 1), (2.31, 'strike2', 356, 0, 1), (2.67, 'strike3', 356, 0, 1), (3.05, 'run_start', 356, 110, 0), (3.4, 'turn_stand', 394, 0, 1), (3.55, 'idle', 394, 0, 1)],
    words=[(0, 'the warning, .85 s'), (S0 - .28, 'the bite, .28 s: he is not there'), (S0, 'Stuck, 1.17 s: the beak is in the floor'), (BLOWS[0], 'StuckHurt: each blow counts double'), (L0, 'LiftOff, .30 s')])
B = dict(len=3.3, plain=2.38, foe=[(0, 'Walk', X0 - 9.6, 24), (.4, 'Notice', X0, 0), (.6, 'Prepare', X0, 0), (1.45, 'Bite', X0, 0), (1.45 + HIT, 'Free', X0, 0), (1.45 + HIT + .24, 'Walk', X0, 0), (1.45 + HIT + .6, 'Prepare', X0, 0)], blows=[], he=[(0, 'idle', 344, 0, 1), (1.45 + HIT, 'hurt', 344, 70, 1), (1.83, 'idle', 367, 0, 1), (2.1, 'run_start', 367, -125, 1), (2.31, 'strike', 341, 0, 1)], words=[(0, 'the warning, .85 s'), (1.45, 'the bite: he stands still'), (1.45 + HIT, 'Free, .24 s: it was never stuck'), (1.45 + HIT + .6, 'the next warning, .6 s after the hit'), (2.38, 'a plain blow: the spark of today')])
D_ = {**A, 'len': 3.6, 'blows': [], 'he': A['he'][:4], 'words': [A['words'][0], A['words'][1], (S0, 'nobody strikes: the three tugs of Stuck'), A['words'][-1]]}
def still(S, t):
    v = PLATE.copy(); clip, u, x, _ = run(S['foe'], t); b = [q for q in S['blows'] if q <= t + 1e-9]; n = pic(clip, u)
    if clip == 'Walk' and x == X0 and S is B: n = pic('Walk', 0) if u > 0 else n; n = ('idle_0', 'idle_1')[int(u / .25) % 2]
    if clip == 'Stuck' and b and t - b[-1] < .2: clip = 'StuckHurt'; n = pic(clip, t - b[-1])           # the clock of Stuck runs on underneath
    m, hu, hx, (f,) = run(S['he'], t); N = [k for k in P.HER['Hero'] if k.rsplit('_', 1)[0] == m and k.rsplit('_', 1)[1].isdigit()]; N.sort(key=lambda k: int(k.rsplit('_', 1)[1])); T = 0; h = N[-1]; tot = sum(P.HER['Hero'][k][3] for k in N) / 1000; hu = hu % tot if m == 'idle' else hu
    for k in N:
        T += P.HER['Hero'][k][3] / 1000
        if hu < T - 1e-9: h = k; break
    im, dx, dy, _ = P.HER['Hero'][h]; hx = round(hx); g = G[n]
    if m.startswith('strike'): L = P.HER['Hero'][f"legs_lunge{'3' if m == 'strike3' else ''}_{h.rsplit('_', 1)[1]}"]; v.paste(L[0].transpose(0) if f else L[0], (hx - L[1] - L[0].width + 1 if f else hx + L[1], Y + L[2]), L[0].transpose(0) if f else L[0])
    v.paste(g, (round(x) - px, Y - py - 12), g); v.paste(im.transpose(0) if f else im, (hx - dx - im.width + 1 if f else hx + dx, Y + dy), im.transpose(0) if f else im)
    for i, q in enumerate(b): spark(v, X0 + 34, Y - 17, t - q, True, True, i % 2 == 1)
    'plain' in S and t >= S['plain'] and spark(v, X0 + 16, Y - 24, t - S['plain'], False, True, False)
    return v.crop(BOX), clip, n, [s for a, s in S['words'] if a <= t + 1e-9][-1]
if __name__ == '__main__':
    if sys.argv[1] == 'strip':
        a, b, st = map(float, sys.argv[3:6]); S = dict(a=A, b=B, c=D_)[sys.argv[2]]; I = [a + i * st for i in range(int((b - a) / st + .5))]; o = Image.new('RGB', (1920, -(-len(I) // 4) * 300)); d = ImageDraw.Draw(o)
        for i, t in enumerate(I): im, c, n, s = still(S, t); o.paste(im.crop((40, 60, 200, 180)).resize((480, 360), 0).crop((0, 60, 480, 345)), (i % 4 * 480, i // 4 * 300)); d.text((i % 4 * 480 + 4, i // 4 * 300 + 286), f'{t:.2f} {c} {n}', fill=(255, 255, 140))
        o.save('/tmp/t/ss.png')
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE); T = 0
        for k in (1, 4):
            for name, S in (('a', A), ('b', B), ('c', D_)):
                print(f'{name} at {"true speed" if k == 1 else "1/4"} starts at {T:.2f} s'); T += S['len'] * k
                for i in range(int(round(S['len'] * 60))):
                    im, c, n, s = still(S, i / 60); o = im.resize((1920, 1080), 0); d = ImageDraw.Draw(o); [(d.text((26 + e, 20 + e), s, fill=q, font=P.FONT), d.text((1640 + e, 20 + e), 'true speed' if k == 1 else '1/4 speed', fill=q, font=P.FONT)) for e, q in ((2, (10, 10, 14)), (0, (250, 236, 205)))]; z = o.tobytes(); [p.stdin.write(z) for _ in range(k)]
        p.stdin.close(); print('ffmpeg', p.wait(), T, 's')
