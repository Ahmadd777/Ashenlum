# The five in their real places (the plates of Samer's view.py, empty), he walks up, they listen and talk, he goes, they go on. The rules of Clips_people.json are run here as the game must run them.
#   python3 preview_people.py people|thaw|sleeper OUT.mp4 | sheet OUT.png | strip people|thaw T0 STEP -> /tmp/t/ps.png        plates/<hall|boy|market|wash>.png: 640x360
import json, sys, os, subprocess; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image, ImageDraw, ImageFont; import people_draw as D
ANI = os.path.dirname(D.HERE); W, H = 1920, 1080; BOOK = {c['clip']: c for c in json.load(open(f'{D.HERE}/Clips_people.json'))['clips']}; HER = {}; EYE = dict(hall=(70, 11.5), boy=(40, 15), market=(66, 15), wash=(62, 38)); PL = {k: Image.open(f'{D.HERE}/plates/{k}.png').convert('RGB') for k in EYE}
def cells(d, n): j = json.load(open(f'{d}/{n}.json')); im = Image.open(f'{d}/{n}.png').convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return {m: im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)) for i, m in enumerate(j['names'])}, j['px'], j['py'], w
SH = {n: cells(D.HERE, n) for n in ('OldBird', 'Boy', 'Baker', 'RopeMan', 'Washer')}
for s in ('Hero', 'HeroHot'): im = Image.open(f'{ANI}/hero/{s}.png').convert('RGBA'); HER[s] = {i['name']: (im.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])), i['dx'], i['dy'], i['ms']) for i in json.load(open(f'{ANI}/hero/{s}.json'))['items'] if '-' not in i['name']}
def spot(pl, x, y): e = EYE[pl]; return round((x - e[0]) * 16) + 320, round((e[1] - y) * 16) + 180
def person(v, pl, n, m, x, y, flip): G, px, py, w = SH[n]; im = G[m]; im = im.transpose(0) if flip else im; px = w - px if flip else px; X, Y = spot(pl, x, y); v.paste(im, (X - px, Y - 13 - py), im)
def him(v, pl, m, x, y, flip, sh='Hero'): im, dx, dy, _ = HER[sh][m]; X, Y = spot(pl, x, y); v.paste(im.transpose(0) if flip else im, (X - dx - im.width + 1 if flip else X + dx, Y - 1 + dy), im.transpose(0) if flip else im)
class One:                                               # the rules: habit, hurry, listen, wait / talk, resume, and on from where it stopped
    def __init__(s, who, pre='', back=''): s.who, s.pre, s.back = who, pre, back; s.go(pre + 'habit'); s.keep = 0.; s.near = s.talk = False; s.log = []
    def go(s, c, t=0.): s.c, s.t = BOOK[f'{s.who}/{c}'], t; s.name = c
    def tick(s, dt):
        n = s.name.replace(s.back, '') if s.back else s.name; q = [k for k in s.c.get('stopAt', []) if k['ms'] <= s.t < k['until']]; f = 1.
        if n.endswith('habit') and s.near:
            if q: s.keep = s.t; s.stem = q[0]['then'][:-6]; s.go(s.stem + 'listen' + s.back); return
            i = np.searchsorted(np.cumsum(s.c['time']), s.t, 'right'); f = max(1., s.c['time'][min(i, len(s.c['time']) - 1)] / 45)
        s.t += dt * f; over = s.t >= s.c['ms']
        if over:
            if n.endswith('listen'): s.go(s.stem + 'wait' + s.back)
            elif n.endswith('resume'): s.go(s.pre + 'habit', s.keep)
            else: s.t -= s.c['ms']
        if n.endswith('wait') or n.endswith('talk'):
            if not s.near: s.go(s.stem + 'resume' + s.back)
            elif s.talk != n.endswith('talk'): s.go(s.stem + ('talk' if s.talk else 'wait') + s.back)
    def pic(s): return s.c['frames'][min(len(s.c['frames']) - 1, int(np.searchsorted(np.cumsum(s.c['time']), s.t, 'right')))]
def leap(x, edge):                                       # past the edge of the boards he is in the air: a jump on to them or off them
    u = (edge - x) / 13.8
    if u <= 0: return 0., None
    y = 9 * u - 26 * u * u; return y, f'air_{min(9, int(u / .5 * 9))}'
class He:                                                # runs in, stands, runs off
    def __init__(s, x0, x1, y, t0, t1): s.a, s.b, s.y, s.t0, s.t1 = x0, x1, y, t0, t1; s.d = 1 if x1 > x0 else -1
    def at(s, t):
        L = abs(s.b - s.a); T = L / 13.8
        if t < s.t0 or t > s.t1 + T + .2: return None
        if t < s.t0 + T: u = (t - s.t0) * 13.8; return f'run_{int(u * 16 / 80 * 16) % 16}', s.a + s.d * u, s.d < 0
        if t < s.t1: k = t - s.t0 - T; i = 0; return step('run_stop', k) or f'idle_{int((k - total("run_stop")) / .09) % 12}', s.b, s.d < 0
        u = (t - s.t1) * 13.8; return f'run_{int(u * 16 / 80 * 16) % 16}', s.b - s.d * u, s.d > 0
def total(m): return sum(q[3] for n, q in HER['Hero'].items() if n.rsplit('_', 1)[0] == m) / 1000
def step(m, t, sh='Hero'):
    i = 0
    while f'{m}_{i}' in HER[sh]:
        t -= HER[sh][f'{m}_{i}'][3] / 1000
        if t < 0: return f'{m}_{i}'
        i += 1
FONT = ImageFont.load_default(34); SMALL = ImageFont.load_default(24)
def frame(v, mid, title, lines):                          # left: six times, right: as in the game (two screen dots for one)
    o = Image.new('RGB', (W, H), (14, 12, 18)); x = min(max(mid[0] - 80, 0), 480); y = min(max(mid[1] - 120, 0), 180); o.paste(v.crop((x, y, x + 158, y + 180)).resize((948, 1080), 0), (0, 0)); gx = min(max(mid[0] - 240, 0), 160); o.paste(v.crop((gx, 0, gx + 480, 360)).resize((960, 720), 0), (960, 180)); d = ImageDraw.Draw(o); d.text((984, 34), title, fill=(250, 236, 205), font=FONT)
    for i, l in enumerate(lines): d.text((984, 84 + i * 32), l, fill=(190, 180, 170), font=SMALL)
    return o
# who, plate, x, y, flipped, today's two pictures, (he comes from, to), clip prefix, back variant, what the habit is, seconds before he comes, seconds he stays
S = [('OldBird', 'hall', 66.5, 5, True, ('frozen', 'frozen'), (54, 63.2), '', '', 'turns the cold ash over, as if fire were under it', 15.8), ('OldBird', 'hall', 66.5, 5, True, ('warm', 'warm'), (54, 63.2), 'warm_', '', 'after the fire: both hands to it (the fire itself is not in the plate)', 8.6),
    ('Boy', 'boy', 38, 13, False, ('sit', 'sit_tie'), (26, 35.4), '', '_back', 'ties a stone tighter, tries one small hop', 10.8), ('Boy', 'boy', 36.4, 13, True, ('coat', 'coat_hop'), (26, 34.), 'coat_', '', 'after: hops, and stays up a moment too long', 8.4),
    ('Baker', 'market', 59.6, 14.5, False, ('offer', 'look'), (69, 62.6), '', '', 'sets the loaf out, looks left, looks right, takes it back', 14.3), ('RopeMan', 'market', 74, 14.5, False, ('hold', 'pull'), (62, 71.2), '', '', 'pulls the rope a hand, waits, lets it go back', 13.3), ('Washer', 'wash', 58.4, 36, False, ('wring', 'hold'), (65, 61.9), '', '', 'wrings the coat, holds it up, it is clean, back into the water', 15.)]
OLD = 2.4; STAY = 4.6
def length(s): return OLD + s[10] + STAY + 3.2
class Play:
    def __init__(s): s.i = -1; s.end = 0; s.t = 0; s.log = []
    def next(s): s.i += 1; s.s = S[s.i]; s.t = 0.; s.p = One(s.s[0], s.s[7], s.s[8]); a, b = s.s[6]; s.h = He(a, b, s.s[3], OLD + s.s[10], OLD + s.s[10] + STAY)
    def draw(s):
        who, pl, x, y, fl, old, _, pre, back, what, _ = s.s; v = PL[pl].copy(); mid = spot(pl, (x + s.h.b) / 2, y)
        if s.t < OLD: person(v, pl, who, old[int(s.t / .6) % 2], x, y, fl); return frame(v, mid, f'{who}   BEFORE', ['today: the pictures that exist, swapped by hand'])
        front = s.h.at(s.t); person(v, pl, who, s.p.pic(), x, y, fl); up, m = leap(front[1], 32.3) if front and pl == 'boy' else (0., None); front and him(v, pl, m or front[0], front[1], y + up, front[2]); return frame(v, mid, f'{who}   AFTER', [what, f'clip: {s.p.name}'])
    def tick(s, dt):
        s.t += dt; k = s.t - OLD
        if k > 0: a, b = s.h.a, s.h.b; h = s.h.at(s.t); s.p.near = bool(h) and abs(h[1] - s.s[2]) < 5.2 and s.t < s.h.t1; u = s.t - s.h.t0 - abs(a - b) / 13.8; s.p.talk = s.p.near and .9 < u < 3.2 and not 1.9 < u < 2.25; s.p.tick(dt * 1000)
def people():
    P = Play()
    for q in S:
        P.next()
        for f in range(int(length(q) * 30)): yield P.draw(); P.tick(1 / 60); P.tick(1 / 60)
RNG = np.random.default_rng(7); SP = [(RNG.uniform(.05, .5), RNG.uniform(-3, 3), RNG.uniform(2, 9)) for _ in range(12)]; JUMP = [(3. + i * .045, RNG.uniform(-1, .5), RNG.uniform(.7, 1.3), RNG.uniform(-30, 22)) for i in range(20)]; NIGHT = {k: Image.open(f'{D.HERE}/plates/{k}.png').convert('RGB') for k in ('hearth_0', 'hearth_1', 'hearth_2', 'passage')}
def at_(c, t): return c['frames'][min(len(c['frames']) - 1, int(np.searchsorted(np.cumsum(c['time']), (t * 1000) % c['ms'] if c['loop'] else t * 1000, 'right')))]
def whole(v, title, line): o = v.resize((W, H), 0); d = ImageDraw.Draw(o); [(d.text((26 + i, 20 + i), title, fill=c, font=FONT), d.text((26 + i, 66 + i), line, fill=c, font=SMALL)) for i, c in ((2, (10, 10, 14)), (0, (250, 236, 205)))]; return o
def flame(v, X, Y, t, k):                                # a stand-in for the fire of the game: three flat tongues
    d = ImageDraw.Draw(v)
    for c, w, h, s in (((168, 52, 22), 8, 17, 0.), ((240, 138, 44), 6, 13, 1.1), ((255, 214, 120), 3.4, 8, 2.)):
        h *= k * (1 + .14 * np.sin(t * 17 + s)); w *= min(1, k * 1.2); tip = 2.2 * np.sin(t * 11 + s); d.polygon([(X - w, Y), (X - w * .9, Y - h * .4), (X - w * .35 + tip * .4, Y - h * .62), (X + tip, Y - h), (X + w * .4 + tip * .4, Y - h * .55), (X + w, Y - h * .35), (X + w * .9, Y)], fill=c)
def thaw():                                              # the real moment: he lights the cold bowl. No life, no bigger flame, nothing crosses
    EYE['hall'] = (64, 11.5); A, TT, TW, B, C, E = (BOOK['OldBird/' + n] for n in ('thaw', 'told_talk', 'told_wait', 'to_warm', 'warm_habit', 'habit')); w = A['ms'] / 1000
    for f in range(int(12.5 * 60)):
        t = f / 60 - 1.5; v = NIGHT[f'hearth_{int(f / 60 / .45) % 3}'].copy(); m, c = (at_(E, 9.5 + t + 1.5), 'habit') if t < -.35 else ('frozen', 'frozen') if t < 0 else (at_(A, t), 'thaw') if t < w else (at_(TT, t - w), 'told_talk') if t < w + 1.64 else (at_(TW, t - w - 1.64), 'told_wait') if t < w + 2.5 else (at_(TT, t - w - 2.5), 'told_talk') if t < w + 4.14 else (at_(B, t - w - 4.14), 'to_warm') if t < w + 4.14 + B['ms'] / 1000 else (at_(C, t - w - 4.14 - B['ms'] / 1000), 'warm_habit')
        X, Y = spot('hall', 62.9, 5); t > 0 and flame(v, X, Y - 1, t, min(1, .35 + t * 2.4) * (1.25 if t < .3 else 1)); person(v, 'hall', 'OldBird', m, 66, 5, True); him(v, 'hall', f'idle_{int((t + 9) / .09) % 12}', 59.6, 5, False)
        words = '' if t < w else 'The King took our fire.' if t < w + 2.5 else 'Bring it back, or your daughter freezes.' if t < w + 4.14 else ''; o = whole(v, f'OldBird / {c}      {max(0, t):.2f} s', words); X, Y = spot('hall', 66, 5); z = v.crop((X - 40, Y - 52, X + 26, Y + 3)).resize((594, 495), 0); o.paste((250, 236, 205), (37, 537, 637, 1038)); o.paste(z, (40, 540)); yield o
def sleeper():
    BK = {c['clip'].split('/')[1]: c for c in json.load(open(f'{D.HERE}/Clips_sleeper.json'))['clips']}; j = json.load(open(f'{D.HERE}/SleepingBird.json')); sh = Image.open(f'{D.HERE}/SleepingBird.png'); G = {n: sh.crop((i % j['cols'] * j['cw'], i // j['cols'] * j['ch'], i % j['cols'] * j['cw'] + j['cw'], i // j['cols'] * j['ch'] + j['ch'])) for i, n in enumerate(j['names'])}; Y = 310; BX, HX = 430, 352; said = [(0, 'sparks cross, a breath out'), (.6, 'the colour runs, one deep breath in'), (1.4, 'it lifts its neck and looks at him: only the wind'), (2.2, 'his flame catches'), (3., 'twenty sparks jump out'), (4., 'awake, and it stays awake')]
    for f in range(int(17.5 * 60)):
        t = f / 60 - 1.5; v = NIGHT['passage'].copy(); m = 'sleeper' if t < 0 else at_(BK['wake'], t) if t < 4 else at_(BK['awake'], t - 4); g = G[m]; v.paste(g, (BX - g.width // 2, Y - g.height + 1), g)
        s_ = 'HeroHot' if t >= 2.2 else 'Hero'; h = f'idle_{int((t + 9) / .09) % 12}' if t < 0 or t > 2.75 else f'kneel_{min(5, int(t / .07))}' if t < 2.2 else f'kneel_{min(10, 6 + int((t - 2.2) / .11))}'; im, dx, dy, _ = HER[s_][h]; v.paste(im, (HX + dx, Y + dy), im); d = ImageDraw.Draw(v)
        for a, dy, up in SP:
            u = (t - a) / .32
            if 0 <= u < 1: q = HX + 3 + (BX - 44 - HX) * u; r = Y - 13 + (6 + dy) * u - up * np.sin(np.pi * u) * 1.4; d.rectangle((q, r, q + 1, r + (u < .8)), fill=(255, 196, 90) if u < .6 else (240, 138, 44))
        for a, s, p, x in JUMP:
            u = t - a
            if 0 <= u < .8: q = BX - 14 + x + s * 44 * u; r = Y - 26 - 74 * p * u + 150 * u * u; r < Y - 1 and d.rectangle((q, r, q + 1, r + 1), fill=(255, 224, 140) if u < .5 else (240, 138, 44))
        yield whole(v, f'SleepingBird      {max(0, t):.2f} s', [w for k, w in said if k <= max(0, t)][-1])
def film(gen, out, fps):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for im in gen: p.stdin.write(im.tobytes())
    p.stdin.close(); print(out, 'ffmpeg', p.wait())
def sheet(out, k=3):                                      # first her pictures, then one row per clip that matters
    R = [('OldBird', c) for c in ('habit', 'listen', 'talk', 'thaw', 'told_talk', 'told_wait', 'to_warm', 'warm_habit', 'warm_talk', 'warm_talk_back')] + [('Boy', c) for c in ('habit', 'talk', 'talk_back', 'coat_habit', 'tall_habit')] + [('Baker', c) for c in ('habit', 'out_talk', 'talk_back')] + [('RopeMan', c) for c in ('habit', 'talk')] + [('Washer', c) for c in ('habit', 'talk')]; rows = []
    for who, c in R:
        F = BOOK[f'{who}/{c}']['frames']; F = [f for i, f in enumerate(F) if f not in F[:i]]; G, px, py, w = SH[who]; h = G[F[0]].height; n = 16
        for a in range(0, len(F), n):
            r = Image.new('RGB', (16 * 43 + 2, h + 11), (150, 147, 123) if who == 'OldBird' else (200, 150, 110)); [r.paste(G[f], (i * 43 + 1, 10), G[f]) for i, f in enumerate(F[a:a + n])]; a or ImageDraw.Draw(r).text((2, 0), f'{who} / {c}', fill=(30, 22, 26), font=ImageFont.load_default(9)); rows.append(r)
    o = Image.new('RGB', (rows[0].width, sum(r.height for r in rows))); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height
    o.resize((o.width * k, o.height * k), 0).save(out); print(o.size)
if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'sheet': sheet(sys.argv[2])
    elif a == 'strip':
        g = list(f for i, f in enumerate(dict(people=people, thaw=thaw, sleeper=sleeper)[sys.argv[2]]()) if i % int(sys.argv[4]) == int(sys.argv[3]))[:16]; o = Image.new('RGB', (4 * 480, 270 * -(-len(g) // 4))); [o.paste(q.resize((480, 270)), (i % 4 * 480, i // 4 * 270)) for i, q in enumerate(g)]; o.save('/tmp/t/ps.png')
    else: film(dict(people=people, thaw=thaw, sleeper=sleeper)[a](), sys.argv[2], 30 if a == 'people' else 60)
