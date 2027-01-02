# He runs past the sleeping bird, comes back, strikes the roots, she hears it; he kneels.   python3 preview_sleeper.py film OUT.mp4 | strip T0 STEP [b]
#   a: from the sleep, kneels to her right. b: she listens already, he kneels to her left. The plate is a real screen of Emberfall (out of ديما's bird_look.png), the bird taken out, the roots set to x 155
import sys, os, json, subprocess; sys.dont_write_bytecode = True; ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{ME}/..')
import preview_tiers as T; import preview as P; from preview import *
if not os.path.exists(f'{ME}/plates/sleeper.png'):
    v = np.array(Image.open('/mnt/project-files/studio-art/sleeper/bird_look.png').convert('RGB').crop((1290, 0, 1930, 360))); r = v[38:304, 560:609].copy(); brown = r[..., 0].astype(int) > r[..., 2].astype(int) + 14; brown &= r.sum(2) < 330; v[38:304, 560:609] = v[38:304, 505:554]
    for x in range(203, 366): v[240:305, x] = v[240:305, 366 + (x % 74 if x % 74 < 37 else 73 - x % 74)]
    q = v[38:304, 405:454]; q[brown] = r[brown]; Image.fromarray(v).save(f'{ME}/plates/sleeper.png')
PL = Image.open(f'{ME}/plates/sleeper.png'); FL_ = 304; BX = 304; K_ = 1                # scale exactly 1: one dot of hers is one dot of the screen
B = {c['clip'].split('/')[1]: c for c in json.load(open(f'{ME}/Clips_sleeper.json'))['clips']}; j = json.load(open(f'{ME}/SleepingBird.json')); S = Image.open(f'{ME}/SleepingBird.png'); w, h, c = j['cw'], j['ch'], j['cols']; G = {n: S.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)).convert('RGBA') for i, n in enumerate(j['names'])}
def at(cl, t): q = B[cl]; m = t * 1000; m = m % q['ms'] if q['loop'] else m; return q['frames'][min(len(q['frames']) - 1, int(np.searchsorted(np.cumsum(q['time']), m, 'right')))]
class Bird:                                              # the rules of HANDOFF.md
    def __init__(s, heard=False): s.go('listen' if heard else 'sleep'); s.near = False; s.back = None
    def go(s, c, t=0.): s.c, s.t = c, t
    def tick(s, dt, near): 
        s.t += dt; over = not B[s.c]['loop'] and s.t * 1000 >= B[s.c]['ms'] - 1e-6
        if near and not s.near and s.c == 'sleep': s.back = s.t; s.go('twitch')
        elif over: {'stir': lambda: s.go('listen'), 'stir_again': lambda: s.go('listen'), 'twitch': lambda: s.go('sleep', 2.5)}.get(s.c, lambda: s.go('awake', 5.69 if s.c.endswith('right') else 0.))()
        s.near = near
    def struck(s): s.c in ('sleep', 'twitch') and s.go('stir') or s.c == 'listen' and s.go('stir_again')      # in stir and stir_again a blow changes nothing
    def wake(s, x): s.go({('listen', 0): 'wake_heard', ('listen', 1): 'wake_heard_right', ('stir_again', 0): 'wake_heard', ('stir_again', 1): 'wake_heard_right', ('sleep', 0): 'wake', ('sleep', 1): 'wake_right'}[s.c, int(x > BX)])
def part(keys, x0, kneel, end, heard):
    P.FPS = 60; fr = simulate(sorted(keys, key=lambda k: k[0]), end); who = New(T.SH['whole'], LAYERS := T.LAYERS); b = Bird(heard); fx = []; face = 1; out = []
    for k, q in enumerate(fr):
        t = k / 60; who.sh = T.SH['hot' if t >= kneel + 2.2 else 'whole'].m; n0 = len(who.fx); pics, face = who.go(q, 1 / 60); x = int(q['x'] * 16) + x0; near = abs(x - BX) < 80; b.tick(1 / 60, near)
        if 'hit' in q['ev']: b.struck(); fx.append((t, 'Hit', 'hit', x + 30, -18, 1))
        for p in who.fx[n0:]: fx.append((t, 'HeroDust', p[0], int(p[1] * 16) + x0, 0, p[3]))
        if abs(t - kneel) < .5 / 60: b.wake(x)
        out.append((pics, face, x, b.c, b.t, [(t - a, *z) for a, *z in fx if t - a < .6], t - kneel))
    return out
R = np.random.default_rng(7); SP = [(R.uniform(.05, .5), R.uniform(-3, 3), R.uniform(2, 9)) for _ in range(12)]; JUMP = [(3. + i * .045, R.uniform(.7, 1.3), R.uniform(-30, 22), R.uniform(-1, 1)) for i in range(20)]
SAY = dict(sleep='sleep: one breath, 4.4 s', twitch='twitch: he is near, once', stir='stir: she hears the blows, .8 s', stir_again='stir_again: one more blow, .5 s', listen='listen: she waits, eye open', awake='awake, for good')
def still(s):
    pics, face, x, c, t, fx, kn = s; v = PL.copy(); g = G[at(c, t)]; v.paste(g, (BX - 52, FL_ + 2 - g.height), g); -40 < x < 680 and put(v, pics, face, x, FL_)
    for u, sh, m, fx_, fy, f in fx:
        for z, dx, dy, ms in T.FX[sh][m]:
            if u < ms: z = z if f > 0 else z.transpose(0); v.paste(z, (fx_ + (dx if f > 0 else 1 - dx - z.width), FL_ + fy + dy), z); break
            u -= ms
    d = ImageDraw.Draw(v); X1 = BX + (48 if x > BX else -44)
    for a, dy, up in SP:
        u = (kn - a) / .32
        if 0 <= u < 1: q = x + (X1 - x) * u; r = FL_ - 13 + (6 + dy) * u - up * np.sin(np.pi * u) * 1.4; d.rectangle((q, r, q + 1, r + (u < .8)), fill=(255, 196, 90) if u < .6 else (240, 138, 44))
    for a, p, dx, sp in JUMP:
        u = kn - a
        if 0 <= u < .8: q = BX - 14 + dx + sp * 44 * u; r = FL_ - 26 - 74 * p * u + 150 * u * u; r < FL_ - 1 and d.rectangle((q, r, q + 1, r + 1), fill=(255, 224, 140) if u < .5 else (240, 138, 44))
    return v, SAY.get(c, f'{c}: {max(0, t):.1f} of 4.0 s')
KA = [(0, 'x', 1), (2.0, 'x', 0), (2.5, 'x', -1), (3.08, 'x', 0), (3.5, 'x', 1), (3.56, 'x', 0)] + [(4. + i * .43, 'hit', 0) for i in range(4)] + [(8.1, 'x', -1), (8.14, 'x', 0), (9.0, 'kneel', 1), (11.75, 'kneel', 0)]
KB = [(0, 'x', 0), (1.0, 'kneel', 1), (3.75, 'kneel', 0)]
def A(): return part(KA, 60, 9., 15., False)
def B_(): return part(KB, 222, 1., 7., True)
if __name__ == '__main__':
    F = A() if sys.argv[-1] != 'b' else B_()
    if sys.argv[1] == 'strip':
        t0, st = map(float, sys.argv[2:4]); o = Image.new('RGB', (4 * 480, 5 * 270))
        for i in range(20):
            k = int((t0 + i * st) * 60)
            if k < len(F): v, s = still(F[k]); v = v.crop((200, 180, 440, 315)).resize((480, 270), 0); ImageDraw.Draw(v).text((4, 2), f'{k / 60:.2f} x{F[k][2]} {s}', fill=(20, 10, 10)); o.paste(v, (i % 4 * 480, i // 4 * 270))
        o.save('/tmp/t/ss.png')
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        for s in A() + B_(): v, w_ = still(s); o = v.resize((1920, 1080), 0); d = ImageDraw.Draw(o); [d.text((420 + e, 300 + e - 190), w_, fill=f, font=T.F1) for e, f in ((2, (20, 16, 20)), (0, (250, 236, 205)))]; p.stdin.write(o.tobytes())
        p.stdin.close(); print('ffmpeg', p.wait())
