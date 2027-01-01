# The hero's movement, second round: many pictures, flowing into each other, and the blow in two layers.
#   python3 hero_flow.py            -> hero/Hero.png/.json, hero/HeroHot.png/.json, hero/Times.txt, hero/layers.json
#   python3 hero_flow.py look run turn ...   -> /tmp/t/look.png, those moves at 6x and filled black, to judge them by eye
# The drawing itself (limbs, cloak, stamps) is in rig.py. Which picture is shown when: HANDOFF.md
import sys, json, copy
import rig
from rig import *
from PIL import Image, ImageDraw
OUTD = os.path.join(HERE, 'hero'); DOT = 16; RUN = 13.8 * DOT; STRIDE = 80; REF = V(-.5, -10.5)
G = 49.7 * DOT
def vec(*a): return np.array(a, float)

# ---------- poses by hand. Everything is measured from the hip, feet from the foot point
STAND = dict(hip=vec(-2.5, -10.5), neck=vec(.5, -6.5), head=vec(-4.5, -7.5), kind='L', near=vec(3.5, .5, 0), far=vec(-2, .5, 0), hn=vec(4.5, -.5), hf=vec(3, 0), blade=26., long=17., flame='up', behind=0, tip=None, core=0, bn=-1, bf=-1, air=0)
def K(base=STAND, **k): return {**base, **{a: (vec(*b) if isinstance(b, tuple) and a != 'flame' else b) for a, b in k.items()}}
EX = ('keep', 'wall', 'mirror', 'wings', 'lost', 'thrust')
NUM = ('hip', 'neck', 'head', 'near', 'far', 'hn', 'hf', 'blade', 'long')
def ease(u, kind): return {'l': u, 'o': 1 - (1 - u) ** 2.2, 'i': u ** 2, 's': u * u * (3 - 2 * u)}[kind]
def between(keys, t):                                      # keys: (ms, pose, how we come to it). What is a word or a yes or no changes at the key
    if t <= keys[0][0]: return dict(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else 'o'); p = dict(a[1])
            for n in NUM:
                if p[n] is not None and b[1][n] is not None: p[n] = p[n] + (b[1][n] - p[n]) * u
            if p['tip'] is not None and b[1]['tip'] is None: q = a[1]['tip'] + .5 - a[1]['hip'] - a[1]['hn']; w = np.degrees(np.arctan2(q[1], q[0])); g = b[1]['blade']; g += 360 * round((w + 1 - g) / 360) if 'turn' not in b[1] else b[1]['turn']; p['tip'] = None; p['blade'] = w + (g - w) * u; p['long'] = np.hypot(*q) + (b[1]['long'] - np.hypot(*q)) * u
            elif p['tip'] is not None and b[1]['tip'] is not None: p['tip'] = p['tip'] + (b[1]['tip'] - p['tip']) * u
            return p
    return dict(keys[-1][1])
def full(p, num=0):                                         # from the hip's measure to the picture's
    h = p['hip']; return dict(hip=h, neck=h + p['neck'], head=(p['kind'], *p['head']), near=(p['near'][:2], p['near'][2]), far=(p['far'][:2], p['far'][2]), hn=h + p['hn'], hf=h + p['hf'], blade=p['blade'], long=p['long'], tip=p['tip'], flame=p['flame'] if isinstance(p['flame'], tuple) else (p['flame'], num % sum(k[0] == p['flame'] for k in FL[0])), behind=p['behind'], core=p['core'], bn=p['bn'], bf=p['bf'], air=p['air'], **{k: p[k] for k in EX if k in p})

class Move:
    def __init__(s, pics, times, cloak, poses): s.pics, s.times, s.cloak, s.poses = pics, times, cloak, poses
DT = 1 / 600
def film(pose, times, cloak, vel=lambda t: (0, 0), flut=1., freq=5.5, front=lambda t: 0., loops=0, fl=45, loop=False, inertia=.8):
    # pose(ms) -> pose; the cloak is carried through every millisecond of it, and a picture is taken where it begins (a little after, so the first one already moves)
    T = sum(times) / 1000; at = np.cumsum([0] + list(times[:-1])) / 1000 + (0 if loop else min(times) / 2000); n = max(1, int(round(T / DT))); dt = T / n; out = []
    if not loop: cloak.p += (cloak.top(full(pose(0))).mean(0) - cloak.p[:, 0].mean(0)) * np.linspace(1, .45, NP)[None, :, None]      # a pose may jump; his cloak goes along most of the way
    for c in range(loops + 1):
        q = 0
        for i in range(n):
            t = i * dt; p = pose(t * 1000); P = full(p)
            if c == loops and q < len(at) and t >= at[q] - 1e-9: p0 = pose(0. if q == 0 else sum(times[:q])); P0 = full(p0, int(at[q] * 1000 / fl + .01)); out.append((P0, cloak.x + cloak.top(P0).mean(0) - cloak.top(P).mean(0), p0)); q += 1      # the pose of its first moment, the cloak of its middle
            v = np.array(vel(t), float); a = (np.array(vel(t + dt), float) - v) / dt; cloak.step(P, v, a * inertia if not loop else (0, 0), dt, flut=flut, freq=freq, front=front(t))
    while len(out) < len(at): out.append((full(p, len(out)), cloak.x.copy(), p))
    return Move(out, list(times), cloak, [o[2] for o in out])
def rest(p, vel=(0, 0), T=1.2, flut=0):
    c = Cloak(full(p))
    for _ in range(int(T * 400)): c.step(full(p), vel, (0, 0), 1 / 400, flut=flut)
    return c

# ---------- run: 80 dots of ground are two steps, 16 pictures, 5 dots each. A standing foot goes back exactly 5 dots a picture
FOOT = [(14,.5,0),(9,.5,0),(4,.5,0),(-1,.5,0),(-6,.5,28),(-11,.5,55),(-15,-2,78),(-16,-4.5,95),(-14,-6.5,100),(-9.5,-7,92),(-4,-6.5,75),(2,-5.5,52),(8,-4.5,30),(13,-3.5,10),(16.5,-2.2,-8),(17,-.8,-10)]
def ring(F):
    F = np.array(F, float); n = len(F)
    def at(p): p %= n; i = int(p); u = p - i; a, b, c, d = (F[(i + o) % n] for o in (-1, 0, 1, 2)); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    return at
foot = ring(FOOT)
def running(p):                                             # lowest when the foot has taken his weight, highest between two steps; the arms go against the legs
    n, f = foot(p), foot(p + 8); sw = np.sin(p * np.pi / 8 + .6)
    return K(hip=(-.5, -10.3 + 1.3 * np.cos(p * np.pi / 4 - .9)), neck=(6.2, -7), head=(-1, -8), near=tuple(n), far=tuple(f), hn=(-5.5 - 2 * sw, .5 + .8 * sw), hf=(10.5 + 2.5 * sw, -4 - 1.5 * sw), blade=168 + 4 * sw, long=19., flame='back', behind=1)
TR = STRIDE / RUN * 1000
def phase(ms): return ms / TR * 16

# the hand-drawn standing picture (small_hero.py) is how he stands. Its six bodies breathe; the hem gets a slow wave, the skull follows the chest a little later, the flame has its own time
def standing(i, n=12):
    T = H.read()['idle']; p = dict(T[i % n // 2]); q = T[(i - 1) % n // 2]; b = p['body']; h, w = b.shape; x0 = int(p['at'][0]); z = np.full((h, w + 4), '.', '<U1')
    for r in range(h):
        u = max(0, r - 6) / (h - 7); s = int(round(1.45 * u * np.sin(2 * np.pi * i / n - u * 2.6))); row = b[r]; c = -7 - x0
        for e in range(w): z[r, e + 2] = row[e]
        L = row[:c].copy(); z[r, 2:c + 2] = '.'; z[r, 2 + s:2 + s + c] = L
        if s > 0: z[r, 2:2 + s] = '.'                       # the back of the hem moves, what hangs at his side stays
        if s < 0 and row[c - 1] != '.': z[r, 2 + s + c:2 + c] = row[c - 1]
    p['body'] = z; p['at'] = [x0 - 2, p['at'][1]]; p['skull'] = [p['skull'][0], p['skull'][1], q['skull'][2]]; p['flame'] = ['up', str(i % 6)]; return p
def tier(p, hot):                                           # H.draw() knows two flames; the middle one is handed to it in the place of the small one
    H.FL = (FL[2 if hot == 2 else 0], FL[1]); H_HOT[0] = hot; return p
H_HOT = [0]; H.shaft = lambda *a: rig.shaft(*a, H_HOT[0])
def fired(g, p, hot, l, name):                              # the same fire for a hand-drawn picture: l is the line of his blade
    if hot and l is not None:
        x0, y0, x1, y1 = l; L = np.hypot(x1 - x0, y1 - y0); u, v = ((XX - x0) * (x1 - x0) + (YY - y0) * (y1 - y0)) / L, ((XX - x0) * (y1 - y0) - (YY - y0) * (x1 - x0)) / L; on = (u > -1) & (u < L + 2.5) & (abs(v) < 1.8)
        if hot == 1: z = (g == 'i') & on; g[(g == 'k') & on & (nd.binary_dilation(z, [[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & (u > 2.5)] = 'o'; g[z] = 'y'
        else: g[on & (g == 'i') & (u > L - 5)] = 'y'
    if hot and 'core' in p and name != 'dead':
        c = V(float(p['core'][1]) + .5, float(p['core'][2]) + .5); hang = c + V(-5.2, -2) + np.linspace(0, 1, 9)[:, None] * V(-3, 7.5) if name == 'idle' else None; bodycrack(g, c, V(0, -1), V(-1, 0), hang, hot)
    if hot and 'skull' in p and name != 'dead': skullcrack(g, p['skull'][0], int(p['skull'][1]), int(p['skull'][2]), hot)
    return g
def byhand(p, hot, wear, name):                             # a hand-drawn picture with whatever he carries
    if wear == 'sword': return fired(H.draw(tier(p, hot), lit(hot)), p, hot, None if name == 'dead' else H.blade(p, name, p.get('src', 0)), name)
    l = H.blade(p, name, p.get('src', 0)); q = H.bare(p, name, p.get('src', 0), l); x, y, a, b = l
    if name == 'idle':                                      # nothing of the sword stays beside his thigh
        bd = q['body'].copy(); z = bd[9:16, max(0, 1 - int(q['at'][0])):]; z[np.isin(z, list('ki'))] = '.'; q['body'] = bd
    if wear == 'spear': d = np.array((a - x, b - y)) / np.hypot(a - x, b - y); q = dict(q, under=((x, y), (.06, -1), -y - .5, 46 + y) if name == 'idle' else ((x, y), tuple(-d), 20, 34), dry=name == 'idle')
    g = fired(H.draw(tier(q, hot), lit(hot)), q, hot, None, name)
    if wear == 'katana':
        k = V(2, -12.5) if name == 'idle' else V(5, -8.5); sheath(g, k, 158 if name == 'idle' else 183); hand(g, k + V(.5, 0)); g[OY + 1:] = '.'
    return g
def build():
    M = {}; C = {}
    # --- standing. Chest first, skull a little later, the hem last
    def idle(t): a = np.sin(t / 1080 * 2 * np.pi); b = np.sin(t / 1080 * 2 * np.pi - .9); return K(neck=(.5 - .2 * a, -6.6 - .55 * a), head=(-4.5, -7.5 - .55 * (b - a)), hn=(4.5, -.5 - .5 * b), hf=(3, -.4 * a), blade=26 + 1.2 * b)
    M['idle'] = film(idle, [90] * 12, rest(STAND, (52, 0)), vel=lambda t: (52 + 16 * np.sin(t / 1.08 * 2 * np.pi), 0), loops=3, loop=True, flut=3, freq=1 / 1.08, fl=90); C['idle'] = M['idle'].cloak; M['idle'].hand = {i: standing(i) for i in range(12)}
    run = film(lambda t: running(phase(t)), [TR / 16] * 16, rest(running(0), (RUN, 0), .6, 1), vel=lambda t: (RUN, 0), loops=4, loop=True, flut=2.4, freq=2000 / TR, fl=TR / 8); run.times = [23] * 16; M['run'] = run; C['run'] = run.cloak
    # --- starting: the far foot stays where it stands and pushes him off. tau: how fast he gets his speed, from the physics asset
    tau = .05; sp = lambda t: RUN * (1 - np.exp(-t / tau)); gone = lambda ms: RUN * (ms / 1000 - tau * (1 - np.exp(-ms / 1000 / tau)))
    def start(ms):
        u = min(1, ms / 100); e = ease(u, 'o'); e2 = ease(u, 'o'); R = running(13.6); x = gone(ms); p = between([(0, K(hip=(0, -9), neck=(6, -5.5), head=(-2, -8), hn=(-2, 2), hf=(7, -2), blade=130., behind=0, flame='lean')), (100, R, 'o')], ms)
        p['near'] = vec(3.5 + 11.5 * e2, .5 - 5.2 * np.sin(np.pi * min(1, u * .9)), 25 * (1 - u)); p['far'] = vec(-2 - x, .5, min(70, 6 * x)); p['behind'] = 1; p['blade'] = 140 + 30 * e; p['flame'] = 'lean' if ms < 50 else 'back'; return p
    c = copy.deepcopy(C['idle']); c.t = 13.6 / 16 * TR / 1000 - .1; M['run_start'] = film(lambda ms: start(ms) if ms < 100 else K(running(13.6 + phase(ms - 100))), [25] * 4 + [23] * 4, c, vel=lambda t: (sp(t), 0), flut=1.8, freq=2000 / TR)      # the wave in the cloth keeps time with the run that follows
    # --- stopping: the heel goes in ahead of him, the body hangs back, the cloak comes past him and falls back
    tb = .04; BR = K(hip=(-4, -9), neck=(-3, -6.5), head=(-4, -7.5), near=(10.5, -1, -32), far=(-5.5, .5, 20), hn=(-3.5, 1), hf=(7.5, -5), blade=150., behind=0, flame='fwd')
    low = K(hip=(-1.5, -9), neck=(2, -6.5), head=(-3.5, -8), near=(7, .5, 0), far=(-4, .5, 15), hn=(5, 1), hf=(5, 0), blade=22., flame='lean')
    M['run_stop'] = film(lambda ms: between([(0, K(running(1), near=(12.5, -.6, -20), far=(-5, .5, 30))), (35, BR), (85, K(BR, neck=(-1.5, -6.3)), 'l'), (150, low, 's'), (190, K(low, near=(3.5, .5, 0), far=(-2, .5, 0)), 's'), (290, STAND, 's')], ms), [25, 30, 30, 35, 35, 40, 45, 50], copy.deepcopy(C['run']), vel=lambda t: (RUN * np.exp(-t / tb), 0), front=lambda t: 5 * np.exp(-((t - .13) / .07) ** 2), inertia=.12)
    # --- turning round at full speed. Drawn in the new direction: he comes sliding backwards, the far foot holds, the skull is round first, then the chest, the cloak last
    T0 = K(hip=(1, -9), neck=(-3, -7), head=(-4, -8), kind='-L', near=(3, .5, 0), far=(-12, .5, -25), hn=(4, 1), hf=(-6, -1), blade=20., flame=('fwd', 0), behind=1); T1 = K(hip=(1.5, -8.5), neck=(0, -6.5), head=(-4, -8), kind='F', near=(4, .5, 0), far=(-12, .5, 0), hn=(5, 2), hf=(-3, 0), blade=75., flame=('up', 1), behind=1)
    T2 = K(hip=(1.5, -8.5), neck=(4, -6.5), head=(-2, -8), kind='Q', near=(7, -2, 10), far=(-12, .5, 20), hn=(-1, 2), hf=(7, -1), blade=130., flame=('lean', 1), behind=1); T3 = K(running(14.5), hip=(.5, -9.5))
    tp = lambda ms: between([(0, T0), (20, T1, 's'), (40, T2, 's'), (62, K(T3, near=(14, -3, 0), far=(-13, .5, 50)), 's'), (80, T3, 's')], ms) if ms < 80 else running(14.5 + phase(ms - 80))
    c = copy.deepcopy(C['run']); N0 = full(running(0))['neck']; R0 = c.p - N0; out = []; c.w = RUN
    def round_him(sx, ms, lift=0):                          # the cloak goes round him: seen from the side its length gets short and then long again, and what is short hangs deeper
        q = R0.copy(); q[..., 0] *= sx; q[..., 1] += np.abs(R0[..., 0]) * (1 - abs(sx)) * .75 - lift * np.abs(R0[..., 0]) * .3; c.p = q + full(tp(ms))['neck']; c.v[:] = 0
    for i, (sx, lift) in enumerate(((-.95, 0), (-.62, .1), (.38, 0), (.66, .5))): ms = i * 20 + 8; round_him(sx, ms, lift); P = full(tp(ms), i); out.append((P, c.x.copy(), tp(ms)))
    d = np.diff(c.p, axis=1); c.p[:, 1:] = c.p[:, :1] + np.cumsum(d / np.hypot(d[..., 0], d[..., 1])[..., None] * (LEN * .92 / (NP - 1))[:, None, None], 1); c.len = .92      # pulled out to its full length again, or it would snap
    c.v[..., 0] = -60; c.t = 14.5 / 16 * TR / 1000; f = film(lambda ms: tp(ms + 80), [23] * 5, c, vel=lambda t: (RUN * 1.4, 0), flut=2, freq=2000 / TR); M['turn'] = Move(out + f.pics, [20] * 4 + [23] * 5, c, [o[2] for o in out] + f.poses)
    S1 = K(kind='F', neck=(.2, -6.5), head=(-4, -8), hn=(3, 1), hf=(-3, 1), blade=70., hip=(-2, -9.5))
    M['turn_stand'] = film(lambda ms: between([(0, K(STAND, kind='-Q', head=(-5, -8), hn=(0, 1), blade=110.)), (28, S1), (60, S1)], ms), [28, 28], copy.deepcopy(C['idle']), vel=lambda t: (-60 + 1500 * t, 0))
    air(M, C); blows(M, C); rest_of(M, C)
    for n in ('run_stop', 'land_soft', 'land_hard', 'hurt'): M[n].hand = {len(M[n].pics) - 1: standing(0)}
    M['dash_run'].hand = {0: dict(H.read()['dash'][3], src=3)}      # every way to stand ends in the standing picture
    return M, C

# ---------- in the air. Ten pictures, chosen by the speed upwards (units a second, lower end of each)
RISE = [27, 20, 13.5, 8, 3.5, -.5, -5, -10, -15.5, -99]
def air(M, C):
    J = [(32, K(hip=(-1, -11.5), neck=(4.5, -8), head=(-4.5, -9), kind='U', near=(2, 2.5, 62), far=(-7, 1.5, 78), hn=(-4, 3), hf=(6, -5), blade=128., long=19., flame='tail', behind=1, air=1)),
         (24, K(hip=(-1, -11.5), neck=(4.5, -7.8), head=(-3, -8.5), kind='L', near=(3.5, -.5, 50), far=(-7.5, 1, 80), hn=(-5.5, 2), hf=(7, -4.5), blade=138., long=19., flame='back', behind=1, air=1)),
         (14, K(hip=(-1, -11), neck=(5, -7.2), head=(-2, -8), near=(5, -4, 30), far=(-6.5, -1, 82), hn=(-6.5, .5), hf=(8, -3), blade=152., long=19., flame='back', behind=1, air=1)),
         (5, K(hip=(-1, -11), neck=(5, -7), head=(-2, -8), near=(5, -5, 25), far=(-4.5, -3, 75), hn=(-7.5, -1), hf=(8.5, -3.5), blade=166., long=19., flame='lean', behind=1, air=1)),
         (-3, K(hip=(-1, -11), neck=(4.5, -7), head=(-2.5, -8), near=(4, -4, 28), far=(-4.5, -2.5, 70), hn=(-8, -3), hf=(8.5, -5), blade=183., long=19., flame='lean', behind=1, air=1)),
         (-11, K(hip=(-1, -11.5), neck=(3.5, -7.2), head=(-3, -8), near=(3.5, -1.5, 30), far=(-5, -1, 62), hn=(-8, -5), hf=(8, -6.5), blade=200., long=19., flame='tall', behind=1, air=1)),
         (-20, K(hip=(-1, -11.5), neck=(2.5, -7.2), head=(-3.5, -8), near=(4, 1, 22), far=(-4.5, .5, 50), hn=(-7.5, -6), hf=(7.5, -7.5), blade=207., long=19., flame='tall', behind=1, air=1))]
    def by(v):
        k = [(-a, b, 's') for a, b in J]; return between(k, -v)
    v, t = 32.3, 0; ts = [0]; vs = [32.3]                   # a whole jump, as the physics asset makes it: lighter at the top, heavier on the way down
    while v > -20: g = 49.7 * (.6 if abs(v) < 4 else 1.35 if v < 0 else 1); v -= g / 1000; ts.append(ts[-1] + 1); vs.append(v)
    vy = lambda ms: float(np.interp(ms, ts, vs)); T = ts[-1]; MID = [29.5, 23.5, 16.5, 10.5, 5.5, 1.5, -2.8, -7.5, -12.8, -18]
    cuts = [float(np.interp(-m, [-q for q in vs], ts)) for m in MID]; times = [int(b - a) for a, b in zip([0] + cuts, cuts + [T])]
    f = film(lambda ms: by(vy(ms)), times, copy.deepcopy(C['run']), vel=lambda t: (RUN * .75, -vy(t * 1000) * DOT), fl=70, flut=.6)
    c = copy.deepcopy(C['run']); pics = []; n = T; q = 0
    for ms in range(T):
        p = by(vy(ms)); P = full(p, q); 
        if q < 10 and ms >= cuts[q]: pics.append((P, c.x.copy(), p)); q += 1
        V0 = vec(RUN * .75, -vy(ms) * DOT); c.step(P, V0, (0, 0), .001, flut=.6)
    M['air'] = Move(pics, [60] * 10, c, [p[2] for p in pics]); C['air'] = c
    # falling for long at full speed: the last picture, its cloak beating
    F = J[-1][1]; M['fall'] = film(lambda ms: K(F, hip=(-1, -11.5 + .4 * np.sin(ms / 240 * 2 * np.pi))), [60] * 4, copy.deepcopy(c), vel=lambda t: (RUN * .5, 20 * DOT), loops=3, loop=True, freq=1 / .24, fl=60, flut=1.3); C['fall'] = M['fall'].cloak
    O = K(hip=(1.5, -12), neck=(5, -7.5), head=(-4, -9), kind='U', near=(1, 3, 75), far=(-9, .5, 70), hn=(-3, 4), hf=(7, -4), blade=120., long=19., flame='back', behind=1, air=1)
    M['takeoff'] = film(lambda ms: between([(0, K(O, hip=(1, -10.5), near=(4, -1, 30), far=(-7, .5, 45), kind='L', head=(-2, -8))), (30, O), (60, J[0][1])], ms), [25, 30], copy.deepcopy(C['run']), vel=lambda t: (RUN * .6, -32 * DOT))
    # landing. Soft: the knees take it and he is up again. Hard: down on his hand, the cloak falls over him
    D = K(hip=(-1, -7), neck=(4, -5), head=(-2.5, -8), near=(5, .5, 0), far=(-5, .5, 20), hn=(-4, 0), hf=(6, 1), blade=185., long=18., flame='tall', behind=1)
    L = K(hip=(-1, -5.5), neck=(6.5, -3.5), head=(-2, -8), near=(6, .5, 0), far=(-7, .5, 45), hn=(-5, -2), hf=(8, 3.5), blade=192., long=18., flame='tall', behind=1)
    drop = lambda t: (40 * np.exp(-t / .1), 320 * np.exp(-t / .075))
    M['land_soft'] = film(lambda ms: between([(0, K(D, hip=(-1, -9), neck=(3, -6.5))), (25, D), (60, K(D, hip=(-1, -7.5), blade=190.), 'l'), (105, K(hip=(-2, -9.5), blade=60., behind=0, long=17.), 's'), (150, STAND, 's')], ms), [25, 25, 30, 30, 30, 30], copy.deepcopy(C['fall']), vel=drop)
    M['land_hard'] = film(lambda ms: between([(0, K(D, hip=(-1, -8))), (30, L), (120, K(L, hip=(-1, -5.9)), 'l'), (190, K(D, hip=(-1, -7.5), blade=150., hn=(-3, 1)), 's'), (270, K(hip=(-2.5, -9.5), behind=0), 's'), (330, STAND, 's')], ms), [25, 25, 30, 35, 40, 35, 35, 35, 35, 45], copy.deepcopy(C['fall']), vel=drop)
    # dash: a spear of cloth. Out of it into a stride, or into the fall
    A = K(hip=(-3, -9), neck=(8, -4), head=(-.5, -6.5), near=(-19.5, -6.5, 95), far=(-21, -8, 92), hn=(-9, 2.5), hf=(8, 3), blade=178., long=18., flame='dart', behind=1); HG = K(A, hip=(-4, -11), neck=(9.5, -2), head=(0, -6))
    M['dash_in'] = film(lambda ms: between([(0, K(running(5), hip=(-1, -9), neck=(7, -5.5))), (22, A), (40, HG)], ms), [22], copy.deepcopy(C['run']), vel=lambda t: (480, 0))
    M['dash'] = film(lambda ms: K(HG, hip=(-4, -11 + .1 * np.sin(ms / 72 * 2 * np.pi))), [24] * 3, copy.deepcopy(C['run']), vel=lambda t: (480, 0), loops=6, loop=True, freq=1000 / 72, fl=24, flut=.8); T = H.read()['dash']; M['dash'].hand = {i: dict(T[k], src=k, flame=['dart', str(i % 2)]) for i, k in enumerate((1, 2, 1))}
    for c in (M['dash'].cloak,): c.len = 1.25                 # the long line of the dash does not snap short, it is drawn in
    R = running(15); brake = lambda t: (RUN + 260 * np.exp(-t / .03), 0)
    M['dash_run'] = film(lambda ms: between([(0, K(HG, near=(4, -4, 30), far=(-16, -5, 85), flame='back')), (60, R, 's'), (75, R)], ms), [22, 22, 22], copy.deepcopy(M['dash'].cloak), vel=brake, flut=.3)
    F0 = by(0); M['dash_air'] = film(lambda ms: between([(0, K(HG, near=(-3, -3, 50), flame='back')), (75, F0, 's')], ms), [25, 25, 25], copy.deepcopy(M['dash'].cloak), vel=brake, flut=.3)

# ---------- blows. The upper body alone; the legs are another picture under it. All hips of the upper body are at REF, and the numbers of hand, point and arc are those of small_hero.py, so the reach is the same
def blows(M, C):
    def at(hx, hy): return tuple(vec(hx, hy) - REF + .5)
    def B(hand, tip, **k): return K(K(hip=tuple(REF), neck=(4.5, -7), head=(-3, -8), near=(15, .5, 0), far=(-10, .5, 20), hf=(-1.5, 2), bf=1, behind=0, flame='lean'), hn=at(*hand), tip=tip, **k)
    BL = H.BLADE; l = lambda n, i: (BL[n][i][:2], BL[n][i][2:]); A = {n: {i: H.read()[n][i]['arc'] for i in (2, 3, 4)} for n in BL}
    def ar(n, i, **k): a = list(A[n][i]); [a.__setitem__(j, str(v)) for j, v in k.items()] if 0 else None; return a
    FRONT = K(B((3, -11), (17, -4), neck=(1.5, -7), head=(-4.5, -8), flame='up'), tip=None, hn=(4.5, -.5), blade=26., long=17.)      # every blow standing ends with the blade in front, as he stands
    TM = [35, 35, 35, 35, 45, 50, 35, 35, 35, 40]
    seq = dict(
      strike=[(0, B(*l('strike', 2), neck=(4.5, -7), flame='lean')), (35, B((18.5, -12), (38, -5), neck=(6.5, -6), head=(-2.5, -8), flame='back')), (70, B(*l('strike', 3), neck=(8, -4.5), head=(-2, -8), flame='back')), (140, B(*l('strike', 5), neck=(7.5, -3.8), head=(-2, -8), flame='lean'), 'l'), (235, B((15, -5), (32, 0), neck=(6.5, -4.5), head=(-2, -8), flame='up'), 'l'), (305, B(*l('strike', 6), neck=(3.5, -6), head=(-3.5, -8), flame='up'), 's'), (380, B((3, -11), (17, -4), neck=(1.5, -7), head=(-4.5, -8), flame='up'), 's')],
      strike2=[(0, B(*l('strike2', 2), neck=(5.5, -6.5), head=(-3.5, -9), kind='U', flame='back')), (35, B((12, -30), (14, -49), neck=(4.5, -7.5), head=(-4.5, -9), kind='U', flame='tail')), (70, B(*l('strike2', 3), neck=(2.5, -8), head=(-5, -9), kind='U', flame='tail')), (105, B(*l('strike2', 4), neck=(1, -8), head=(-5, -9), kind='U', flame='back')), (140, B((-9, -24), (-25, -34), neck=(.5, -7.5), head=(-4, -8), flame='back')), (235, B(*l('strike2', 5), neck=(1, -7), head=(-4, -8), flame='up'), 'l'), (280, B((-7, -12), (-24, -10), neck=(2.5, -7), head=(-4, -8), flame='up', behind=1), 's'), (372, FRONT, 's')],
      strike3=[(0, B((15, -17), (36, -15), neck=(5, -7.5), head=(-3.5, -8), kind='D', flame='tall', hf=(12, -8))), (35, B((18, -11), (37, -3), neck=(8, -5), head=(-2, -8), kind='D', flame='tall', hf=(14, -3))), (70, B((18, -6), (36, 0), neck=(9, -2.5), head=(-1.5, -8), kind='D', flame='back', hf=(14, 2))), (140, B((17, -4), (35, 0), neck=(9, -1.5), head=(-1.5, -8), kind='D', flame='back', hf=(14, 4))), (330, B((16.5, -4), (34.5, 0), neck=(8.5, -2), head=(-1.5, -8), flame='lean', hf=(14, 4)), 'l'), (430, B((11, -7), (28, 0), neck=(5, -5), head=(-3, -8), flame='up'), 's'), (520, B((3, -11), (17, -4), neck=(1.5, -7), head=(-4.5, -8), flame='up'), 's')],
      up=[(0, B(*l('up', 2), neck=(2, -8), head=(-6, -9), kind='U', flame='tail')), (35, B((-7.5, -31), (-18, -47), neck=(1.5, -8.2), head=(-6, -9), kind='U', flame='tail')), (70, B(*l('up', 3), neck=(1, -8), head=(-6, -9), kind='U', flame='tail')), (105, B(*l('up', 4), neck=(.5, -7.5), head=(-5.5, -9), kind='U', flame='back')), (235, B(*l('up', 5), neck=(.5, -7), head=(-5, -9), kind='U', flame='lean'), 'l'), (280, B((-5, -9), (-22, -6), neck=(2, -7), head=(-4, -8), flame='up', behind=1), 's'), (372, FRONT, 's')],
      down=[(0, B(*l('down', 2), neck=(5, -6), head=(-2, -8), kind='D', air=1, flame='tall')), (35, B((-1, -9), (-9, 7), neck=(5, -6), head=(-2, -8), kind='D', air=1, flame='tall')), (70, B(*l('down', 3), neck=(5, -6), head=(-2, -8), kind='D', air=1, flame='tall')), (105, B(*l('down', 4), neck=(4.5, -6.2), head=(-2, -8), kind='D', air=1, flame='tall')), (235, B(*l('down', 5), neck=(4, -6.5), head=(-2.5, -8), kind='D', air=1, flame='tall'), 'l'), (310, B(*l('down', 6), air=1, neck=(4, -7), head=(-2.5, -8), flame='tall'), 's'), (380, B((-9, -17), (-26, -21), air=1, neck=(3.5, -7), head=(-3, -8), flame='tall'), 's')])
    arcs = {n: [A[n][2], [*A[n][2][:4], str(float(A[n][2][4]) * .68 + float(A[n][2][5]) * .32), dict(strike='22', strike2='-80', up='-122', down='113')[n], *A[n][2][6:]], A[n][3], A[n][4]] for n in BL}
    a = A['strike']; arcs['strike3'] = [['full', '7.5', '-16', '33', '-140', '14', '13', '0'], ['full', '7.5', '-16', '33', '-100', '22', '12', '0'], a[3], a[4]]
    for n, k in seq.items():
        tm = [35, 35, 35, 35, 60, 60, 70, 50, 45, 45, 50] if n == 'strike3' else TM
        for way, v, c in (('', (30, 0), 'idle'), ('_run', (RUN, 0), 'run')) if n != 'down' else (('', (80, 330), 'fall'),):
            # the cloak lives through the blow: thrown after the hand, then it swings out
            push = {'strike': (480, 40), 'strike2': (160, 120), 'strike3': (520, 200), 'up': (430, -120), 'down': (0, 200)}[n]; push = push if not way else (push[0] * .3, push[1] * .5)
            if way:                                         # on the run the blade goes back behind him, over his shoulder, and the run takes over
                q = K(running(3), hip=tuple(REF))
                if n in ('strike', 'strike3'):
                    t0 = 275 if n == 'strike' else 385; u = lambda h, g, nk, f='lean': K(k[3][1], tip=None, kind='L', hn=h, blade=g, neck=nk, head=(-2, -8), long=18., flame=f, hf=(-3, -1)); k = k[:5] + [(t0 - 35, k[4][1], 'l'), (t0, u((11, -3), -38., (6, -5.5)), 's'), (t0 + 38, u((5, -10), -100., (5.5, -6.5)), 's'), (t0 + 76, u((-3, -7), -160., (6, -7), 'back'), 's'), (t0 + 125, K(q, blade=q['blade'] - 360), 's')]
                    k = [x for i, x in enumerate(k) if i == 0 or x[0] > k[i - 1][0]]
                else: k = k[:-1] + [(k[-1][0], q, 's')]
            m = film(lambda ms: between(k, ms), tm, copy.deepcopy(C[c]), vel=lambda t: (v[0] + push[0] * np.exp(-((t - .04) / .07) ** 2), v[1] + push[1] * np.exp(-((t - .04) / .07) ** 2)), fl=50)
            m.arcs = arcs[n]; m.upper = True; M[n + way] = m

# ---------- everything else
def rest_of(M, C):
    # standing for long: once in a while the head snaps round like a crow's, holds, and snaps back
    idle = M['idle'].poses; n = [90] * 3 + [260, 50, 420, 50, 90, 90]; kd = ['L', 'L', 'U', 'U', 'f', '-L', 'f', 'L', 'L']      # f: the front with slanted sockets, only here (Nour)
    def snap(ms):
        i = int(np.searchsorted(np.cumsum(n), ms, 'right')); i = min(i, 8); p = K(STAND); k = kd[i]; p['kind'] = k; p['head'] = p['head'] + {'U': (-.5, -1), '-L': (-3, 0), 'f': (1, 0), 'L': (0, 0)}[k]; return p
    M['idle_look'] = film(snap, n, copy.deepcopy(C['idle']), vel=lambda t: (52 + 16 * np.sin(t / 1.08 * 2 * np.pi), 0), flut=3, freq=1 / 1.08, fl=90)
    # hurt: thrown back off his feet, the cloak flies past him, then he catches himself
    a = K(hip=(0, -12.5), neck=(-6, -8), head=(-6, -11), kind='B', near=(9, -3, -45), far=(5, -5, -50), hn=(6.5, -8.5), hf=(-10, -9), blade=-62., flame='past', air=1, keep=1, long=19.); b = K(a, hip=(-1, -11), neck=(-7, -6.5), blade=-28., hn=(7, -6.5), hf=(-11, -4)); c = K(hip=(-2, -7), neck=(1, -7), head=(-4, -7), kind='D', near=(6, .5, 0), far=(-6, .5, 45), hn=(-6, 1), hf=(8, -2), blade=170., behind=1, flame='lean')
    M['hurt'] = film(lambda ms: between([(0, a), (90, b, 'o'), (150, K(b, hip=(-1.3, -9.8), neck=(-5, -6.8), near=(8, -1, -25), far=(0, -2, -5), hn=(5, -3), hf=(-7, -1), blade=10., head=(-5, -9), kind='U', flame='back'), 'l'), (205, K(c, hip=(-1.8, -7.6), neck=(-1.5, -7), head=(-4, -8), kind='L', near=(7, .5, 0), far=(-4, .5, 30), hn=(1, 1), hf=(3, -1), blade=24., behind=0), 's'), (255, K(c, kind='L', head=(-4, -8), blade=26., behind=0, hn=(4, 1), hf=(7, 0)), 's'), (320, K(hip=(-2.5, -9)), 's'), (350, STAND, 's')], ms), [35, 40, 40, 40, 40, 40, 40, 40, 40], copy.deepcopy(C['idle']), vel=lambda t: (-190 * np.exp(-t / .09) + 60 * (t > .2), -40 * np.exp(-t / .1)), front=lambda t: 14 * np.exp(-t / .1), inertia=0)
    # on a wall: drawn with the wall behind him and then mirrored, as the game wants it (wall on the right, he looks away from it)
    w = K(hip=(-2, -11.5), neck=(3.5, -7.5), head=(-3.5, -8), near=(-5.5, 1, 62), far=(-7.5, -5.5, 80), hn=(6.5, 1), hf=(-6, -10), blade=52., long=18., flame='tall', air=1, wall=1, mirror=1)
    M['wall'] = film(lambda ms: K(w, hip=(-2, -11.5 + .3 * np.sin(ms / 280 * 2 * np.pi))), [70] * 4, rest(w, (0, 160), .6), vel=lambda t: (0, 160), loops=3, loop=True, freq=1 / .28, fl=70, flut=1.2, front=lambda t: 0)
    o = K(hip=(0, -10), neck=(7, -5.5), head=(-1.5, -8), near=(-9.5, -2.5, 80), far=(-10, -6.5, 95), hn=(-6, 2), hf=(9, -3), blade=160., long=19., behind=1, air=1, flame='back')
    M['wall_jump'] = film(lambda ms: between([(0, K(o, hip=(-3, -9), neck=(4.5, -6), near=(-7.5, -2, 60), far=(-7.5, -6.5, 80))), (30, o), (90, M['air'].poses[1], 's')], ms), [25, 30, 35], copy.deepcopy(C['fall']), vel=lambda t: (240, -320))
    # wings
    g = M['air'].poses[5]; g = K(g, near=(3.5, -2, 40), far=(-5, -1.5, 72)); wf = lambda ms: 1.6 * np.sin(ms / 420 * 2 * np.pi)
    M['glide_open'] = film(lambda ms: K(g, wings=wings(2., min(1, .38 + ms / 90 * .6))), [30, 30], copy.deepcopy(C['air']), vel=lambda t: (RUN * .7, 120))
    M['glide'] = film(lambda ms: K(g, wings=wings(wf(ms)), hip=(-1, -11 + .35 * np.sin(ms / 420 * 2 * np.pi))), [70] * 6, copy.deepcopy(C['air']), vel=lambda t: (RUN * .7, 60), loops=2, loop=True, freq=1 / .42, fl=70)
    # kneeling to heal: down, the head sinks, the light in his chest grows, head up
    k0 = K(hip=(-1.5, -8), neck=(2.5, -6.5), head=(-4, -8), near=(5, .5, 0), far=(-6, .5, 55), hn=(11, -4), hf=(9, -2), blade=90., long=10.8, flame='up'); k1 = K(k0, hip=(-1.5, -6), neck=(3, -6), head=(-3.5, -8), kind='D', hn=(11, -6), flame=('small', 0)); k2 = K(k1, neck=(2.5, -6.8), kind='L', core=1, flame='up'); k3 = K(k1, neck=(1, -7.5), head=(-5, -9), kind='O', core=1, flame='tall')
    M['kneel'] = film(lambda ms: between([(0, k0), (70, k1), (200, K(k1, neck=(3, -5.6)), 'l'), (360, k1, 'l'), (361, k2), (480, K(k2, neck=(2, -7)), 's'), (481, k3), (660, K(k3, neck=(.6, -7.8)))], ms), [40, 50, 60, 70, 70, 70, 60, 60, 60, 60, 60], copy.deepcopy(C['idle']))
    # death: thrown, on his knees, sinks. Lying down he is the hand-made picture, the flame last
    d0 = K(a, hip=(0, -11), neck=(-5, -8), near=(6, .5, -10), far=(-2, .5, 0), air=0, blade=-30.); d1 = K(hip=(-2, -6), neck=(-1, -8), head=(-5, -9), kind='U', near=(4, .5, 30), far=(-6, .5, 55), hn=(4, 3), hf=(2, 3), blade=None, flame='lean', lost=1); d2 = K(d1, hip=(-2, -5), neck=(2, -6.5), head=(-4, -7), kind='D', flame=('small', 0), hn=(4, 3)); d3 = K(d2, hip=(-3, -4.5), neck=(7, -3.5), head=(-2, -7), kind='D', hn=(10, 2))
    M['dead'] = film(lambda ms: between([(0, K(d0, keep=0)), (90, K(d0, neck=(-4.5, -7.5))), (91, K(d1, hip=(-1, -8), neck=(-3, -8))), (170, d1, 'i'), (220, K(d1, neck=(-.5, -7.6))), (221, K(d1, neck=(0, -7.5), kind='L', head=(-4.5, -8), flame=('small', 0))), (300, d2, 's'), (480, K(d2, neck=(2.5, -6)), 'l'), (560, d3, 'i')], ms), [45, 45, 40, 40, 50, 50, 60, 90, 90, 45, 45], copy.deepcopy(C['idle']), front=lambda t: 3)
    T = H.read()['dead']; M['dead'].table = [(T[i], T[i]['ms']) for i in (4, 5, 6)]; M['dead'].times += [t for _, t in M['dead'].table]

# ---------- the legs alone
LEGS = {}
def legs(M):
    L = {'run': [running(i) for i in range(16)], 'idle': [STAND], 'air': M['air'].poses, 'run_start': M['run_start'].poses, 'run_stop': [K(p, hip=(REF[0], min(p['hip'][1], -9.5))) for p in M['run_stop'].poses], 'land_soft': [K(p, hip=(REF[0], min(p['hip'][1], -9.5))) for p in M['land_soft'].poses]}      # under a blow the hip stays where the blow wants it, so the arc does not leave its box
    a = K(hip=tuple(REF), near=(13, -1, -10), far=(-7, .5, 25)); b = K(hip=tuple(REF), near=(15, .5, 0), far=(-10, .5, 30)); c = K(hip=(-.5, -9), near=(15, .5, 0), far=(-10, .5, 35))
    L['lunge'] = [a, b, b, b, b, b, between([(0, b), (1, STAND, 'l')], .35), between([(0, b), (1, STAND, 'l')], .7), STAND, STAND]
    d = K(hip=tuple(REF), near=(16, .5, 0), far=(-12, .5, 42)); L['lunge3'] = [a, b, d, d, d, d, d, b, between([(0, b), (1, STAND, 'l')], .5), STAND, STAND]
    return L

# ---------- putting out
def whole(m, i, hot=0, legs=None, wear='sword'):           # the picture as it is seen: legs, over them the upper body, over that the arc
    if i >= len(m.pics): k = {'fists': 'dead-cinder-fists', 'spear': 'dead-lumen-spear'}.get(wear); rig.COLD = True; g = H.draw(tier(H.carried(H.read())[k][i - len(m.pics) + 4] if k else m.table[i - len(m.pics)][0], hot), lit(hot)); rig.COLD = False; return g
    if i in getattr(m, 'hand', {}): return byhand(m.hand[i], hot, wear, 'dash' if m.hand[i]['flame'][0] in ('dart', 'back') else 'idle')
    P, x, p = m.pics[i]; rig.COLD = hasattr(m, 'table') and i > 5; U, L = draw(P, x, hot, wear, parts=True); rig.COLD = False      # dying, the steel goes out before he does
    if not getattr(m, 'upper', 0): return lay(L, U, -OX, -OY)
    return U
STRETCH = {'cinder-fists': (.9, .6), 'moonless-katana': (1.15, .8), 'moonless-katana-drawn': (1.15 * 1.35, .8)}      # along the blow, across it: the numbers of small_hero.armed()
SPEARTIP = {'s': (7.5, -16, 33, -62, 48), 'u': (0, -20, 32, -148, -42), 'd': (3, -19, 32, 35, 145)}; WEAR = {'': 'sword', 'cinder-fists': 'fists', 'lumen-spear': 'spear', 'moonless-katana': 'katana', 'moonless-katana-drawn': 'katana'}
def fire(g, hot, cx, cy, sx=1, sy=1, kind='full', a0=0., a1=1., low=None):                   # the same dots, other colours. Burning: gold inside, orange rim, red where it is going out. Cracked: pale as ever, only the edge that cuts glows
    if not hot: return g
    on = g != '.'; qx, qy = (XX - cx) / sx, (YY - cy) * 1.1 / sy; r = np.maximum(np.hypot(qx, qy), 1); ux, uy = qx / r, qy / r
    def far(k): return on & ~nd.map_coordinates(on.astype(float), [YY + OY - .5 + uy * k, XX + OX - .5 + ux * k], order=0, cval=0).astype(bool)
    rim = far(1.3); z = g.copy()
    if hot == 2: z[far(2.5)] = 'o'; z[far(3.5) & ~far(2.5) & (g == 'W')] = 'y'; return z
    if kind != 'full':                                      # it goes out in embers, along the line where the edge went, the last of them thrown a little outwards. The hit is long over
        z[:] = '.'; P = np.argwhere(on); x, y = XX[P[:, 0], P[:, 1]], YY[P[:, 0], P[:, 1]]; mid = np.radians((a0 + a1) / 2); t = (np.arctan2((y - cy) / sy, (x - cx) / sx) - mid + np.pi) % (2 * np.pi); o = np.argsort(t if a1 > a0 else -t); n = len(o)
        for k, (u, w, out) in enumerate(((.10, .8, 0), (.30, 1.1, .6), (.48, 1.5, 0), (.66, 1.5, 1.2), (.82, 2.1, 0), (.96, 1.6, .8)) if kind == 'thin' else ((.16, .6, 1.5), (.42, .8, 3), (.64, 1.2, 1.5), (.84, .8, 4), (.95, 1.2, 2.5))):
            i = o[int(u * (n - 1))]; ex, ey = x[i], y[i]; R = np.hypot(ex - cx, ey - cy); ex += (ex - cx) / R * out; ey += (ey - cy) / R * out; tx, ty = -(ey - cy) / R, (ex - cx) / R; al = (XX - ex) * tx + (YY - ey) * ty; ac = (XX - ex) * ty - (YY - ey) * tx; q = np.hypot(al / 1.7, ac)
            z[q < w] = 'r' if w < 1 and kind != 'thin' else 'o'; c = q < w - .75; z[c] = 'W' if kind == 'thin' and w > 1.4 else 'y'
            if not (z[(q < 1.5)] != '.').any(): z[int(np.floor(ey)) + OY, int(np.floor(ex)) + OX] = 'o'
        if low is not None: z[int(low) + OY + 1:] = '.'
        return z
    dist = lambda way: np.min([np.where(nd.map_coordinates(on.astype(float), [YY + OY - .5 + uy * k * way, XX + OX - .5 + ux * k * way], order=0, cval=0) > 0, 99, k) for k in range(1, 14)], 0)
    a, b = dist(1), dist(-1); T = a + b - 1                  # from outside: a dark red rim (it holds on pale sand, where orange has the same grey), orange, two or three dots as bright as bone, gold, and orange again to the hollow side
    z[on] = 'o'; z[on & (T > 2) & (a >= 2) & (a <= 3)] = 'W'; z[on & (T == 2) & (a == 2)] = 'y'; z[on & (T > 5)] = 'o'; z[on & (T > 5) & (a >= 3) & (a <= 5)] = 'W'; z[on & (T > 6) & (a == 6)] = 'y'; z[on & (T > 3) & (b == 1)] = 'r'; z[on & (a == 1) & (T > 2)] = 'r'; return z
def arcpic(a, name, weapon, hot):                           # the same arc as today, for every weapon
    up = name.startswith(('up', 'down')); a = [a[0], *map(str, a[1:])]
    if not weapon: a[3] = str(float(a[3]) * (1.22 if hot == 1 else 1)); return fire(arc(*a), hot, float(a[1]), float(a[2]), kind=a[0], a0=float(a[4]), a1=float(a[5]), low=float(a[-1]))
    if weapon == 'lumen-spear': a = [a[0], *map(str, SPEARTIP[name[0]]), *a[6:]]; along, across = 1.6, .55
    elif weapon == 'cinder-fists': along, across = .9, .6
    else: across, along = .8, STRETCH[weapon][0]
    if weapon == 'cinder-fists': sx, sy = (along, across) if up else (across, along)
    else: sx, sy = (across, along) if up else (along, across)
    q = 1.22 if hot == 1 else 1; sx *= q; sy *= q; g = arc(*a); jj = np.floor((YY - H.MIDDLE) / sy + H.MIDDLE + OY).astype(int); ii = np.floor(XX / sx + OX).astype(int); ok = (jj >= 0) & (jj < HH) & (ii >= 0) & (ii < W); z = new(); z[ok] = g[jj[ok], ii[ok]]; z[int(float(a[-1])) + OY + 1:] = '.'; return fire(z, hot, float(a[1]) * sx, (float(a[2]) - H.MIDDLE) * sy + H.MIDDLE, sx, sy, a[0], float(a[4]), float(a[5]), float(a[-1]))
PUSH = [(0, 42), (1, 44), (4, 40), (9, 36), (12, 34), (14, 34), (16, 34), (18, 34), (19, 34), (20, 34), (20, 34)]
def upper(m, i, hot=0, weapon='', name='strike'):           # body, arms, cloak, head and arc of a blow; the legs are not in it
    P, x, p = m.pics[i]; P = dict(P); wear = WEAR[weapon]
    if P['tip'] is not None or wear == 'spear' and i >= 6:
        h = P['hn']; d = P['tip'] + .5 - h if P['tip'] is not None else None
        if wear == 'katana': P['tip'] = h + d * (1.15 if weapon[-5:] != 'drawn' else 1.3) - .5
        if wear == 'spear':
            k = 's' if name.startswith('strike') else name[0]; hand, way = {'s': ((17, -14), (1, .04)), 'u': ((-5, -33), (.12, -1)), 'd': ((2, -9), (-.05, 1))}[k]; q = PUSH[min(i, 10)]; far = 44 if k == 's' else 36
            if i < 6: P['hn'] = V(*hand) + .5; P['head'] = (P['head'][0], P['head'][1], P['head'][2])
            b0, b1 = 14 + q[0], max(20, far - q[0])
            if i >= 6:                                      # back from the thrust: the head stays ahead and above, and goes round to where he carries it, upright when he stands, forward when he runs or falls
                n = len(m.pics) - 1; u = min(1, (i - 5) / (n - 5)); u = u * u * (3 - 2 * u); a0 = np.degrees(np.arctan2(way[1], way[0])); stand = not name.endswith('_run') and k != 'd'; an = a0 + ((-86.5 if stand else -12) - a0) * u; way = tuple(rot((1, 0), an))
                h1 = V(4.5, -.5) + P['hip'] if stand else h; P['hn'] = h = ((V(*hand) + .5) if k != 's' else h) * (1 - u) + h1 * u; b0, b1 = (b0 + (-h[1] - .5 - b0) * u, b1 + (46 + h[1] - b1) * u) if stand else (b0 + (20 - b0) * u, b1 + (34 - b1) * u); P['behind'] = 0
            P['thrust'] = (tuple(P['hn']), way, b0, b1); P['blade'] = None; P['tip'] = None
    if wear == 'fists': P['tip'] = None; P['blade'] = None
    if wear == 'katana' and P['tip'] is not None and i >= len(m.pics) - 2: P['tip'] = None; P['blade'] = 26.      # back into the sheath
    U, _ = draw(P, x, hot, wear, parts=True); g = new()
    if i < len(m.arcs): g = arcpic(m.arcs[i], name, weapon, hot)
    if hot == 1 and i < len(m.arcs) and m.arcs[i][0] == 'full':      # his own flame stays the brightest thing: where it lies on the burning arc a dark line is left round it
        f = np.isin(U, list('royW')) & (YY < P['neck'][1] + 1); lab, n = nd.label(f, np.ones((3, 3)))
        if n: z = np.bincount(lab.ravel()); z[0] = 0; g[nd.binary_dilation(lab == z.argmax()) & (g != '.')] = 'H'
    return lay(g, U, -OX, -OY)
def legpic(p): P = full(p); return draw(P, rest_x(P), 0, parts=True)[1]
def rest_x(P): return Cloak(P).x
def hipoff(p): h = np.floor(p['hip']) - np.floor(REF); return int(h[0]), int(h[1])
def shift(g, dx, dy): z = new(); ys, xs = np.nonzero(g != '.'); z[ys + dy, xs + dx] = g[ys, xs]; return z
def joined(up, lp): return lay(legpic(lp), shift(up, *hipoff(lp)), -OX, -OY)

def look(names, M, k=5, path='/tmp/t/look.png', black=False, wear='sword', weapon=''):
    Ls = legs(M); rows = []
    for n in names:
        if n[:2] == 'l:':                                   # l:strike:run:3  a blow over legs: which, from which phase
            _, b, lg, st = n.split(':'); m = M[b]; G = []; T = 0
            for i in range(len(m.pics)):
                lp = Ls[lg]; q = (int(st) + int(T / 23)) % 16 if lg == 'run' else min(i, len(lp) - 1) if lg.startswith('lunge') else int(st); G.append(joined(upper(m, i, 0, weapon, b), lp[q])); T += m.times[i]
        elif getattr(M[n], 'upper', 0): G = [upper(M[n], i, 0, weapon, n) for i in range(len(M[n].pics))]
        else: G = [whole(M[n], i, wear=wear) for i in range(len(M[n].times))]
        rows.append((n, G))
    W1 = 1900; lines = []                                   # tight pictures one after the other, each on its floor line
    for n, G in rows:
        for i, g in enumerate(G):
            ys, xs = np.nonzero(g != '.'); a, b = xs.min() - 2, xs.max() + 3
            if i == 0 or X + (b - a) * k > W1: lines.append([]); X = 0
            lines[-1].append((n if i == 0 else str(i), g, a, b, X)); X += (b - a) * k + 4
    hs = [(max(1, max(OY + 3 - 0 - np.nonzero(g != '.')[0].min() for _, g, *_ in L)), max(3, max(np.nonzero(g != '.')[0].max() - OY + 2 for _, g, *_ in L))) for L in lines]
    im = Image.new('RGB', (W1, sum((u + d) * k + 4 for u, d in hs)), (82, 77, 98)); d = ImageDraw.Draw(im); Y = 0
    for L, (u, dn) in zip(lines, hs):
        d.line((0, Y + (u + 1) * k, W1, Y + (u + 1) * k), fill=(150, 140, 150))
        for n, g, a, b, X in L:
            g = np.where(g != '.', 'k', '.') if black else g; q = rgba(g[OY - u:OY + dn, a:b], 'Hero').resize(((b - a) * k, (u + dn) * k), 0); im.paste(q, (X, Y), q); d.text((X + 2, Y + 1), n, fill=(255, 255, 255))
        Y += (u + dn) * k + 4; d.line((0, Y - 2, W1, Y - 2), fill=(40, 37, 50))
    im.save(path); print(im.size); return rows
# ---------- dust. Four greys of the floor, puffs that burst out fast, slow down, and get eaten from below
DUST = dict(k='3c3850', d='585168', m='7f7688', l='a89fa8')
def dust():
    def puffs(seed, n, T, where, vx, vy, size, up=34, grow=1.):
        r = np.random.default_rng(seed); B = []
        for i in range(n): u = r.random(3); B.append((where[0] + (where[1] - where[0]) * u[0], vx[0] + (vx[1] - vx[0]) * (i + .5) / n, vy[0] + (vy[1] - vy[0]) * u[1], size[0] + (size[1] - size[0]) * u[2]))
        out = []
        for q in range(len(T)):
            t = (sum(T[:q]) + 12) / 1000; a = q / (len(T) - 1); k = (1 - np.exp(-t * 9)) / 9; g = new()
            for c, rr, off in (('d', 1, (0, 0)), ('m', .72, (-.5, -.7)), ('l', .36, (-.8, -1.2))):
                if c == 'l' and a > .45 or c == 'm' and a > .85: continue
                for x, v, w, s in B:
                    R = s * (min(1, .55 + 3 * a) if a < .3 else 1.15 - .72 * (a - .3) / .7) * rr * grow; X, Yy = x + v * k, -1.2 - R * .5 / rr + w * k - up * t * .25
                    if R > .55: g[(np.hypot(XX - X - off[0], YY - Yy - off[1]) < R) & (YY < 1)] = c
            out.append(g)
        return [(g, t) for g, t in zip(out, T) if (g != '.').any()]
    T = [30, 35, 40, 45, 50, 55]; M = {}
    M['dust_start'] = puffs(1, 5, T, (-4, 0), (-190, -50), (-40, -8), (1.6, 3.2)); M['dust_stop'] = puffs(2, 7, T, (6, 13), (40, 230), (-46, -8), (1.5, 3.3))
    M['dust_turn'] = puffs(3, 8, T, (-14, -6), (-260, -30), (-70, -10), (1.8, 3.8)); M['dust_takeoff'] = puffs(4, 8, T, (-4, 4), (-170, 170), (-30, -5), (1.5, 3.))
    M['dust_land'] = puffs(5, 8, T, (-5, 5), (-210, 210), (-26, -5), (1.6, 3.2)); M['dust_land_hard'] = puffs(6, 12, [35, 40, 45, 50, 60, 70], (-7, 7), (-330, 330), (-60, -6), (2.2, 4.6)); M['dust_dash'] = puffs(7, 7, T, (-12, -2), (-300, -40), (-30, 0), (1.4, 3.2))
    M['dust_step'] = puffs(8, 2, [35, 40, 45, 50], (-3, 0), (-70, -20), (-16, -6), (1.1, 1.9)); return M

# ---------- into the game: exactly what small_hero.sheet() writes, only the sheet is twice as wide
def cut(g): ys, xs = np.nonzero(g != '.'); return g[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min() - OX), int(ys.min() - OY)
def paint(g, pal=None):
    if pal is None: return rgba(g, 'Hero')
    a = np.zeros((*g.shape, 4), 'u1')
    for k, v in pal.items(): a[g == k] = [int(v[i:i + 2], 16) for i in (0, 2, 4)] + [255]
    return Image.fromarray(a)
def sheet(name, mv, BW=2048, pal=None):
    x = y = rh = 0; put = []
    for n, v in mv.items():
        for i, (g, ms) in enumerate(v):
            c, dx, dy = cut(g); h, w = c.shape
            if x + w > BW: x, y, rh = 0, y + rh + 1, 0
            put.append((f'{n}_{i}', c, x, y, w, h, dx, dy, ms)); x += w + 1; rh = max(rh, h)
    im = Image.new('RGBA', (BW, y + rh)); items = []; UP = 19
    for n, c, x, y, w, h, dx, dy, ms in put: im.paste(paint(c, pal), (x, y)); items.append(dict(name=n, x=x, y=y, w=w, h=h, px=-dx / w, py=(dy + h + UP) / h, dx=dx, dy=dy, ms=ms))
    im.save(os.path.join(OUTD, name + '.png'), optimize=True); json.dump(dict(w=im.width, h=im.height, items=items), open(os.path.join(OUTD, name + '.json'), 'w')); print(name, im.size, len(items), 'pictures')
    return [' '.join([name, n] + [str(ms) for _, ms in v]) for n, v in mv.items()]
ALL = None
def job(a):
    kind, n, i, hot, v = a; m = ALL[n]; return upper(m, i, hot, v, n) if kind else whole(m, i, hot, wear=WEAR[v])
WEAPONS = ('', 'cinder-fists', 'lumen-spear', 'moonless-katana')
def everything(M, hot=0, weapons=WEAPONS):
    global ALL
    ALL = M; J = []; K2 = []
    for w in weapons:
        for n, m in M.items():
            u = int(getattr(m, 'upper', 0))
            for v in ((w, w + '-drawn') if w == 'moonless-katana' and n.startswith('strike') else (w,)):
                for i, t in enumerate(m.times): J.append((u, n, i, hot, v)); K2.append((n + ('-' + v if v else ''), t))
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p: R = p.map(job, J, 8)
    out = {}
    for (n, t), g in zip(K2, R): out.setdefault(n, []).append((g, t))
    for n, L in legs(M).items(): out['legs_' + n] = [(legpic(p), 50) for p in L]
    return out
def places(M):                                               # where the root of his flame and the light in his chest are in every picture (sword), from his foot point, x right, y DOWN: the small fires of tier_fx.py hang on them
    out = {}
    for n, m in M.items():
        L = out[n] = []
        for i in range(len(m.times)):
            h = getattr(m, 'hand', {}).get(i) if i < len(m.pics) else m.table[i - len(m.pics)][0]
            if h is not None:
                if 'skull' not in h: L.append(None); continue
                k, sx, sy = h['skull'][0], int(h['skull'][1]), int(h['skull'][2]); t, cx, cy = SK[k[-1]]; c = (int(h['core'][1]), int(h['core'][2])) if 'core' in h else (sx, sy + 12)
            else:
                P = m.pics[i][0]; o = np.floor(P['hip']) + .5 - P['hip']; hip = P['hip'] + o; neck = np.floor(P['neck'] + o) + .5; k, hx, hy = P['head']; t, cx, cy = SK[k[-1]]; sx, sy = int(np.floor(neck[0] + hx)), int(np.floor(neck[1] + hy)) + (k[-1] in 'LFQf' and hy <= -7.9); u = (neck - hip) / np.hypot(*(neck - hip)); c = tuple(int(v) for v in np.floor(hip + (neck - hip) * .52 - V(u[1], -u[0]) * 2.0))
            x = sx + (t.shape[1] - 1 - cx if k[0] == '-' else cx); L.append([int(v) for v in (-1 - x if getattr(m, 'pics', None) and i < len(m.pics) and h is None and P.get('mirror') else x, sy + cy, *((-1 - c[0], c[1]) if h is None and P.get('mirror') else c))])
    return out
SHEETS = dict(Hero=0, HeroHot=1, HeroWarm=2)
def put_out(M, parts=('HeroDust', 'Hero', 'HeroHot', 'HeroWarm', 'fx', 'rest'), quick=False):      # quick: the sword alone, to look at while working. The parts can run side by side; 'rest' comes last
    os.makedirs(OUTD, exist_ok=True)
    if 'HeroDust' in parts: sheet('HeroDust', dust(), 512, DUST)
    for n, hot in SHEETS.items():
        if n in parts: sheet(n, everything(M, hot, ('',) if quick else WEAPONS))
    if 'fx' in parts: import tier_fx; tier_fx.out()
    if 'rest' not in parts: return
    T = []
    for n in ('HeroDust', *SHEETS, 'HitHot', 'HitWarm', 'HeroFire'):
        mv = {}; [mv.setdefault(q['name'].rsplit('_', 1)[0], []).append(str(q['ms'])) for q in json.load(open(os.path.join(OUTD, n + '.json')))['items']]; T += [' '.join([n, m] + v) for m, v in mv.items()]
    i = next(i for i, l in enumerate(T) if l.startswith('HeroWarm')); T = T[:i] + ['HitDouble hit 45 50 60 70'] + T[i:]; open(os.path.join(OUTD, 'Times.txt'), 'w', newline='\n').write('\n'.join(T) + '\n')
    json.dump(dict(about='[flame root x, y, chest light x, y] of every picture, dots from his foot point, x right (he looks right), y DOWN. null: no head to hang a flame on. Blows: add hip[i] of layers.json, as for the upper body. Every weapon and every one of the three sheets has the same.', moves=places(M)), open(os.path.join(OUTD, 'places.json'), 'w'))
    L = {n: [list(hipoff(p)) for p in v] for n, v in legs(M).items()}
    json.dump(dict(about='hip[i]: whole dots (x right, y DOWN, he looks right) by which the upper body of a blow is moved when it stands on legs_<name>_<i>. Divide by 16 for units; x changes its sign with flipX, and y up in Unity is minus this y. The arc is in the picture of the blow.',
        dotsPerUnit=16, strideDots=STRIDE, runPictures=16, hitPicture=0, upper=[n for n, m in M.items() if getattr(m, 'upper', 0)], legs={'legs_' + n: dict(hip=v) for n, v in L.items()}, airLowerEnd=RISE, legsUnderStandingBlow=dict(strike='legs_lunge', strike2='legs_lunge', strike3='legs_lunge3', up='legs_lunge', down='legs_air'), startIntoRun=dict(tail=4, runPictureAfter=2), turnIntoRun=dict(tail=4, runPictureAfter=4), dashIntoRun=dict(tail=0, runPictureAfter=15)), open(os.path.join(OUTD, 'layers.json'), 'w'), indent=1)
if __name__ == '__main__':
    weapon = next((a[7:] for a in sys.argv if a[:7] == 'weapon='), ''); sys.argv = [a for a in sys.argv if a[:7] != 'weapon=']; M, C = build(); wear = next((a[5:] for a in sys.argv if a[:5] == 'wear='), 'sword'); black = 'black' in sys.argv; sys.argv = [a for a in sys.argv if a[:5] != 'wear=' and a != 'black']
    if len(sys.argv) > 2 and sys.argv[1] == 'look': look(sys.argv[2:], M, wear=wear if not weapon else WEAR[weapon], black=black, weapon=weapon)
    else: q = [a[5:] for a in sys.argv if a[:5] == 'part=']; put_out(M, *([q] if q else []), quick='quick' in sys.argv)
