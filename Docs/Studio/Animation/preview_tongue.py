# The tongue of fire, by the rules of HANDOFF.md.   python3 preview_tongue.py film OUT.mp4 i/n (slices, joined with ffmpeg) | strip SCENE A B STEP (true seconds of the scene) | still OUT.png
import sys, json, subprocess; sys.dont_write_bytecode = True
import preview_tiers
from preview_tiers import *
FX['FireTongue'] = fxs('FireTongue'); BR = fxs('unused/DryBrush'); TP = json.load(open(OUTD + '/tongue_places.json')); LONG = TP['dots']; HALF = 5.5; EMB = 0
def cut(c, L, way):                                         # THE RULE at a wall: the picture is cut at L dots from its start, nothing else. None: nothing of it is before the wall
    im, dx, dy, t = c; w, h = im.size
    if way == 'side': n = L - dx; return (im.crop((0, 0, min(w, n), h)), dx, dy, t) if n > 0 else None
    if way == 'down': n = L - dy; return (im.crop((0, 0, w, min(h, n))), dx, dy, t) if n > 0 else None
    n = L + dy + h; n = min(h, n); return (im.crop((0, h - n, w, h)), dx, dy + h - n, t) if n > 0 else None
class Fire(Life):
    def __init__(s, keys, tiers, foes, end, x0, wall=None, brush=None, fps=60):
        super().__init__(keys, tiers, [], end, x0, (), fps); s.live = [dict(f, left=f['hp'], dead=None, hits=[]) for f in foes]; s.wall = wall; s.brush = brush; s.fire = []; s.lit = None; s.log = []; s.pause = []
        for k, q in enumerate(s.Q):
            e = [n for n in q['ev'] if n in ('hit', 'up', 'down')]
            if not e: continue
            t = k / fps; pics, face, x, y, T, _, b, i = s.pics[k]; v = TIER[T]; m = b.split('-')[0].replace('_run', ''); way = m if m in ('up', 'down') else 'side'; ax, ay = TP['moves'][b][0]; ax += pics[1][1]; ay += pics[1][2]; X_ = x + (ax if face > 0 else -1 - ax); Y_ = y + ay; took = []
            def near(f, r0, r1):                            # is he between r0 and r1 dots along the blow, from the hero's middle
                fx, fy = f['x'] - x, (f['y'] - 12 if f['f'] == 'Scavenger' else f['y']) - (y - 19); al, ac = dict(side=(fx * face, fy), up=(-fy, fx), down=(fy, fx))[way]; return r0 <= al + 9 and al - 9 <= r1 and abs(ac) < 9 + (HALF if r0 else 20)
            reach = dict(side=ax, up=-ay - 19, down=ay + 19)[way]; L = LONG
            if way == 'side' and wall and face > 0: L = min(LONG, wall - X_)
            if way == 'down': L = min(LONG, -Y_)
            for f in s.live:
                if f['dead'] is not None: continue
                blade = near(f, 0, reach); far = T == 'hot' and not blade and near(f, reach, reach + L)
                if not (blade or far): continue
                d = v['dmg'] if blade else 2; f['left'] -= d; f['hits'].append(t); dead = f['left'] <= 0; f['dead'] = t if dead else None; f['burn'] = dead and T == 'hot'; hx, hy = f['x'] - 6 * face * (way == 'side'), f['y'] - 2 if f['f'] == 'Pegion' else f['y'] - 18
                if blade: took.append(f); s.pause.append((t + .5 / fps, v['kill'] if dead else v['hit'])); s.fx.append((t, dict(whole='Hit', warm='HitWarm', hot='HitHot')[T], 'hit', hx, hy, face, 1)); s.fx += [(t, 'HitHot', 'embers', hx, hy, face, 1)] * (T == 'hot' and EMB)
                else: s.fx.append((t, 'FireTongue', 'lick', hx, hy, face, 1))
                s.log.append((round(t, 2), T, b, 'blade' if blade else 'tongue', d, f['left']))
            if T == 'hot':
                s.fire.append((t, TP['tongue'][b], X_, Y_, face, way, L, bool(took)))
                if L < LONG: s.fire.append((t, 'splash', X_ + (L - 1) * face if way == 'side' else X_, Y_ if way == 'side' else Y_ + L, face, way, LONG, False))
                if brush and s.lit is None and way == 'side' and face * (brush - X_) - 32 < L: s.lit = t
        s.pause.sort(); s.real = end + sum(p for _, p in s.pause)
    def draw(s, im, r, fl, layer=True):
        t = min(s.clock(r), s.end - 1e-6)
        if s.brush:
            u = t - s.lit if s.lit is not None and t >= s.lit else None; c = BR['unlit'][0]
            if u is not None:
                c = None
                for p in BR['catch'] + BR['burn'] * 3 + BR['die'] + BR['glow']:
                    if u < p[3]: c = p; break
                    u -= p[3]
                c = c or BR['burnt'][0]
            im.paste(c[0], (s.brush + c[1], fl + c[2] + 1), c[0])
        keep = s.live; s.flames(im, t, fl, True); s.draw_foes(im, r, fl); s.flames(im, t, fl, False)
        s.live = []; o = super().draw(im, r, fl); s.live = keep; return o
    def flames(s, im, t, fl, low):
        for a, m, X_, Y_, f, way, L, under in s.fire:       # over the foes, for it goes through them; but where the blade itself struck, under them, or nobody sees whom he hit. Always behind him, so the arc lies on its root
            if under != low: continue
            u = t - a
            if u < 0: continue
            for c in FX['FireTongue'][m]:
                if u < c[3]:
                    if m == 'splash' and way == 'down': z = c[0].transpose(Image.ROTATE_270); c = (z, c[2], c[1], 0)
                    if L < LONG: c = cut(c, L, way)
                    if c: z = c[0] if f > 0 else c[0].transpose(0); im.paste(z, (X_ + (c[1] if f > 0 else 1 - c[1] - z.width), fl + Y_ + c[2]), z)
                    break
                u -= c[3]
    def draw_foes(s, im, r, fl):                            # Life draws foes and hero in one go: here the foes alone
        K = preview_tiers; old = K.put, s.fx; K.put = lambda *a: None; s.fx = []
        try: super().draw(im, r, fl)
        finally: K.put, s.fx = old
# ---------- the scenes
SAND = (214, 186, 140); PLATE = Image.open(f'{HERE}/people/plates/passage.png').convert('RGB')
def pale(w, h, fl):
    im = Image.new('RGB', (w, h), SAND); d = ImageDraw.Draw(im); [d.rectangle((i, 0, i + 30, fl), fill=(204, 175, 128)) for i in range(20, w, 90)]; d.rectangle((0, fl + 1, w, h), fill=(92, 74, 62)); d.line((0, fl + 1, w, fl + 1), fill=(240, 220, 178)); return im
def bird(x, y, hp=4, t=0): return dict(f='Pegion', hp=hp, x=x, y=y, clips=[(0, 'Fly')])
def scenes(fps=60):
    A = [Fire([(.25 + i * v['gap'], 'hit', 0) for i in range(5)] + [(.25 + 5 * v['gap'], 'up', 0)], [(0, T)], [], 2.7, 110, fps=fps) for T, v in TIER.items()]
    B = Fire([(.55, 'hit', 0), (.88, 'hit', 0), (1.3, 'x', 1), (1.9, 'hit', 0), (1.91, 'x', 0)], [(0, 'hot')], [bird(190, -20), bird(262, -20, 5)], 2.6, 96, fps=fps)
    C = Fire([(.35, 'up', 0), (.68, 'up', 0), (1.25, 'x', 1), (1.3, 'jump', 0), (1.43, 'letgo', 0), (1.75, 'x', 0), (1.83, 'down', 0)], [(0, 'hot')], [bird(100, -98), bird(205, -14, 2)], 2.7, 98, fps=fps)
    D = Fire([(0, 'x', 1), (.22, 'hit', 0), (.24, 'x', 0), (.75, 'hit', 0), (1.08, 'hit', 0), (1.5, 'jump', 0), (1.6, 'letgo', 0), (1.78, 'down', 0)], [(0, 'hot')], [], 2.75, 102, wall=231, fps=fps)
    E = Fire([(.3, 'hit', 0), (.95, 'x', 1)], [(0, 'hot')], [], 2.1, 60, brush=190, fps=fps)
    G = Fire([(.2, 'hit', 0), (.75, 'kneel', 1), (1.95, 'kneel', 0), (2.15, 'hit', 0), (2.51, 'hit', 0)], [(0, 'hot'), (1.45, 'warm')], [], 3.0, 130, fps=fps)
    return dict(A=A, B=B, C=C, D=D, E=E, G=G)
WORD = dict(B='out of reach of the blade: the tongue alone, 2', C='overhead, then falling', D='at a wall, and on the ground', E='dry brush', G='he rests: the next blow is dry')
def pic(S, n, r):
    if n == 'A':
        im = Image.new('RGB', (320, 360))
        for k, s in enumerate(S['A']): z = (room, room, room)[k](320, 120, 104); s.draw(z, min(r, s.real - .001), 104); im.paste(z, (0, 120 * k))
        return im
    fl = 152 if n == 'D' else 148; z = PLATE.crop((250, 160, 570, 340)) if n == 'D' else pale(320, 180, fl) if n == 'C' else room(320, 180, fl); S[n].draw(z, r, fl); return z
def big(S, n, r):
    if n == 'A':
        o = Image.new('RGB', (1920, 1080), (12, 10, 16)); z = pic(S, n, r)
        for k, T in enumerate(TIER): o.paste(z.crop((70, 120 * k, 230, 120 * k + 120)).resize((640, 480), 0), (640 * k, 300)); shout(o, (640 * k + 20, 320), TIER[T]['word'])
        return o
    o = pic(S, n, r).resize((1920, 1080), 0); shout(o, (26, 20), WORD[n]); return o
if __name__ == '__main__':
    if 'embers' in sys.argv: EMB = 1
    S = scenes(); R = {n: (max(s.real for s in v) if n == 'A' else v.real) for n, v in S.items()}
    if sys.argv[1] == 'film':
        J = [(n, j / 60) for n in S for j in range(int(R[n] * 60))]; i0, n0 = map(int, sys.argv[3].split('/')); J_ = J[len(J) * i0 // n0:len(J) * (i0 + 1) // n0]
        if i0 == 0: print('film s', len(J) / 60, R); [print(n, S[n].log) for n in 'BCDEG']
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-threads', '1', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE); [p.stdin.write(big(S, *q).tobytes()) for q in J_]; p.stdin.close(); p.wait()
    elif sys.argv[1] == 'strip':
        n = sys.argv[2]; a, b, st = map(float, sys.argv[3:6]); I = np.arange(a, b, st); o = None
        for k, r in enumerate(I):
            z = pic(S, n, r); z = z.crop((60, 0, 260, 360)) if n == 'A' else z.resize((480, 270), 0); o = o or Image.new('RGB', (z.width * (7 if n == 'A' else 4), z.height * -(-len(I) // (7 if n == 'A' else 4)))); ImageDraw.Draw(z).text((3, 2), f'{r:.3f}', fill=(255, 255, 140)); c = o.width // z.width; o.paste(z, (k % c * z.width, k // c * z.height))
        o.save(f'/tmp/t/ts_{n}.png')
