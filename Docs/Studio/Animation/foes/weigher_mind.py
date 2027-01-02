# The Weigher after round 7: 05_minds.md (b2). The eye in the shadow, sign and answer one after the other, the net that throws at once. Runs on preview_weigher.py, whose fight, steps and blows it keeps.
#   python3 weigher_mind.py test NAME [N] [SEED]  (NAME: still turn blind_cross blind_left blind_right mix good middling net) | film OUT.mp4 i/n | strip T0 T1 STEP OUT.png [zoom] | events      NOT Unity
import sys, os, json, random, subprocess; sys.dont_write_bytecode = True; F_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(F_), F_]
import numpy as np; import preview_weigher as P; import weigher_eye as E; from PIL import Image, ImageDraw
DT = P.DT; Pans = P.Pans; GONE = {1: .70, 2: .53, 3: .51}; STILL = {1: .62, 2: .50, 3: .50}; LEAD = 3.2; LEAVES = .30; SLIDE = .12; FOOLED = 2.0; LIFE = 150.; DECIDE = .30; WIDE = 'narrow' not in sys.argv; RUNS = 'runs' in sys.argv;      # until then she does not know his side: the pupil looks up at him and turns as the shadow leaves
P.SWEEP = (0., 5.5, .1, 1.7); EY = {k: v for k, v in E.pictures()[1].items()}; EP = {k: Image.fromarray(v) for k, v in E.pictures()[0].items()}
def look(clip, t):                                          # the picture of the eye t seconds into its clip
    for n, ms in EY[clip]:
        if ms == 0 or t * 1000 < ms - .5: return n
        t -= ms / 1000
    return EY[clip][-1][0]
class She(P.She):
    def fight(s, lists): s.taught = False; s.others = 0; s.need = 1; s.eye = None; yield from super().fight(lists)
    def has_room(s): c = Pans.C[s.sc.sideof(s.h.x)]; return s.h.x - LEAD >= c - 4.3 if s.habit == 'left' else s.h.x + LEAD <= c + 4.3
    def choose(s, k):
        if not s.taught: return 'A'
        if s.told: return 'A'                # two clangs: the very next one
        if s.others >= s.need: return 'A'
        s.others += 1; T = ('B', 'B', 'B') if s.part == 1 else ('C', 'B2', 'A2') if s.part == 2 else ('C3', 'B3', 'B3'); here = s.sc.sideof(s.h.x) == s.side; i = 2 if not here else 0 if abs(s.h.x - s.x) <= 4.5 else 1
        while s.part > 1 and T[i] == s.before: i = (i + 1) % 3
        s.before = T[i]; return T[i]
    before = ''
    def string(s, n):
        if n != 'A': yield from super().string(n); return
        s.note = 'A'; s.t0 = s.t; s.nth = 0; s.crossed = False; q = .5 * P.W(s.part)
        first = not s.taught; s.taught = True; s.say_('string A' + (' teaches' if first else '')); yield from s.fall(True, q, not first)
        if first: s.others = 0; s.need = 1
        if s.won == 'no' and s.part == 3: yield from s.quick(.22); s.won = ''; yield from s.fall(False, .25)
        yield from s.pit(2.8 if s.crossed else FOOLED if s.won == 'yes' else .9); s.say_('string over')
    def fall(s, first=True, squat=.5, counted=False):
        on = s.sc.sideof(s.h.x); tg = on; ans = ''; s.won = ''; s.asked = ''; plan_ans = counted and s.told
        if plan_ans: ans = s.habit; tg = 1 - on if ans == 'cross' else on
        if ans: s.fplan = (s.plans[1] or ['still']).pop(0)
        elif counted: s.fplan = (s.plans[0] or ['left']).pop(0)
        else: s.fplan = s.lone if hasattr(s, 'lone') else 'aside'
        far = tg != s.side; w = (1 if tg > s.side else -1) if far else s.look() if on == s.side else (-1 if s.side == 0 else 1) * (1 if abs(s.x - Pans.C[s.side]) < 2 or (s.x < Pans.C[s.side]) == (s.side == 1) else -1)
        turn = w != s.face; s.face = w; s.goal = tg; n = ('squat_' if first else 'squat_short_') + ('far' if far else 'near') + ('_turn' if turn else ''); s.say_(n); s.play(n, squat); yield from s.wait(squat)
        s.say_('leave'); s.stands = False; s.air = y0 = s.sc.top(s.side); s.sc.side = -1; s.sc.w = 0; s.play('leave'); gone = GONE[s.part] if first else .52; s.side = tg; t = 0.; total = .42 + gone; lie = STILL[s.part] - .17; s.tland = s.t + total + .17; c = Pans.C[tg]; s.t_leave = s.t; s.asked = ans; s.eyed = bool(ans)
        def side():                                          # -> which way, what she expects. No room on his side: he can only run the other way, so that is where she looks
            if not ans: return 0, ''
            if ans == 'cross': return (1 if tg > on else -1), 'cross'
            k = -1 if (ans == 'left') == s.has_room() else 1; return k, 'left' if k < 0 else 'right'
        d, exp = side(); sides = [d]; far_ = 'far_' if ans == 'cross' else ''
        if ans: s.say_('ANSWER ' + ans); s.say_('eye opens', s.h.x)
        def aim():
            hx = s.h.x
            if ans and t >= LEAVES:
                if ans == 'cross': return s.inside(hx) if s.sc.sideof(hx) == tg else c
                if s.sc.sideof(hx) == tg: return s.inside(hx + LEAD * d)
            if ans == 'cross': o = Pans.C[on]; return float(np.clip(hx, o - 4.3, o + 4.3))      # until then it lies on HIS pan
            return s.inside(hx) if s.sc.sideof(hx) == tg else c
        x = aim(); s.say_('shadow', x); left = False; x0 = x;
        while t < total - 1e-4:
            if t < .42: s.air = y0 + 22 * (t / .42) ** 1.35; s.ghost()
            else: s.seen = False
            lies = total - t <= lie; pan = on if ans == 'cross' and t < LEAVES else tg; lift = 0.
            if ans and t < DECIDE + 1e-4 and not left: d, exp = side(); t >= .15 and d != sides[-1] and sides.append(d)
            way = {-1: 'left', 0: '', 1: 'right'}[d]
            if ans and t >= LEAVES - 1e-4 and not left: left = True; x0 = x; s.say_('clang: the shadow leaves him', aim())
            if ans and LEAVES <= t < LEAVES + SLIDE:
                k = (t - LEAVES + DT) / SLIDE; k = float(np.interp(k, (0, .25, .5, .75, 1), (0, .12, .5, .88, 1))); x = x0 + (aim() - x0) * k
                if ans == 'cross': lift = (1 - k) * (s.sc.top(on) - s.sc.top(tg))
                e = look('go_' + way, t - LEAVES)
            else:
                if not lies: x = x + float(np.clip(aim() - x, -40 * DT, 40 * DT))
                e = None if not ans else look('open', t) if t < .15 else look(far_ + way if far_ else 'up', 0) if t < LEAVES else look('there', t - LEAVES - SLIDE) if not lies else 'still_0'
            s.pan = pan; s.mark = (x, (.55 + .12 * np.sin(t * 22)) if not lies else .6 + .4 * min(1, (lie - total + t) / .12), lies); going = ans and LEAVES <= t < LEAVES + SLIDE; s.mark = (x, 0., False) if going else s.mark; s.eye = (e, x, pan, lift) if ans else None; yield; t += DT
        s.seen = True; s.x = x; off = x - Pans.C[tg]; s.face = (-1 if off > 0 else 1) if abs(off) > 2 else s.look(); s.play('fall'); s.say_('fall'); t = 0.
        while t < .17 - 1e-4: fl = s.sc.top(tg); s.air = fl + 22 * (1 - (t / .17) ** 2); s.ghost(); yield; t += DT
        h = s.h; s.mark = None; s.stands = True; s.sc.side = tg; s.sc.w = 4.; s.sc.slam = tg; s.say_('land'); s.shake(.35, 2.6); s.fx.append(('straw_land', s.t, s.x, tg, 1)); now = s.sc.sideof(h.x); to = 1 if tg == 0 else -1; flying = not h.ground and now == tg and (h.x - Pans.C[tg]) * to > 0 and h.vx * to > 3; s.over_ = now != tg or flying
        did = ('cross' if (now != on if ans else s.over_) else 'left' if h.x < s.x else 'right'); life = h.life
        if h.ground and h.on == 1 - tg: h.vy = 36.; h.ground = False; h.on = -1; h.ev.append('thrown'); s.say_('pan rise: he is thrown', h.x)
        down = h.y < 51 and h.on not in (0, 1); s.crossed = s.over_ and not down
        s.play('land'); s.box = ('land', .12); t = 0.; s.shut = None
        shut = None                                          # she is on it: it stays open under her until it is known. Hit, or he did the old thing: gone in two frames. Otherwise it is open when `fooled` begins
        while t < .15 - 1e-4:
            if ans and shut is None and (h.life < life or did == exp): shut = t
            s.eye = None if not ans or shut is not None and t - shut > .03 else (look('gone', t - shut) if shut is not None else 'still_0', s.x, tg, 0.); yield; t += DT
        hit = h.life < life; s.tap = ''; s.won = ''
        if ans:
            s.won = 'no' if hit or did == exp else 'yes'; s.say_('he fell for it' if s.won == 'no' else 'fooled'); s.habit = ''; s.told = False; s.seen_ = 0; s.others = 0; s.need = 1 if s.part == 1 else 2; s.result.append((s.part, ans, s.won, hit, s.t_leave, exp != ans, len(sides) > 1))
        elif counted:
            fell = down
            if hit or fell: s.others = 0; s.need = 1; s.say_('counts nothing')
            else: s.habit = did; s.told = True; s.tap = 'count2'; s.say_('counts ' + did)
    def pit(s, T):
        g = super().pit(T); w = s.won == 'yes'; t = 0.
        for _ in g:
            s.eye = (look('fooled', t), s.x, s.side, 0.) if w and t < .4 else None
            yield; t += DT
        s.eye = None
class Hero(P.Hero):
    def floors(s): u = (s.x - 133) / 38; return super().floors()[:-1] + [(133, 171, 50.5 - 2.6 * 4 * u * (1 - u), 4)]      # he lies in the curve of the net, not on a straight line
    heal = 0.; HEALS = False
    def step(s, dt=.02):                                    # the net throws whoever touches it (.14, as ThrowNet), and a heal begun in it breaks at once
        if s.heal > 0:
            s.vx = 0; s.heal -= dt
            if s.on == 4: s.heal = 0.; s.broke = getattr(s, 'broke', 0) + 1
            elif s.heal <= 0: s.heal = 0.; s.life = min(100, s.life + 20); s.healed = getattr(s, 'healed', 0) + 1
        elif s.HEALS and s.ground and s.on == 4 and s.stun <= 0 and s.life < 90: s.heal = 1.
        super().step(dt)
        if 'net' in s.ev: s.heal = 0.
class Man(P.Man):
    RIMAT = None; when = .1; len_ = 3.5; rest_ = 0.; HABIT = 'left'; SKIP = 0.; wait_ = 1.5; life = None; keen = 1; GOOD = 0
    def act(s, t):
        q, h = s.she, s.h
        if s.life: h.life = s.life if h.safe < .1 else h.life
        if h.HEALS:                                          # lies in the net and heals, and never goes up of his own will
            if t > 60: q.hp = 0
            h.want = 0 if h.ground and h.on == 4 else (1 if h.x < 152 else -1) if h.y > 53 else 0; return
        pl = q.fplan; eye = q.asked and q.mark is not None and t >= q.t_leave + P.LATE + .05 and not q.stands
        if pl in ('still', 'turn', 'blind'):
            kind = q.asked or q.habit or s.HABIT; u = t - getattr(q, 't_leave', -9) if not q.stands else -1
            if pl == 'still' and (eye or q.asked and q.clip == 'land'): h.want = 0; return      # also while she is landing (.15): he does not run into the blow to strike
            if pl == 'turn' and q.asked and q.clip == 'land': h.want = 0; return
            if s.RIMAT is not None and len(q.result) == s.RIMAT and q.asked and q.clip.startswith(('squat', 'leave')) and not eye: X = Pans.C[h.sc.sideof(h.x)] - 3.; h.want = 0 if abs(X - h.x) < .3 else 1 if X > h.x else -1; return      # only for the film
            if kind != 'cross' and WIDE and (q.clip.startswith('squat') or u >= 0 and u < (.45 if pl != 'blind' else .2)):      # he may stand anywhere on the pan when it begins, also at the rim
                if q.clip.startswith('squat') and getattr(s, 'sq', 0) != round(t - q.ct, 1): s.sq = round(t - q.ct, 1); s.place = s.rnd.uniform(-5.6, 5.6)
                if RUNS and u >= 0 and getattr(s, 'turned', 0) != q.t_leave: s.turned = q.t_leave; s.place = -5.6 * np.sign(s.place)      # the worst case: on his way right across the pan while the eye opens
                X = Pans.C[h.sc.sideof(h.x)] + getattr(s, 'place', 0.); h.want = 0 if abs(X - h.x) < .3 else 1 if X > h.x else -1; return
            if pl == 'turn' and q.asked and u >= LEAVES + .25 and q.mark:
                m = q.mark[0]; mine = h.sc.sideof(h.x); tg = h.sc.sideof(m); c = Pans.C[tg]
                if kind == 'cross' and mine != tg and not (not h.ground and abs(h.x - Pans.C[mine]) > 6.5): X = Pans.C[mine]; h.want = 0 if abs(X - h.x) < .4 else 1 if X > h.x else -1; return
                if kind != 'cross' or mine == tg or not h.ground: d = min([d for d in (1, -1) if abs(m + d * 3.3 - c) < 6.45] or [1], key=lambda d: abs(m + d * 3.3 - h.x)); X = m + d * 3.3; h.want = 0 if abs(X - h.x) < .25 else 1 if X > h.x else -1; return
            if kind != 'cross':                              # his old step, by the clock and not by the shadow; no floor on that side: the other way
                T = q.tland - t if not q.stands else 9
                if T < 9 and getattr(s, 'key', 0) != q.t_leave: s.key = q.t_leave; s.len_ = s.rnd.uniform(2.9, 5.); s.when = s.rnd.uniform(-.25, .12); s.rest_ = s.rnd.uniform(-4., 4.)
                if T < STILL[q.part] - (s.when if pl == 'blind' else P.LATE):
                    if getattr(s, 'from_', None) is None: s.from_ = h.x
                    l = (-1 if kind == 'left' else 1) * (s.len_ if pl == 'blind' else 3.5); c_ = Pans.C[h.sc.sideof(h.x)]; l = -l if abs(s.from_ + l - c_) > 6.4 else l; X = s.from_ + l; h.want = 0 if abs(X - h.x) < .3 else 1 if X > h.x else -1; return
                s.from_ = None
            q.fplan = 'cross' if kind == 'cross' else kind
            if kind == 'cross' and q.asked:
                if getattr(s, 'key', 0) != getattr(q, 't_leave', 0): s.key = getattr(q, 't_leave', 0); s.rest_ = s.rnd.uniform(-4., 4.)
                g = q.goal; q.goal = 1 - g; super().act(t); q.goal = g
                if pl == 'blind' and h.sc.sideof(h.x) == g and not q.stands: X = Pans.C[g] + s.rest_; h.want = 0 if abs(X - h.x) < .35 else 1 if X > h.x else -1
            else: super().act(t)
            q.fplan = pl
        else: super().act(t)
        if s.SKIP and h.ev and h.ev[-1] in ('hit', 'down') and s.rnd.random() < s.SKIP: h.ev.pop(); h.next = t + .25
def fight(falls, answers, hero=None, seed=7, x=140.5, life=100., hp=LIFE):
    r = random.Random(seed); P.She = She; P.Man = Man; H0 = P.Hero; Man.rnd = r
    class H(Hero):
        def __init__(s, *a): super().__init__(*a)
    She.result = []; H.HEALS = Hero.HEALS; orig = She.__init__
    def init(s, sc, h, log, old=False): h.she_ = s; orig(s, sc, h, log, old); s.result = []; s.told = False; s.habit = ''
    She.__init__ = init; P.Hero = H
    try: return P.Fight(False, dict(falls=list(falls), answers=list(answers)), x=x, hpmax=hp, life=life)
    finally: She.__init__ = orig; P.Hero = H0
if __name__ == '__main__' and sys.argv[1] == 'test':
    name = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 20; r = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 7); P.arts(); tot = []; bad = []; L = []; counts = []; hs = []; noroom = 0; eyes = 0; who = []
    for i in range(N):
        P.LATE = r.uniform(.15, .2) if name == 'good' else r.uniform(.25, .32) if name == 'middling' else r.uniform(.17, .28); life = r.choice((100., 60.)); habit = ('cross', 'left', 'cross', 'right')[i % 4]; Man.HABIT = habit; Man.life = life; Man.SKIP = dict(middling=.45, good=.1).get(name, 0.); ans = 'blind' if '_' in name else 'still' if name == 'good' else name; Hero.HEALS = name == 'net'; habit = name.split('_')[1] if '_' in name else habit; Man.HABIT = habit
        A = [ans] * 99 if name not in ('middling', 'mix') else [r.choice(('still', 'blind', 'turn')) for _ in range(99)]; F = [habit] * 99 if name not in ('good', 'middling', 'mix') else [r.choice(('cross', 'left', 'right')) for _ in range(99)]
        if name == 'net':
            Man.life = None; f = fight([], [], seed=i, x=r.uniform(138.5, 142.5), life=60.); q = f.she; tot.append((getattr(f.h, 'healed', 0), getattr(f.h, 'broke', 0), len(f.hits))); print(i, tot[-1]); continue
        f = fight(F, A, seed=i, x=r.uniform(138.5, 142.5), life=life)
        end = next(t for t, w, _ in f.log if w == 'dead'); R = f.she.result; tot += R; L.append(end); counts.append(len(R)); hs.append(len(f.hits)); who.append(habit); W = [w for _, w, _ in f.log]; seq = [w for w in W if w.startswith(('string ', 'ANSWER', 'counts')) and w != 'string over']
        for a, b, c in zip(seq, seq[1:], seq[2:] + ['']):
            if a.startswith('counts ') and a != 'counts nothing' and not (b == 'string A'): bad.append((i, a, b))
            if a.startswith('ANSWER') and c.startswith('ANSWER'): bad.append((i, 'two running'))
        print(f'{i:2} {habit:5} life {life:.0f} late {P.LATE:.2f}: {end:5.1f} s, answers {len(R)} ({"".join(str(a[0]) for a in R)}), hit in them {sum(a[3] for a in R)}, fooled {sum(a[2] == "yes" for a in R)}, all hits {len(f.hits)}: ' + ''.join(k[0] for _, k in f.hits), [x_ for x_ in seq if 'v' in sys.argv])
    if name == 'net': print('net:', N, 'fights of 60 s; heals finished, heals broken, hits', np.sum(tot, 0))
    elif tot: print(f'{name}: {N} fights of {min(L):.0f}-{max(L):.0f} s, middle {np.median(L):.0f}; answers {min(counts)}-{max(counts)}, mean {np.mean(counts):.1f}, per 60 s {60 * sum(counts) / sum(L):.1f}; hit in answers {sum(a[3] for a in tot)} of {len(tot)} (cross {sum(a[3] for a in tot if a[1] == "cross")} of {sum(a[1] == "cross" for a in tot)}), by part ' + str([(p, sum(a[3] for a in tot if a[0] == p), sum(a[0] == p for a in tot)) for p in (1, 2, 3)]) + f'; at the rim {sum(a[3] for a in tot if a[5])} of {sum(a[5] for a in tot)}; the pupil changed sides {sum(a[6] for a in tot)}; fooled {sum(a[2] == "yes" for a in tot)}; all hits a fight {np.mean(hs):.1f}; against the order {len(bad)}', bad[:5])
# ---------- pictures
def draw_eye(v, st, f):
    n, x, pan, lift = st['eye']; L = [(n, x, pan, lift, 1.)]; t = st['t']
    if n.startswith('go'):                                  # two pale copies of where it was: it tears itself off, it does not jump
        q = {round(a['t'] * 60): a['eye'] for a in f.fr[max(0, st['i'] - 12):st['i']] if a['eye']}; k = round(t * 60); L = [(*q[k - j], a) for j, a in ((3, .22), (2, .4), (1, .6)) if k - j in q] + L
    for n, x, pan, lift, a in L:
        y = P.sy(st['pans'][pan] + lift)
        if n.startswith('go'): z = P.fade(P.SHADOW, .6 * a).resize((104, 8), 0); v.alpha_composite(z, (P.sx(x) - 52, y - 4))
        z = EP[n]; z = P.fade(z, a) if a < 1 else z; v.alpha_composite(z, (P.sx(x) - E.PX, y - E.PY))
CASES = (('he steps aside, and steps aside again', 'left', 'blind'), ('he sees the eye and stands still', 'left', 'still'), ('the same after a crossing', 'cross', 'still'), ('he always goes left and stands at the left rim', 'left', 'still'))
def film():
    global WIDE
    WIDE = False; P.EYE = draw_eye; P.arts(); P.LATE = FILMLATE; Man.keen = 1; Man.life = None; Man.SKIP = 0.; Hero.HEALS = False; Man.HABIT = 'left'; Man.when = .1; Man.RIMAT = 3
    f = fight([c[1] for c in CASES] + ['left'] * 99, [c[2] for c in CASES] + ['still'] * 99, seed=FILMSEED, x=141., life=64.); o = []; S = [(t, w) for t, w, _ in f.log]; k = 0; f.an = [t for t, w in S if w.startswith('ANSWER')]
    for a in f.an[:4]:
        c0 = [t for t, w in S if w == 'string A' and t < a][-2]; land = [t for t, w in S if w == 'land' and c0 < t < a][0]; down = [t for t, w in S if w == 'land' and t > a][0]; end = ([t for t, w in S if w in ('string over', 'dead') and t > a] + [999.])[0]
        o.append((f, c0 if k == 0 else land - (.75 if k == 2 else .5), min(end, down + (.95, 1.5, 2.45, 1.6)[k]), CASES[k][0])); k += 1
    Man.RIMAT = None
    for i, st in enumerate(f.fr): st['i'] = i; st['note'] = ''; st['cap'] = (-9, ''); st['say'] = ''
    return o
FILMSEED = 2; FILMLATE = .18
def frames(o): return [(f, i, w) for f, a, b, w in o for i, q in enumerate(f.fr) if a <= q['t'] < b]
def shot(f, i, w): z = P.picture(f, i, ''); d = ImageDraw.Draw(z); d.text((24, 1036), w, fill=(255, 236, 200), font=P.F22, stroke_width=3, stroke_fill=(16, 12, 20)); return z
if __name__ == '__main__' and sys.argv[1] in ('film', 'strip', 'events', 'zoom'):
    o = film(); R = frames(o)
    if sys.argv[1] == 'events':
        ev = []; n0 = 0
        for f, a, b, w in o:
            T = [(n0 + k, q['t']) for k, (_, _, q) in enumerate((0, 0, q) for q in f.fr if a <= q['t'] < b)]; first = {}; [first.setdefault(round(t * 60), k) for k, t in T]; n0 += len(T)
            ev += [dict(t=round(first[round(t * 60)] / 60, 3), what=x, x=round(float(X), 2), case=w) for t, x, X in f.log if round(t * 60) in first]
        ev.sort(key=lambda q: q['t']); json.dump(dict(about='weigher_eye.mp4, seconds of the film, pauses of blows in; x in units (the picture shows 132 to 172)', events=ev), open(F_ + '/weigher_eye_events.json', 'w'), indent=0); print(len(R) / 60, 's', len(ev), 'events'); [print(q['t'], q['what'], q['x'], end='; ') for q in ev if not q['what'].startswith(('hero hit', 'hitstop', 'hero swing', 'step', 'turn'))]
    elif sys.argv[1] == 'film':
        i, n = map(int, sys.argv[3].split('/')); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-threads', '1', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE); [p.stdin.write(shot(*q).tobytes()) for q in R[len(R) * i // n:len(R) * (i + 1) // n]]; p.stdin.close(); p.wait()
    else:
        t0, t1, st = map(float, sys.argv[2:5]); I = [int(round(t * 60)) for t in np.arange(t0, min(t1, len(R) / 60 - .02), st)]; c = 5; W, H = 384, 216; S = Image.new('RGB', (c * W, -(-len(I) // c) * H))
        for k, i in enumerate(I): z = shot(*R[i]).resize((W, H), Image.BOX); ImageDraw.Draw(z).text((3, 190), f'{i / 60:.2f} {R[i][0].fr[R[i][1]]["clip"]}', fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0)); S.paste(z, (k % c * W, k // c * H))
        S.save(sys.argv[5])
if __name__ == '__main__' and sys.argv[1] == 'still':       # all states at the size of the game (x3): over the middle of a pan, the same in grey, at the inner rim before the gold sky. Below: whole screens as large as on a phone, a plain Fall last
    P.arts(); st0 = dict(net=None, t=0, pans=(57., 53.6), eye=None, i=0); N = ['open_0', 'open_1', 'open_2', 'open_3', 'up_0', 'far_left_0', 'far_right_0', 'go_left_1', 'go_left_2', 'there_0', 'ahead_0', 'still_0', 'fooled_1', 'fooled_3']; w, h = 130, 84; big = Image.new('RGB', (w * 7, h * 6)); small = []
    def scene(n, x, pan, strong):
        y = (57., 53.6)[pan]
        v = P.BG.copy().convert('RGBA'); 
        for k in (0, 1): X = P.sx(Pans.C[k]); v.paste(P.ROPES_, (X - 110, P.sy((57., 53.6)[k]) - 98), P.ROPES_); v.paste(P.PANP, (X - 110, P.sy((57., 53.6)[k])), P.PANP)
        if not (n or '').startswith('go'): z = P.fade(P.SHADOW, 1. if strong else .55).resize((80 if strong else 64, 8), 0); v.alpha_composite(z, (P.sx(x) - z.width // 2, P.sy(y + .1) - 3))
        if n: draw_eye(v, dict(st0, eye=(n, x, pan, 0.)), None) if not n.startswith('go') else v.alpha_composite(EP[n], (P.sx(x) - E.PX, P.sy(y) - E.PY))
        P.put(v, [(P.SH['warm'].m['idle'][0], 0, 0)], 1, P.sx(x if not (n or '').startswith('go') else x + 2), P.sy(y) - 1); return v.convert('RGB')
    for k, n in enumerate(N):
        for j, (x, pan) in enumerate(((144., 0), (144., 0), (155.7, 1))):
            z = scene(n, x, pan, k > 9).crop((P.sx(x) - w // 2, P.sy((57., 53.6)[pan]) - 42, P.sx(x) + w // 2, P.sy((57., 53.6)[pan]) + 42)); z = z.convert('L').convert('RGB') if j == 1 else z; big.paste(z, (k % 7 * w, (k // 7 * 3 + j) * h))
    big = big.resize((w * 21, h * 18), 0); d = ImageDraw.Draw(big); [d.text((k % 7 * w * 3 + 8, k // 7 * 9 * h + 6), n, fill=(255, 255, 255), font=P.F20, stroke_width=2, stroke_fill=(0, 0, 0)) for k, n in enumerate(N)]; o = Image.new('RGB', (big.width, big.height + 384)); o.paste(big, (0, 0))
    for k, (n, x, pan) in enumerate((('up_0', 145.5, 0), ('far_right_0', 145.5, 0), ('still_0', 155.7, 1), (None, 145.5, 0))): o.paste(scene(n, x, pan, k > 1).resize((675, 380), Image.BOX), (k * 685, big.height + 4))
    o.save(sys.argv[2]); print(o.size)
