# Old above, new below: the same keys, the same speeds (Player Physics Data.asset, steps of 0.02 s like Unity), each with its own rules for choosing pictures.
#   python3 preview.py OUT.mp4        true speed, then four times slower
import sys, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from hero_flow import *
VW, VH, KX = 320, 180, 4; FLOOR = 148; FPS = 60
class Sheet:
    def __init__(s, png, js, times=None):
        im = Image.open(png).convert('RGBA'); s.m = {}
        for i in json.load(open(js))['items']: s.m.setdefault(i['name'].rsplit('_', 1)[0], []).append((im.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])), i['dx'], i['dy'], i['ms'] / 1000))
# keys: time, what. move -1 0 1, jump, letgo, hit, dash
# first part: the ground moves. Second part: everything else, one weapon after the other, so that every rule of HANDOFF.md has run once
KEYS = [(0, 'x', 0), (.25, 'x', 1), (.8, 'x', 0), (1.15, 'x', -1), (1.5, 'x', 1), (1.85, 'hit', 0), (2.07, 'hit', 0), (2.29, 'hit', 0), (2.5, 'dash', 0), (2.85, 'x', 0), (3.2, 'hit', 0), (3.42, 'hit', 0), (3.64, 'hit', 0), (4.25, 'jump', 0), (4.29, 'letgo', 0)]; END = 5.1
MORE = [(0, 'weapon', ''), (.25, 'up', 0), (.7, 'x', 1), (.95, 'up', 0), (1.3, 'jump', 0), (1.5, 'down', 0), (1.75, 'x', 0), (2.2, 'weapon', 'cinder-fists'), (2.35, 'hit', 0), (2.55, 'hit', 0), (2.75, 'hit', 0), (3.0, 'up', 0), (3.4, 'weapon', 'lumen-spear'), (3.55, 'hit', 0), (3.8, 'hit', 0), (4.05, 'up', 0), (4.45, 'x', 1), (4.7, 'hit', 0), (4.95, 'jump', 0), (5.25, 'wall', 1), (5.65, 'walljump', 0), (5.66, 'x', -1), (5.95, 'glide', 1), (6.7, 'glide', 0), (6.72, 'down', 0), (6.75, 'x', 0), (7.5, 'weapon', 'moonless-katana'), (7.65, 'hit', 0), (7.85, 'hit', 0), (8.05, 'hit', 0), (8.55, 'up', 0), (9.0, 'hurt', 0), (9.4, 'kneel', 1), (10.1, 'kneel', 0), (10.35, 'dead', 0)]; MORE_END = 11.5
def simulate(KEYS=KEYS, END=END):                                             # -> per frame: x y vx vy grounded dashing facing wantx events
    x = y = vx = vy = 0.; want = 0; face = 1; ground = True; dash = 0.; busy = 0.; fr = []; ev = []; acc = 0.; k = 0; dashdir = 1; px, py = x, y; weapon = ''; wall = glide = kneel = dead = False
    for f in range(int(END * FPS)):
        t = f / FPS; ev = []
        while k < len(KEYS) and KEYS[k][0] <= t:
            n, v = KEYS[k][1:]; k += 1
            if n == 'x': want = v
            elif n == 'jump' and ground: vy = 32.3; ground = False; ev.append('jump')
            elif n == 'letgo' and vy > 0: vy *= .5
            elif n in ('hit', 'up', 'down'): ev.append(n); busy = .14
            elif n == 'weapon': weapon = v
            elif n == 'wall': wall = bool(v); vx = 0
            elif n == 'walljump': wall = False; vx, vy = -15., 26.; face = -1; busy = 0; ev.append('walljump')
            elif n == 'glide': glide = bool(v)
            elif n == 'kneel': kneel = bool(v)
            elif n == 'hurt': ev.append('hurt'); vx = -7. * face
            elif n == 'dead': dead = True; want = 0
            elif n == 'dash': dash = .12; dashdir = want or face; ev.append('dash'); vy = 0
        if want and busy <= 0 and dash <= 0: face = want
        acc += 1 / FPS
        while acc >= .02 - 1e-9:
            acc -= .02; px, py = x, y
            if dash > 0: vx = 30. * dashdir; vy = 0; dash -= .02; vx = vx if dash > 0 else 13.8 * dashdir
            elif wall: vx = 0; vy = max(-10., vy - 49.7 * .02 * 1.35)
            else:
                vx += (want * 13.8 - vx) * min(1, (20 if want else 25) * .02)
                if not ground: vy -= 49.7 * (.6 if abs(vy) < 4 else 1.35 if vy < 0 else 1) * .02; vy = max(vy, -3.75 if glide else -20)
            x += vx * .02; y += vy * .02
            if not ground and y <= 0: y = 0; ev.append('land'); ground = True; vy = 0
        busy -= 1 / FPS; u = acc / .02; fr.append(dict(x=px + (x - px) * u, y=py + (y - py) * u, vx=vx, vy=vy, ground=ground, dash=dash > 0, face=face, want=want, ev=ev, weapon=weapon, wall=wall, glide=glide, kneel=kneel, dead=dead))
    return fr
class Old:                                                  # PixelHero.cs as it is
    def __init__(s, sh): s.sh = sh.m; s.now = ''; s.f = 0; s.c = 0.; s.way = 0.; s.landed = 0; s.fell = 0; s.was = True; s.blow = None; s.back = False; s.last = -9; s.t = 0; s.hurt = False
    def play(s, m, dt, a=0, loop=False):
        if s.now != m: s.now, s.f, s.c = m, a, 0.; return
        T = [q[3] for q in s.sh[m]]; s.c += dt
        while s.c >= T[s.f]:
            if s.f == len(T) - 1 and not loop: return
            s.c -= T[s.f]; s.f = (s.f + 1) % len(T)
    def over(s, m): return s.f >= len(s.sh[m]) - 1 and s.c >= s.sh[m][s.f][3]
    def hold(s, m, i): s.now, s.f, s.c = m, i, 0.
    def go(s, q, dt):
        s.t += dt
        W = lambda m: m + '-' + q['weapon'] if m + '-' + q['weapon'] in s.sh else m
        if 'hit' in q['ev']: s.back = not s.back and s.t - s.last < .7; s.last = s.t; s.blow = W('strike2' if s.back else 'strike'); s.now = ''
        for e in ('up', 'down'):
            if e in q['ev']: s.blow = W(e); s.now = ''
        if 'hurt' in q['ev']: s.hurt = True; s.now = ''
        if not q['ground']: s.fell = min(s.fell, q['vy'])
        else:
            if not s.was and s.fell < -9: s.landed = .13
            s.fell = 0
        s.was = q['ground']; s.landed -= dt; v = q['vy']
        if q['dead']: s.play(W('dead'), dt)
        elif s.hurt and (s.now != W('hurt') or not s.over(s.now)): s.blow = None; s.play(W('hurt'), dt)
        elif q['dash']: s.blow = None; s.play(W('dash'), dt)
        elif q['wall']: s.blow = None; s.play(W('wall'), dt, 0, True)
        elif s.blow and (s.now != s.blow or not s.over(s.blow)): s.play(s.blow, dt, 2)
        else:
            s.blow = None; s.hurt = False
            if q['kneel']: s.play(W('kneel'), dt)
            elif q['glide'] and not q['ground']: s.play(W('glide'), dt, 0, True)
            elif not q['ground']: s.hold(W('jump'), 1 if v > 9 else 2 if v > 3 else 3 if v > -3 else 4 if v > -8 else 5 + (int(s.t * 10) & 1))
            elif abs(q['vx']) > 1.5: s.way += abs(q['vx']) * dt / 5.5; s.hold(W('run'), int(s.way * 8) % 8)
            elif s.landed > 0: s.hold(W('jump'), 7 if s.landed > .065 else 8)
            else: s.play(W('idle'), dt, 0, True)
        return [(s.sh[s.now][s.f], 0, 0)], 1 if q['wall'] else q['face']
class New:                                                  # what HANDOFF.md asks for
    def __init__(s, sh, lay): s.sh = sh.m; s.L = lay; s.base = 'idle'; s.f = 0; s.c = 0.; s.way = 0.; s.blow = None; s.bf = 0; s.bc = 0.; s.n = 0; s.last = -9; s.t = 0; s.was = None; s.fell = 0; s.fx = []; s.long = 0.; s.stood = False
    def start(s, m): s.base, s.f, s.c = m, 0, 0.; s.way = 0.
    def tick(s, dt, loop=False):                            # True when it is over
        T = [q[3] for q in s.sh[s.base]]; s.c += dt
        while s.c >= T[s.f]:
            if s.f == len(T) - 1 and not loop: return True
            s.c -= T[s.f]; s.f = (s.f + 1) % len(T)
        return False
    def puff(s, n, q, f=None): s.fx.append([n, q['x'], q['y'], f or q['face'], 0.])
    def go(s, q, dt):
        s.t += dt; w = s.was or q; v, sp, g = q['vy'], abs(q['vx']), q['ground']; d = sp * dt * 16; fwd = q['vx'] * q['face']
        # --- what the legs (and, without a blow, all of him) do
        W = lambda m: m + '-' + q['weapon'] if m + '-' + q['weapon'] in s.sh else m
        if q['dead'] or 'hurt' in q['ev'] or s.base == 'hurt':
            want = 'dead' if q['dead'] else 'hurt'; s.blow = None
            if s.base != want or 'hurt' in q['ev']: s.start(want)
            elif s.tick(dt) and want == 'hurt': s.start('idle')
        elif q['wall']: s.base == 'wall' or s.start('wall'); s.tick(dt, True); s.blow = None
        elif q['kneel']: s.base == 'kneel' or s.start('kneel'); s.tick(dt)
        elif q['dash']:
            if not w['dash']: s.start('dash_in'); s.puff('dust_dash', q); s.blow = None
            elif s.base == 'dash_in' and s.tick(dt): s.start('dash')
            elif s.base == 'dash': s.tick(dt, True)
        elif not g:
            if 'jump' in q['ev']: s.start('takeoff'); s.puff('dust_takeoff', q)
            elif 'walljump' in q['ev']: s.start('wall_jump')
            elif w['dash']: s.start('dash_air')
            elif q['glide'] and not w['glide']: s.start('glide_open')
            if s.base in ('takeoff', 'dash_air', 'wall_jump') and not s.tick(dt) and not (s.base == 'takeoff' and v < 20): pass
            elif q['glide']:
                if s.base == 'glide': s.tick(dt, True)
                elif s.tick(dt): s.start('glide')
            elif v <= -19.5: s.base == 'fall' or s.start('fall'); s.tick(dt, True)
            else: s.base = 'air'; s.f = next(i for i, a in enumerate(RISE) if v > a); s.c = 0
            s.long = s.long + dt if v <= -19.5 else 0.
        else:
            landed = not w['ground']; running = q['want'] != 0 or sp > 5
            if landed:
                hard = s.long > .5; s.long = 0.; s.puff('dust_land_hard' if hard and not q['want'] else 'dust_land', q)
                if q['want'] and fwd > 4: s.base = 'run'; s.way = 0
                else: s.start('land_hard' if hard else 'land_soft')
            elif w['dash']: s.start('dash_run') if q['want'] else s.start('run_stop')
            elif q['face'] != w['face']:
                if w['vx'] * q['face'] < -4: s.start('turn'); s.puff('dust_turn', q)
                elif s.base not in ('run', 'turn', 'run_start'): s.start('turn_stand')
            if q['want'] == 0 and s.base in ('run', 'run_start', 'turn', 'dash_run') and not (s.base == 'dash_run' and s.f < 1): s.start('run_stop'); s.puff('dust_stop', q)
            elif q['want'] and s.base not in ('run', 'run_start', 'turn', 'turn_stand', 'dash_run'): s.start('run_start'); s.puff('dust_start', q)
            elif s.base in ('run_start', 'turn'):
                if s.f < 4: s.tick(dt)
                else:                                       # its last pictures already run: they follow the ground like the run does
                    s.way += d / 5; n = len(s.sh[s.base]); a = 2 if s.base == 'run_start' else 4
                    if 4 + s.way >= n: s.way += a - (n - 4); s.base = 'run'; s.f = int(s.way) % 16
                    else: s.f = 4 + int(s.way)
            elif s.base == 'run': s.way += d / 5; s.f = int(s.way) % 16
            elif s.base == 'turn_stand':
                if s.tick(dt): s.start('run_start')
            elif s.base == 'dash_run':
                if s.tick(dt): s.base = 'run'; s.way = 15; s.f = 15
            elif s.base == 'kneel': s.start('idle')
            elif s.base == 'idle': s.tick(dt, True)
            elif s.tick(dt): s.start('idle')
        # --- the blow above it
        if 'hit' in q['ev']:
            s.n = s.n % 3 + 1 if s.t - s.last < .7 else 1; s.last = s.t; s.stood = g and sp < 3; s.blow = 'strike' + ('' if s.n == 1 else str(s.n)) + ('' if s.stood else '_run'); s.bf = 0; s.bc = 0.
        elif 'up' in q['ev'] or 'down' in q['ev']: s.stood = g and sp < 3; s.blow = 'down' if 'down' in q['ev'] else 'up' + ('' if s.stood else '_run'); s.bf = 0; s.bc = 0.
        elif s.blow:
            s.bc += dt
            while s.blow and s.bc >= s.sh[W(s.blow)][s.bf][3]:
                s.bc -= s.sh[W(s.blow)][s.bf][3]; s.bf += 1
                if s.bf >= len(s.sh[W(s.blow)]): s.blow = None
        if s.blow and s.stood and s.bf >= 4 and q['want']: s.blow = None
        s.was = q
        if not s.blow: z = s.sh[W(s.base)]; return [(z[min(s.f, len(z) - 1)], 0, 0)], 1 if q['wall'] else q['face']
        b = s.sh[W(s.blow)][s.bf]; third = s.blow.startswith('strike3')
        if s.stood and g and not q['want'] and sp < 3: n, i = ('legs_lunge3' if third else 'legs_lunge'), s.bf
        elif not g: n, i = 'legs_air', s.f if s.base == 'air' else 0 if v > 0 else 9
        elif s.base in ('run_start', 'run_stop', 'land_soft'): n, i = 'legs_' + s.base, s.f
        elif s.base == 'run': n, i = 'legs_run', s.f
        elif s.base == 'turn': n, i = ('legs_lunge', 1) if s.f < 4 else ('legs_run', (15 + s.f - 4) % 16)
        elif s.base in ('dash_run', 'dash'): n, i = 'legs_run', 15
        else: n, i = 'legs_idle', 0
        i = min(i, len(s.sh[n]) - 1); h = s.L['legs'][n]['hip'][i]; return [(s.sh[n][i], 0, 0), (b, h[0], h[1])], q['face']
def back(camx, camy):                                       # a plain room with depth, so that speed can be seen
    im = Image.new('RGB', (VW, VH), (82, 77, 98)); d = ImageDraw.Draw(im); fl = FLOOR + 1 + int(camy)
    for i in range(-2, 8): X = int(i * 90 - camx * .45 % 90); d.rectangle((X, 0, X + 26, fl), fill=(74, 69, 90))
    if fl >= VH: return im
    d.rectangle((0, fl, VW, VH), fill=(38, 35, 48)); d.line((0, fl, VW, fl), fill=(150, 140, 150))
    for i in range(-1, 22): X = int(i * 20 - camx % 20); d.line((X, fl + 2, X, fl + 4), fill=(96, 90, 108))
    return im
def put(im, pics, face, x, y):
    for (c, dx, dy, _), hx, hy in pics:
        if face > 0: im.paste(c, (x + dx + hx, y + dy + hy), c)
        else: f = c.transpose(Image.FLIP_LEFT_RIGHT); im.paste(f, (x - dx - hx - c.width, y + dy + hy), f)
def frames(*script):
    T = os.path.join(ROOT, 'Temp', 'small_hero'); fr = simulate(*script); o = Old(Sheet(T + '/Hero.png', T + '/Hero.json')); D = Sheet(OUTD + '/HeroDust.png', OUTD + '/HeroDust.json'); n = New(Sheet(OUTD + '/Hero.png', OUTD + '/Hero.json'), json.load(open(OUTD + '/layers.json'))); cx = 0.; cy = 0.; out = []; log = []
    for q in fr:
        X, Y = q['x'] * 16, q['y'] * 16; cx += (X + q['vx'] * 2.2 - cx) * .09; cy += (max(0, Y - 70) - cy) * .15; two = []
        for who in (o, n):
            pics, face = who.go(q, 1 / FPS); im = back(cx - VW / 2, cy); sx, sy = int(np.floor(X - cx)) + VW // 2, FLOOR + int(cy) - int(round(Y))
            if q['wall']: ImageDraw.Draw(im).rectangle((sx + 8, 0, VW, VH), fill=(38, 35, 48), outline=(150, 140, 150))
            if who is n:
                keep = []
                for p in n.fx:
                    t = p[4]; f = D.m[p[0]]; i = 0
                    while i < len(f) and t >= f[i][3]: t -= f[i][3]; i += 1
                    if i < len(f): put(im, [(f[i], 0, 0)], p[3], int(np.floor(p[1] * 16 - cx)) + VW // 2, FLOOR + int(cy) - int(round(p[2] * 16))); keep.append(p)
                    p[4] += 1 / FPS
                n.fx = keep; log.append((n.base, n.f, n.blow, n.bf))
            put(im, pics, face, sx, sy); two.append(im)
        im = Image.new('RGB', (VW, VH * 2 + 2), (16, 14, 22)); im.paste(two[0], (0, 0)); im.paste(two[1], (0, VH + 2)); out.append(im)
    return fr, out, log
def label(im, speed):
    b = im.resize((im.width * KX, im.height * KX), 0); d = ImageDraw.Draw(b); F = ImageFont.load_default(26); d.text((16, 10), 'OLD', fill=(250, 240, 210), font=F); d.text((16, 10 + (VH + 2) * KX), 'NEW', fill=(250, 240, 210), font=F); d.text((b.width - 220, 10), speed, fill=(250, 240, 210), font=F); return b
WEAPON = {'': 'sword', 'cinder-fists': 'fists', 'lumen-spear': 'spear', 'moonless-katana': 'katana'}
def film_out(path, parts):                                  # parts: pictures, how often each, what is written on it
    w, h = VW * KX, (VH * 2 + 2) * KX; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE); n = 0
    for F, k, word in parts:
        for i, im in enumerate(F): z = label(im, word(i)).tobytes(); [p.stdin.write(z) for _ in range(k)]; n += k
    p.stdin.close(); p.wait(); print(path, n / 60, 's', os.path.getsize(path) / 1e6, 'MB')
if __name__ == '__main__':                                  # OUT.mp4: ground moves true and 1/4, then the rest true. MOVES.mp4: the rest at a third
    _, A, _ = frames(); fr, B, log = frames(MORE, MORE_END); seen = {b for b, *_ in log} | {b for _, _, b, _ in log if b}; print('moves shown in the second part:', sorted(seen))
    film_out(sys.argv[1], [(A, 1, lambda i: 'true speed'), (A, 4, lambda i: '1/4 speed'), (B, 1, lambda i: 'true, ' + WEAPON[fr[i]['weapon']])])
    if len(sys.argv) > 2: film_out(sys.argv[2], [(B, 3, lambda i: '1/3, ' + WEAPON[fr[i]['weapon']])])
