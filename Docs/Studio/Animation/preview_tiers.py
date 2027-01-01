# The three tiers. Less life, harder blows.   python3 preview_tiers.py film PART OUT.mp4 (PART 0..3, joined by hand with ffmpeg) | still | strip lanes|fall A B STEP
#   lanes: three heroes, the same road: run, blows until the Scavenger (9 life) falls, dash, the Pegion (4 life). fall: one hero is bitten down through the tiers and heals
import sys, json, os, subprocess; sys.dont_write_bytecode = True
import numpy as np; import preview as P; from preview import *; import tier_fx as X
TIER = dict(whole=dict(sheet='Hero', dmg=2, gap=.40, hit=.03, kill=.06, word='whole, over 66 %'), warm=dict(sheet='HeroWarm', dmg=3, gap=.36, hit=.04, kill=.07, word='cracked, 34 - 66 %'), hot=dict(sheet='HeroHot', dmg=5, gap=.33, hit=.05, kill=.09, word='burning, under 34 %'))
SH = {k: Sheet(f'{OUTD}/{v["sheet"]}.png', f'{OUTD}/{v["sheet"]}.json') for k, v in TIER.items()}; LAYERS = json.load(open(OUTD + '/layers.json')); PLACE = json.load(open(OUTD + '/places.json'))['moves']
def fxs(n, png=None, js=None, ms=None):
    im = Image.open(png or f'{OUTD}/{n}.png').convert('RGBA'); D = {}
    for q in json.load(open(js or f'{OUTD}/{n}.json'))['items']: D.setdefault(q['name'].rsplit('_', 1)[0], []).append((im.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'])), q.get('dx', -round(q['px'] * q['w'])), q.get('dy', -(q['h'] - round(q['py'] * q['h']))), q.get('ms', 0) / 1000 or (.045, .05, .06, .07)[int(q['name'][-1])]))
    return D
FX = {n: fxs(n) for n in ('HitHot', 'HitWarm', 'HeroFire', 'HeroDust')}; FX['Hit'] = fxs('', f'{ROOT}/spark/Assets/Resources/Pixel/Hit.png', f'{ROOT}/Tools/art/pixel/Hit.json')
CL = {c['clip']: c for c in json.load(open(f'{HERE}/foes/Clips_foes.json'))['items']}; CL['Scavenger/Stand'] = dict(frames=['idle_0', 'idle_1'], at=[0, 25], end=50, loop=1); PAT = X.pattern(); FT = {}
for f in ('Scavenger', 'Pegion'):
    d = json.load(open(f'{HERE}/foes/{f}/{f}.json')); S = np.array(Image.open(f'{HERE}/foes/{f}/{f}.png').convert('RGBA')); w, h, c = d['cw'], d['ch'], d['cols']; FT[f] = ({n: S[i // c * h:i // c * h + h, i % c * w:i % c * w + w] for i, n in enumerate(d['names'])}, d['px'], d['py'])
def foe(im, f, clip, t, x, y, flip, burn=None):
    G, px, py = FT[f]; c = CL[f'{f}/{clip}']; h = t * 100 + 1e-6; h = h % c['end'] if c['loop'] else h; a = G[c['frames'][max(i for i, q in enumerate(c['at']) if q <= h)]]
    if burn is not None: a = X.burn(a, burn, 1, ax=px, ay=py, pat=PAT)
    z = Image.fromarray(a); z = z.transpose(0) if flip else z; im.paste(z, (x - (z.width - px if flip else px), y - py - 12 * (f == 'Scavenger')), z)
# ---------- one life: the script is in game time, and every blow that lands stops the clock for its pause
class Life:
    def __init__(s, keys, tiers, foes, end, x0, bites=(), fps=60):
        P.FPS = s.fps = fps; s.tiers = tiers; s.x0 = x0; s.end = end; s.foes = foes; fr = simulate(sorted(keys, key=lambda k: k[0]), end); s.Q = fr; s.pause = []; s.fx = []; s.log = []; who = New(SH['whole'], LAYERS); s.pics = []; live = [dict(f, left=f['hp'], hurt=-9, dead=None, n=0) for f in foes]; way = 0; dashed = 0; last = None; tr = 0
        for k, q in enumerate(fr):
            t = k / fps; T = s.tier(t); who.sh = SH[T].m; n0 = len(who.fx); pics, face = who.go(q, 1 / fps); x = int(np.floor(q['x'] * 16)) + x0; y = -int(round(q['y'] * 16))
            for p in who.fx[n0:]: s.fx.append((t, 'HeroDust', p[0], int(p[1] * 16) + x0, 0, p[3], 0))
            if T != last and last is not None:
                up = ('whole', 'warm', 'hot').index(T) > ('whole', 'warm', 'hot').index(last); s.fx += [(t, 'HeroFire', 'flame_up', 'head', 0, 1, -1)] if up else [(t, 'HeroFire', 'flame_sink', 'head', 0, 1, 1), (t + .15, 'HeroFire', 'flame_fill', 'chest', 0, 1, 1)]
            last = T; b, i = (who.blow, who.bf) if who.blow else (who.base, who.f); pl = PLACE.get(b); pl = pl[min(i, len(pl) - 1)] if pl else None
            if pl and who.blow: pl = [pl[0] + pics[1][1], pl[1] + pics[1][2], pl[2] + pics[1][1], pl[3] + pics[1][2]]
            s.pics.append((pics, face, x, y, T, pl, b, i))
            if 'hit' in q['ev']:
                for f in live:
                    if f['dead'] is None and abs(f['x'] - x) < 62 and (f['x'] - x) * face > 0:
                        v = TIER[T]; f['left'] -= v['dmg']; f['hits'] = f.get('hits', []) + [t]; dead = f['left'] <= 0; f['dead'] = t if dead else None; f['burn'] = dead and T == 'hot'; s.pause.append((t + .5 / fps, v['kill'] if dead else v['hit'])); hx, hy = f['x'] - 8 * face, f['y'] - 20 if f['y'] == 0 else f['y']
                        if f['burn']: s.fx.append((t, 'HeroFire', 'cinders', f['x'], hy + 6, 1, 1))
                        s.fx.append((t, dict(whole='Hit', warm='HitWarm', hot='HitHot')[T], 'hit', hx, hy, face, 1))
                        if T == 'hot': s.fx.append((t, 'HitHot', 'embers', hx, hy, face, 1))
                        s.log.append((t, T, f['f'], v['dmg'], max(0, f['left']))); break
            if T == 'hot' and q['dash']:
                dashed = dashed + 1 / fps if dashed else 1e-6
                if dashed >= .04 * (tr + 1) - .5 / fps and tr < 3: tr += 1; s.fx.append((t, 'HeroFire', 'dash_fire', x, y, face, -1))
            else:
                if dashed and T == 'hot' and tr < 3: s.fx.append((t, 'HeroFire', 'dash_fire', x, y, face, -1))      # the last piece, where the dash ends
                dashed = 0; tr = 0
            if T == 'hot' and q['ground'] and abs(q['vx']) > 3:
                way += abs(q['vx']) * 16 / fps
                if way > 12: way -= 12; s.fx.append((t, 'HeroFire', ('track', 'track2')[len(s.fx) % 2], x - 14 * face, 0, 1, -1))
        s.live = live; s.pause += [(a + .5 / fps, p) for a, p in bites]; s.pause.sort(); s.real = end + sum(p for _, p in s.pause)
    def tier(s, t): return [b for a, b in s.tiers if a <= t + 1e-6][-1]
    def clock(s, r):                                        # real time -> game time
        for a, p in s.pause:
            if r <= a: return r
            if r <= a + p: return a
            r -= p
        return r
    def back_to(s, t): return t + sum(p for a, p in s.pause if a < t)
    def draw(s, im, r, fl):
        t = min(s.clock(r), s.end - 1e-6); k = min(len(s.pics) - 1, int(t * s.fps + 1e-6)); pics, face, x, y, T, pl, b, i = s.pics[k]
        def effects(layer):
            for a, sh, m, fx, fy, f, l in s.fx:
                if l != layer or a > t: continue
                u = t - a
                for c in FX[sh][m]:
                    if u < c[3]:
                        if fx in ('head', 'chest'):
                            if pl is None: break
                            e = 0 if fx == 'head' else 2; X_ = x + (pl[e] if face > 0 else -1 - pl[e]); Y_ = y + pl[e + 1]
                        else: X_, Y_ = fx, fy
                        z = c[0] if f > 0 else c[0].transpose(0); cut_ = fl + 1 - (fl + Y_ + c[2]); z = z.crop((0, 0, z.width, max(1, min(z.height, cut_)))); im.paste(z, (X_ + (c[1] if f > 0 else 1 - c[1] - z.width), fl + Y_ + c[2]), z); break      # nothing burns under the floor
                    u -= c[3]
        effects(-1); effects(0)
        for f in s.live:
            if f['dead'] is not None and t >= f['dead']:
                u = t - f['dead']
                if f['burn'] and u >= .6: continue
                if f['f'] == 'Scavenger': foe(im, 'Scavenger', 'Dead', u, f['x'], fl + 1, True, u if f['burn'] else None)
                else:
                    yy = min(-7, f['y'] + int(.5 * 420 * max(0, u - .1) ** 2)); foe(im, 'Pegion', 'Dead' if yy == -7 else 'Struck' if u < .14 else 'Tumble', u, f['x'] + min(20, int(u * 70)), fl + 1 + yy, True, u if f['burn'] else None)
                continue
            H_ = [h for h in f.get('hits', []) if h <= t]
            if H_ and t - H_[-1] < .26 and f['f'] == 'Scavenger' and not any(a <= t < b for a, b in f.get('firm', ())): foe(im, 'Scavenger', 'Hurt', t - H_[-1], f['x'], fl + 1, True); continue
            if H_ and t - H_[-1] < .14 and f['f'] == 'Pegion': foe(im, 'Pegion', 'Struck', t - H_[-1], f['x'] + 3, fl + 1 + f['y'], True); continue
            a, c = [q for q in f['clips'] if q[0] <= t][-1]; foe(im, f['f'], c, t - a, f['x'], fl + 1 + f['y'], True)
        put(im, pics, face, x, fl + y); effects(1); return T, b, i, t
def room(w, h, fl):
    im = Image.new('RGB', (w, h), (58, 54, 74)); d = ImageDraw.Draw(im)
    for i in range(0, w, 90): d.rectangle((i, 0, i + 26, fl), fill=(50, 46, 64))
    d.rectangle((0, fl + 1, w, h), fill=(30, 27, 38)); d.line((0, fl + 1, w, fl + 1), fill=(118, 110, 122)); [d.line((X_, fl + 3, X_, fl + 5), fill=(70, 65, 82)) for X_ in range(5, w, 20)]; return im
def lanes(fps=60):
    out = []
    for T, v in TIER.items():
        K = [(0, 'x', 0), (.35, 'x', 1), (1.30, 'x', 0)]; t = 1.50; n = -(-9 // v['dmg']); a = [t + i * v['gap'] for i in range(n)]; K += [(u, 'hit', 0) for u in a]; d = a[-1] + .62; m = -(-4 // v['dmg']); K += [(d - .1, 'x', 1), (d, 'dash', 0), (d + .24, 'x', 0)]; b = [d + .46 + i * v['gap'] for i in range(m)]; K += [(u, 'hit', 0) for u in b]
        out.append(Life(K, [(0, T)], [dict(f='Scavenger', hp=9, x=314, y=0, clips=[(0, 'Feed'), (.45, 'Notice'), (.95, 'Prepare')]), dict(f='Pegion', hp=4, x=424, y=-22, clips=[(0, 'Fly'), (d - .2, 'Prepare')])], 6.2, 56, fps=fps))
    return out
LW, LH, LF = 640, 120, 100
def lane_pic(L, r):
    im = Image.new('RGB', (LW, LH * 3)); got = []
    for k, s in enumerate(L): z = room(LW, LH, LF); got.append(s.draw(z, r, LF)); im.paste(z, (0, LH * k))
    return im, got
def falling(fps=60):                                        # he waits too long, twice; then he kneels and heals, twice
    b1, b2 = 1.45, 3.85; K = [(0, 'x', 0), (b1, 'hurt', 0), (2.3, 'hit', 0), (b2, 'hurt', 0), (4.62, 'hit', 0), (4.95, 'hit', 0), (5.9, 'kneel', 1), (7.7, 'kneel', 0)]
    return Life(K, [(0, 'whole'), (b1, 'warm'), (b2, 'hot'), (6.45, 'warm'), (7.15, 'whole')], [dict(f='Scavenger', hp=13, x=196, y=0, firm=((3., 4.2),), clips=[(0, 'Notice'), (.52, 'Prepare'), (1.38, 'Bite'), (b1, 'Free'), (b1 + .25, 'Stand'), (2.92, 'Prepare'), (3.78, 'Bite'), (b2, 'Free'), (b2 + .25, 'Stand')])], 8.5, 150, bites=((b1, .06), (b2, .06)), fps=fps)
BARS = dict(whole=1., warm=.5, hot=.2); F1 = ImageFont.load_default(26)
def shout(o, xy, s, c=(250, 236, 205)): d = ImageDraw.Draw(o); d.text((xy[0] + 2, xy[1] + 2), s, fill=(12, 10, 16), font=F1); d.text(xy, s, fill=c, font=F1)
def big_lane(L, r, speed):
    im, got = lane_pic(L, r); o = im.resize((1920, 1080), 0)
    for k, (T, s) in enumerate(zip(TIER, L)): n = [l for l in s.log if l[0] <= got[k][3]]; shout(o, (18, 360 * k + 10), TIER[T]['word'] + f':  blow {TIER[T]["dmg"]},  ' + (f'{len(n)} landed' if n else '')); ImageDraw.Draw(o).line((0, 360 * k, 1920, 360 * k), fill=(12, 10, 16), width=4)
    shout(o, (1740, 10), speed); return o
def big_fall(s, r, speed):
    z = room(320, 180, 148); T, b, i, t = s.draw(z, r, 148); o = z.resize((1920, 1080), 0); shout(o, (26, 20), TIER[T]['word'] + f',  a blow takes {TIER[T]["dmg"]}'); shout(o, (1740, 20), speed); d = ImageDraw.Draw(o); d.rectangle((26, 62, 326, 76), fill=(20, 17, 26)); d.rectangle((26, 62, 26 + 300 * BARS[T], 76), fill=(240, 160, 60)); return o
if __name__ == '__main__':
    if sys.argv[1] == 'film':                               # part: 0 lanes true, 1 lanes third, 2 fall true, 3 fall third; i/n: a slice of it
        part = int(sys.argv[2]); i0, n0 = map(int, sys.argv[4].split('/')) if len(sys.argv) > 4 else (0, 1); slow = part % 2; fps = 180 if slow else 60; L = lanes(fps) if part < 2 else falling(fps); R = max(s.real for s in L) if part < 2 else L.real; N_ = int(R * fps); J = range(N_ * i0 // n0, N_ * (i0 + 1) // n0)
        if i0 == 0: print('part', part, 'real s', round(R, 2), 'on film', round(N_ / 60, 2)); [print(' ', [(round(s.back_to(a), 2), *q) for a, *q in s.log]) for s in (L if part < 2 else [L])]
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '1', '-pix_fmt', 'yuv420p', sys.argv[3]], stdin=subprocess.PIPE)
        for j in J: p.stdin.write((big_lane if part < 2 else big_fall)(L, j / fps, '1/3 speed' if slow else 'true speed').tobytes())
        p.stdin.close(); p.wait()
    elif sys.argv[1] == 'strip':
        a, b, st = map(float, sys.argv[3:6]); S = lanes() if sys.argv[2] == 'lanes' else falling(); I = np.arange(a, b, st); cw, ch = (640, 360) if sys.argv[2] == 'lanes' else (480, 360); cols = 3 if cw == 640 else 4; o = Image.new('RGB', (cols * cw, -(-len(I) // cols) * ch))
        for k, r in enumerate(I):
            if cw == 640: z, g = lane_pic(S, r)
            else: z = room(320, 180, 148); g = S.draw(z, r, 148); z = z.crop((80, 40, 240, 160)).resize((480, 360), 0)
            ImageDraw.Draw(z).text((4, 2), f'{r:.2f} ' + (str(g[0:3]) if cw == 480 else ''), fill=(255, 255, 140)); o.paste(z, (k % cols * cw, k // cols * ch))
        o.save('/tmp/t/ts.png')
    elif sys.argv[1] == 'still':                            # the reading test at the size of the game (x3). Left to right whole, cracked, burning, each: first arc picture, thin one, last one. Rows: dark wall, the same in grey, pale Emberfall, the same in grey
        sand = Image.open('/mnt/project-files/studio-art/life/light_three_steps.png').convert('RGB').crop((340, 236, 446, 340)); o = Image.new('RGB', (106 * 9, 104 * 4))
        for r in (0, 1):
            for k, T in enumerate(TIER):
                for c, i in enumerate((0, 2, 3)): z = sand.copy() if r else room(106, 104, 97); S = SH[T].m; h = LAYERS['legs']['legs_lunge']['hip'][i]; put(z, [(S['legs_lunge'][i], 0, 0), (S['strike'][i], h[0], h[1])], 1, 38, 97); o.paste(z, (106 * (k * 3 + c), 208 * r)); o.paste(z.convert('L').convert('RGB'), (106 * (k * 3 + c), 208 * r + 104))
        o.resize((o.width * 3, o.height * 3), 0).save(sys.argv[2])
