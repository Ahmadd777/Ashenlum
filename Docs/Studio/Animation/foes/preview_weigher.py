# The fight as it would be played: 60 pictures a second, the scales, her strings with كريم's seconds, the hero with his own speeds, and a man who sees everything .22 s late.
#   python3 preview_weigher.py sim | part I N OUT.mp4 | strip T0 T1 STEP OUT.png     NOT Unity: this is the rules of HANDOFF.md run once
import sys, os, json, subprocess; sys.dont_write_bytecode = True; F_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(F_), F_]
import numpy as np; import preview as PV; from preview import *; import tier_fx as X
FPS = 60; DT = 1 / 60; FX_ = '/root/ash/weigher_in/Assets/Sprites/Pixel/Places/Town/'; VW, VH = 640, 360; CAMX, CAMTOP = 132., 72.1; LATE = .22; SWEEP = (1., 5.4, .1, 1.7)      # weigher_mind.py (the rules after round 7) widens it to 0 - 5.5
sx = lambda x: int(np.floor((x - CAMX) * 16)); sy = lambda y: int(round((CAMTOP - y) * 16))
def cells(png, js): j = json.load(open(js)); S = Image.open(png).convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return {n: S.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)) for i, n in enumerate(j['names'])}, j
NEW, J = cells(F_ + '/Weigher/Weigher.png', F_ + '/Weigher/Weigher.json'); OLDP, _ = cells(ROOT + '/Assets/Sprites/Pixel/Foes/Weigher.png', ROOT + '/Tools/art/pixel/sheets/foes/Weigher.json'); IRS, IJ = cells(F_ + '/Weigher/WeigherIrons.png', F_ + '/Weigher/WeigherIrons.json'); STR, SJ = cells(F_ + '/Weigher/WeigherStraw.png', F_ + '/Weigher/WeigherStraw.json')
CW, CH, PX, PY = J['cw'], J['ch'], J['px'], J['py']; BOOK = {c['clip'][8:]: c for c in json.load(open(F_ + '/Clips_weigher.json'))['clips']}
OLDT = dict(idle=(.28, 1), squat=(.25, 0), rise=(.09, 1), fall=(.1, 1), stuck=(.13, 1), free=(.3, 0), draw=(.26, 0), scoop=(.09, 1), lift=(.3, 0), cry=(.3, 0))
for k, (t, l) in OLDT.items(): n = [q for q in OLDP if q.rsplit('_', 1)[0] == k]; BOOK['old ' + k] = dict(loop=l, ms=int(t * 1000 * len(n)), frames=n, time=[t * 1000] * len(n))
class Pans:                                             # Scales.cs
    C = (144., 160.); HALF = 6.5
    def __init__(s): s.at = 1.5; s.v = 0.; s.slam = -1; s.side = 1; s.w = 1.7; s.sway = 0.; s.irons = [0, 0]; s.t = 0.; s.him = -1; s.at = s.want(); s.rise = 0.
    def top(s, i): return 57. + (s.at if i == 0 else -s.at)
    def on(s, i): return (1. if s.him == i else 0.) + (s.w if s.side == i else 0.) + s.irons[i]
    def want(s): return float(np.clip((s.on(1) - s.on(0)) * 1.5, -6, 6)) + np.sin(s.t * 1.9) * s.sway
    def step(s, dt=.02):
        s.t += dt
        if s.slam >= 0:
            e = -6. if s.slam == 0 else 6.; d = e - s.at; s.at += np.clip(d, -32 * dt, 32 * dt); s.v = 0.
            if abs(e - s.at) < 1e-6: s.slam = -1
        else: g = np.clip((s.want() - s.at) * 3.5, -7, 7); s.v += np.clip(g - s.v, -16 * dt, 16 * dt); s.at += s.v * dt
    def sideof(s, x): return 0 if x < 152 else 1
class Hero:
    def __init__(s, sc, x, y): s.sc = sc; s.x, s.y = x, y; s.vx = s.vy = 0.; s.want = 0; s.face = 1; s.ground = True; s.on = 0; s.busy = 0.; s.life = 100.; s.safe = 0.; s.next = 0.; s.ev = []; s.cut = 0.; s.net = 0.; s.stun = 0.; s.pj = 0
    def floors(s): return [(144 - 6.7, 144 + 6.7, s.sc.top(0), 0), (160 - 6.7, 160 + 6.7, s.sc.top(1), 1), (133.05, 136.15, 55.8, 2), (167.85, 170.95, 55.8, 3), (133, 171, 48.6, 4)]
    def jump(s):
        if s.ground: s.vy = 32.3; s.ground = False; s.on = -1; s.ev.append('jump'); return True
    def hit(s, t, down=False):
        if t >= s.next: s.next = t + GAP[s.tier()]; s.busy = .14; s.ev.append('down' if down else 'hit'); return True
    def tier(s): return 'whole' if s.life > 66 else 'warm' if s.life >= 34 else 'hot'
    def step(s, dt=.02):
        py = s.y
        if s.ground:
            f = [f for f in s.floors() if f[3] == s.on and f[0] - .3 < s.x < f[1] + .3]
            if f: s.y = f[0][2]; py = s.y
            else: s.ground = False; s.on = -1
        w = 0 if s.stun > 0 else s.want; s.stun -= dt; s.vx += (w * 13.8 - s.vx) * min(1, (20 if w else 25) * dt) if s.stun <= 0 else 0
        if not s.ground: s.vy -= 49.7 * (.6 if abs(s.vy) < 4 else 1.35 if s.vy < 0 else 1) * dt; s.vy = max(s.vy, -20); s.y += s.vy * dt
        s.x = float(np.clip(s.x + s.vx * dt, 133.9, 170.1))
        if s.y > 68.3: s.y = 68.3; s.vy = min(0, s.vy)
        if not s.ground and s.vy <= 0:
            for a, b, h, i in s.floors():
                if a < s.x < b and py >= h - .35 and s.y <= h: s.y = h; s.vy = 0; s.ground = True; s.on = i; s.ev.append('land'); s.net = 0; break
        if s.ground and s.on == 4:
            s.net += dt
            if s.net > .14: s.vy = 40.; s.ground = False; s.on = -1; s.ev.append('net')
        s.sc.him = s.on if s.ground and s.on in (0, 1) else -1
GAP = dict(whole=.40, warm=.36, hot=.33); DMG = dict(whole=2, warm=3, hot=5); PAUSE = dict(whole=.03, warm=.04, hot=.05); W = lambda part: (1., .9, .82)[part - 1]
NEED = {1: 99, 2: 2, 3: 2}                          # always two clangs before an answer
class She:
    def __init__(s, sc, hero, log, old=False): s.sc, s.h, s.log, s.old = sc, hero, log, old; s.x = 163. if not old else 161.; s.side = 1; s.air = None; s.face = -1; s.clip = 'old idle' if old else 'back'; s.ct = 0.; s.cl = 0.; s.seen = True; s.mark = None; s.box = None; s.stands = True; s.soft = 1.; s.part = 1; s.hurt = -9.; s.squash = [1., 1.]; s.hp = 1.; s.trail = []; s.t = 0.; s.note = ''; s.cap = (-9, ''); s.aim = 0; s.fx = []; s.contact = False; s.say = ''; s.over = False; s.nth = 9; s.fplan = ''; s.plan = ''
    def y(s): return s.sc.top(s.side) if s.stands else s.air
    def play(s, n, length=0.): s.clip = ('old ' if s.old else '') + n; s.ct = 0.; s.cl = length * 1000 if length else BOOK[s.clip]['ms']
    def pic(s):
        b = BOOK[s.clip]; u = s.ct * 1000 * b['ms'] / s.cl; u = u % b['ms'] if b['loop'] else min(u, b['ms'] - 1e-3); k = 0
        while u >= b['time'][k] and k < len(b['time']) - 1: u -= b['time'][k]; k += 1
        return (b['struck'] if 'struck' in b and s.t - s.hurt < .09 else b['frames'])[k]
    def waytab(s): b = BOOK[s.clip]; return (np.concatenate([[0], np.cumsum(b['time'])]) / b['ms'], np.array([0, *b['way']]))
    def inside(s, x, i=None): c = Pans.C[s.side if i is None else i]; return float(np.clip(x, c - 4.3, c + 4.3))
    def wait(s, T):
        t = 0.
        while t < T - 1e-4: yield; t += DT
    def go(s, clip, T=0., far=None, end=None):          # a clip whose pictures know how far she goes: the feet stay where they stand. end: squeezed or stretched to get exactly there
        s.play(clip, T); T = s.cl / 1000; a, b = s.waytab(); x0 = s.x; k = 1. if end is None else abs(end - x0) / b[-1]; t = 0.
        while t < T - 1e-4:
            yield; t += DT; s.x = s.inside(x0 + s.face * float(np.interp(min(1, t / T), a, b)) * k) if end is None else x0 + s.face * float(np.interp(min(1, t / T), a, b)) * k
        if end is not None: s.x = end
    def look(s): return 1 if s.h.x >= s.x else -1
    def say_(s, what, x=None): s.log.append((s.t, what, round(s.x if x is None else x, 2)))
    def shake(s, t, a): s.fx.append(('shake', s.t, t, a))
    # ------- the new fight
    def rest(s, first=True):
        T = (.28, .20, .12)[s.part - 1]; w = s.look()
        if w != s.face: s.face = w; s.say_('turn'); a = min(T, .14); s.play('turn', a); yield from s.wait(a); T -= a
        if T > .05: s.foot = not getattr(s, 'foot', False); s.say_('step'); yield from s.go('step' if s.foot else 'step_b', T)
    def fall(s, first=True, squat=.5, counted=False):
        # ---- second 0: everything about this Fall is fixed here. want: the pan. shift: the shadow lies that far beside him
        on = s.sc.sideof(s.h.x); tg = on; sq = squat; shift = 0.; ans = ''; need = NEED[s.part]
        if counted and s.seen_ >= need and s.told:      # told: never without two clangs before it
            if s.habit == 'cross': tg = 1 - on; ans = 'cross'
            elif s.habit: ans = s.habit; shift = -1.5 if ans == 'left' else 1.5
            s.seen_ = 0; s.habit = ''; s.told = False; s.say_('ANSWER ' + ans); s.asked = ans
        if counted: L = s.plans[1 if ans else 0]; s.fplan = L.pop(0) if L else 'aside'
        else: s.fplan = 'aside'
        far = tg != s.side; w = (1 if tg > s.side else -1) if far else s.look() if on == s.side else (-1 if s.side == 0 else 1) * (1 if abs(s.x - Pans.C[s.side]) < 2 or (s.x < Pans.C[s.side]) == (s.side == 1) else -1)
        turn = w != s.face; s.face = w; s.goal = tg; n = ('squat_' if first else 'squat_short_') + ('far' if far else 'near') + ('_turn' if turn else ''); s.say_(n); s.play(n, sq); yield from s.wait(sq)
        s.say_('leave'); s.stands = False; s.air = y0 = s.sc.top(s.side); s.sc.side = -1; s.sc.w = 0; s.play('leave'); gone = {1: .70, 2: .53, 3: .51}[s.part] if first else .52; s.side = tg; t = 0.; total = .42 + gone; lie = (.62 if s.part == 1 else .50) - .17; s.tland = s.t + total + .17; c = Pans.C[tg]
        def aim():
            if s.sc.sideof(s.h.x) != tg: return c      # he is not there: the middle
            x_ = s.inside(s.h.x + shift); return x_ if not shift or (c + 6.7 - x_ if shift < 0 else x_ - c + 6.7) >= 2. else s.inside(s.h.x)
        x = aim(); s.say_('shadow', x); shift and s.tell('he always steps ' + ans + ': she aims there')
        while t < total - 1e-4:
            if t < .42: s.air = y0 + 22 * (t / .42) ** 1.35; s.ghost()
            else: s.seen = False
            if total - t > lie: x = x + float(np.clip(aim() - x, -40 * DT, 40 * DT))
            s.mark = (x, (.55 + .12 * np.sin(t * 22)) if total - t > lie else .6 + .4 * min(1, (lie - total + t) / .12 if total - t < lie else 0), total - t <= lie); yield; t += DT
        s.seen = True; s.x = x; off = x - Pans.C[tg]; s.face = (-1 if off > 0 else 1) if abs(off) > 2 else s.look(); s.play('fall'); s.say_('fall'); t = 0.
        while t < .17 - 1e-4: fl = s.sc.top(tg); s.air = fl + 22 * (1 - (t / .17) ** 2); s.ghost(); yield; t += DT
        s.mark = None; s.stands = True; s.sc.side = tg; s.sc.w = 4.; s.sc.slam = tg; s.say_('land'); s.shake(.35, 2.6); s.fx.append(('straw_land', s.t, s.x, tg, 1)); now = s.sc.sideof(s.h.x); did = 'cross' if now != on else 'left' if s.h.x < s.x else 'right'; life = s.h.life
        if s.h.ground and s.h.on == 1 - tg: s.h.vy = 36.; s.h.ground = False; s.h.on = -1; s.h.ev.append('thrown'); s.say_('pan rise: he is thrown', s.h.x); s.crossed = True
        else: s.crossed = False
        s.play('land'); s.box = ('land', .12); yield from s.wait(.15); hit = s.h.life < life; s.tap = ''; s.won = ''
        if ans: s.won = 'no' if hit or did == ans else 'yes'; s.say_('he fell for it' if s.won == 'no' else 'fooled'); s.tell('he fell for it' if s.won == 'no' else 'fooled')
        elif counted:
            if hit: s.seen_ = 0; s.habit = ''; s.told = False
            else: s.seen_ = s.seen_ + 1 if s.habit == did else 1; s.habit = did; s.tap = 'count2' if s.seen_ >= min(2, NEED[s.part]) else 'count1'; s.told = s.tap == 'count2'
            s.say_(f'counts {did}, {s.seen_}')
    def tell(s, w): s.cap = (s.t, w)
    def pit(s, T):                                       # T counts from the landing
        s.soft = 1.5; T -= .15 + .2; s.contact = False
        if s.won == 'yes': s.say_('outwitted'); s.play('outwitted'); yield from s.wait(.4); T -= .4
        s.say_('stuck')
        if T < .3: s.play('stuck', .55); yield from s.wait(T)
        elif T < 1.: s.play('stuck', T); yield from s.wait(T)
        else: s.play('stuck_long', T / round(T / 1.225)); yield from s.wait(T)
        s.soft = 1.
        if s.tap:
            s.play(s.tap); a = .11 if s.tap == 'count1' else .06; s.tell('one iron: she saw it' if s.tap == 'count1' else 'two irons: she will use it'); yield from s.wait(a); s.say_(s.tap + ', tap 1')
            if s.tap == 'count2': yield from s.wait(.054); s.say_('count2, tap 2'); a += .054
            yield from s.wait(.3 - a); s.fx.append(('irons', s.t, 'one' if s.tap == 'count1' else 'two')); s.tap = ''
        else: s.say_('free'); s.play('free'); yield from s.wait(.2)
        s.won = ''
    def quick(s, T, clip='free_short'):                  # inside a string: out of the wicker at once
        s.say_('stuck'); s.soft = 1.5; d = max(0, T - .12)
        if d > .03: s.play('stuck', .55); yield from s.wait(d)
        s.soft = 1.; s.say_('free'); s.play(clip, T - d); yield from s.wait(T - d)
    def sweep(s, T, kind, ends=False):                   # kind: '' standing, 'next' out of the last blow
        w = s.look(); same = w == s.face; s.face = w; c = 'draw' if not kind else 'draw_short' if same else 'draw_turn'; same or s.say_('turn'); s.say_('draw' if not kind else 'draw_short')
        if not kind and not same: s.play('turn', .1); yield from s.wait(.1); T -= .1
        s.play(c, T); s.nth += 1; yield from s.wait(T); s.say_('sweep'); s.box = ('sweep', .24); e = Pans.C[s.side] + 4.3 * s.face; yield from s.go('scoop', .24, end=e); s.box = None; s.fx.append(('straw_skid', s.t, s.x + s.face * 1.2, s.side, s.face))
        if not ends: s.play('brake'); yield from s.wait(.08)
    def spent(s): s.say_('spent'); s.play('spent'); yield from s.wait(.9)
    def pecks(s):
        for i, T in enumerate((.38 * (.9 if s.part == 2 else .9), .27, .27)):
            w = s.look(); same = w == s.face; s.face = w; same or s.say_('turn'); s.say_('peck_tell' if not i else 'peck_tell_short'); T = (.38, .27, .27)[i]
            if not i and not same: s.play('turn', .1); yield from s.wait(.1); T -= .1
            s.play('peck_draw' if not i else 'peck_turn' if not same else 'peck_next' if i == 1 else 'peck_next_b', T); s.nth = i + 1; yield from s.wait(T); s.say_('peck'); s.box = ('sweep', .11); yield from s.go('peck' if i != 1 else 'peck_b', .11); s.box = None
    def hop(s):
        w = s.look(); s.face = w; s.say_('hop_tell'); s.play('hop_tell', .4); yield from s.wait(.4); s.stands = False; x0, y0 = s.x, s.sc.top(s.side); s.sc.side = -1; s.sc.w = 0; s.side = 1 - s.side; x = s.inside(s.h.x); s.play('hop'); s.say_('hop'); t = 0.
        while t < .48 - 1e-4: k = t / .48; s.x = x0 + (x - x0) * k; s.air = y0 + (s.sc.top(s.side) - y0) * k + 24 * k * (1 - k); s.mark = (x, .5 + .5 * k, True); s.ghost(); yield; t += DT
        s.mark = None; s.x = x; s.stands = True; s.sc.side = s.side; s.sc.w = 4.; s.say_('hop_land'); s.shake(.2, 1.8); s.fx.append(('straw_hop', s.t, s.x, s.side, 1)); s.play('hop_land'); s.box = ('land', .1); yield from s.wait(.12)
    def ghost(s):
        if s.t - getattr(s, 'gt', -9) > .035: s.gt = s.t; s.trail.append((s.t, s.pic(), s.x, s.air, s.face))
    def string(s, n):
        s.note = n; s.fplan = ''; s.t0 = s.t; s.nth = 0; s.crossed = False; s.say_('string ' + n)
        if n[0] in 'BC' and s.sc.sideof(s.h.x) != s.side: s.hopped = True; yield from s.hop(); second = True
        else: second = s.hopped = False
        q = .5 * W(s.part)
        open_ = lambda: 1.4 if s.won == 'yes' and s.asked != 'cross' else 2.8 if s.crossed else .9
        if n == 'A': yield from s.fall(True, q, True); yield from s.pit(open_())
        elif n == 'B': yield from s.sweep(.27 if second else .5, 'next' if second else '', True); yield from s.spent()
        elif n == 'A2': yield from s.fall(True, q); yield from s.quick(.12); yield from s.sweep(.27, 'next', True); yield from s.spent()
        elif n == 'B2': yield from s.sweep(.27 if second else .45, 'next' if second else ''); yield from s.sweep(.27, 'next', True); yield from s.spent()
        elif n == 'C': yield from s.pecks(); yield from s.spent()
        elif n == 'A3':
            yield from s.fall(True, q, True)
            if s.won == 'yes': yield from s.pit(open_())      # seen through: the string ends here, she is stuck
            else: k = s.tap; yield from s.quick(.22); yield from s.fall(False, .25); s.tap = k; yield from s.pit(2.8 if s.crossed else .9)
        elif n == 'B3':
            yield from s.sweep(.25 if second else .41, 'next' if second else '')
            if not second: yield from s.sweep(.25, 'next')      # after a hop only two: her landing sinks the pan, a full jump would come down inside the third
            yield from s.sweep(.25, 'next', True); yield from s.spent()
        elif n == 'C3': yield from s.pecks(); yield from s.wait(.12); yield from s.fall(True, q); yield from s.pit(2.8 if s.crossed else .9)
        s.say_('string over')
    def fight(s, lists):
        s.habit = ''; s.seen_ = 0; s.told = False; s.plans = [list(lists['falls']), list(lists['answers'])]; s.did = []; s.last = ''; s.won = s.tap = s.asked = s.fplan = ''; s.play('back'); s.say = 'Next.'; s.say_('Next.'); yield from s.wait(1.5); s.say = 'Not heavy enough. You must leave.'; s.face = -1; s.say_('turn'); s.play('back_turn')
        yield from s.wait(.36); s.sc.w = 4.; s.sc.side = 1; s.say_('stamp: pan rise'); s.shake(.15, 1.4); yield from s.wait(.24); s.play('idle', 2.8); yield from s.wait(.2); first = True
        for part in (1, 2, 3):
            if part > 1:
                s.part = part; s.note = ''; s.say_(f'part {part}'); w = s.look(); s.face = w; s.play('cry'); yield from s.wait(.23); s.shake(.5, 2.2); yield from s.wait(.47); s.shake(.15, 2.); s.fx.append(('straw_hop', s.t, s.x, s.side, 1)); yield from s.wait(.24); s.shake(.15, 2.); s.fx.append(('straw_hop', s.t, s.x, s.side, 1)); s.sc.sway = 1.1 if part == 3 else 0.; yield from s.wait(.26)
            k = 0
            while s.hp > (.68, .34, 0.)[part - 1]:          # as in the game: the part is asked between two strings
                if not first: yield from s.rest()
                first = False; s.say = ''; k += 1; n = s.choose(k); s.last = n; s.plan = lists.get(n + str(s.did.count(n) + 1), ''); s.did.append(n); yield from s.string(n)
    def choose(s, k):                                       # by where he stands, between two strings and never inside one
        d = abs(s.h.x - s.x); here = s.sc.sideof(s.h.x) == s.side
        if s.part == 1: return ('A', 'B')[(k - 1) % 2]
        if k % 3 == 0: return 'A' if s.part == 2 else 'A3'
        T = ('C', 'B2', 'A2') if s.part == 2 else ('C3', 'B3', 'B3'); i = 2 if not here else 0 if d <= 4.5 else 1
        while T[i] == s.last: i = (i + 1) % 3
        return T[i]
    def end(s):
        s.over = True; s.say_('dead'); s.sc.sway = 0.; s.note = 'the end'
        o = 1 - s.side; w = 1 if o else -1      # every iron goes over the gap, onto the other pan: that one sinks, hers goes up, and the scale is right
        if w != s.face: s.face = w; s.say_('turn'); s.play('turn'); yield from s.wait(.14)
        s.play('dead'); s.note = 'the end'; s.sc.w = 4.; t = 0.
        for i in range(4):
            yield from s.wait(.6 - (t if i else 0)); s.sc.w = 3 - i; s.say_('iron thrown'); s.fx.append(('iron', s.t, s.x + s.face * 3., s.sc.top(s.side) + 3.2, Pans.C[o] - w * (4.4 - 1.5 * i), o)); t = .45; yield from s.wait(t); s.sc.irons[o] += 1; s.say_('iron lands', Pans.C[o] - w * (4.4 - 1.5 * i)); s.shake(.1, .8)
        yield from s.wait(.15)
        yield from s.wait(.4); s.say = 'Now weigh me.'; s.say_('Now weigh me.'); yield from s.wait(1.4); s.say_('light'); s.play('lightly'); yield from s.wait(.3); s.stands = False; s.air = s.sc.top(s.side); s.sc.side = -1; s.sc.w = 0; yield from s.wait(.49); s.play('light'); t = 0.
        while s.air < 74: v = min(9., 1. + 3.6 * t); s.air += v * DT; t += DT; yield
        s.seen = False; s.say = ''; s.say_('gone'); yield from s.wait(1.2)
    # ------- the old one: Weigher.cs and TownAssets.cs as they are
    def oldfight(s):
        s.sc.w = 4.; s.sc.side = 1
        def drop():
            s.face = s.look(); s.squash = [1.2, .82]; s.play('squat', .45); s.say_('squat'); yield from s.wait(.45); s.squash = [.8, 1.25]; s.stands = False; s.air = y = s.sc.top(s.side); s.sc.side = -1; s.sc.w = 0; s.play('rise')
            while s.air < y + 22: s.air += 52 * DT; s.ghost(); yield
            s.seen = False; s.side = s.sc.sideof(s.h.x); x = s.inside(s.h.x); t = 0.
            while t < .62:
                if t < .28 and s.sc.sideof(s.h.x) == s.side: x = s.inside(s.h.x)
                s.mark = (x, .4 + .6 * t / .62, t > .28); yield; t += DT
            s.seen = True; off = x - Pans.C[s.side]; s.x = x; s.face = (-1 if off > 0 else 1) if abs(off) > 2 else s.look(); s.play('fall'); t = 0.
            while t < .17: s.air = s.sc.top(s.side) + 22 * (1 - (t / .17) ** 2); s.ghost(); yield; t += DT
            s.mark = None; s.stands = True; s.sc.side = s.side; s.sc.w = 4; s.sc.slam = s.side; s.shake(.35, 2.6); s.squash = [1.3, .74]; s.play('stuck'); s.soft = 1.5; s.box = ('land', .12)
            if s.h.ground and s.h.on == 1 - s.side: s.h.vy = 36.; s.h.ground = False; s.h.on = -1
            yield from s.wait(1.92); s.soft = 1.; s.play('free'); yield from s.wait(.3)
        def idle(): s.play('idle'); s.face = s.look(); yield from s.wait(.28)
        def scoop():
            s.face = s.look(); s.play('draw', .46); yield from s.wait(.46); s.squash = [1.22, .86]; s.play('scoop'); s.box = ('sweep', 9); e = Pans.C[s.side] + 4.3 * s.face; t = 0.
            while t < .16 or abs(s.x - e) > 1e-3: s.x += float(np.clip(e - s.x, -36 * DT, 36 * DT)); t += DT; yield
            s.box = None; s.play('lift'); yield from s.wait(.55)
        yield from idle(); s.plan = 'aside'; yield from scoop(); yield from idle(); yield from drop(); yield from idle(); yield from scoop(); yield from idle(); yield from drop(); yield from idle()
class Man:                                              # he knows the dance, and he sees everything LATE
    def __init__(s, h, she): s.h, s.she = h, she; s.past = []; s.did = set(); s.dir = 1
    def act(s, t):
        # the first blow he sees late; the later ones of a string he knows, they always come the same
        h, q = s.h, s.she; c = q.clip.replace('old ', ''); s.past.append((t, c, q.ct, q.x, q.side, q.face, q.mark, q.cl / 1000, (q.fplan or '') + ' ' + (q.plan if hasattr(q, 'plan') else '') if not q.old else '', id(q), q.stands, q.soft)); late = LATE if q.clip in ('draw', 'peck_draw', 'hop_tell') or q.clip.startswith('squat') or not q.clip.startswith(('draw', 'peck')) else .08; k = max(0, len(s.past) - 1 - int(late * FPS)); _, c, ct, x, side, face, mark, L, plan, _, st, soft = s.past[k]; left = L - ct - late; mine = h.sc.sideof(h.x); C = Pans.C; h.want = 0; gap = h.x - q.x; key = (c, round(t - ct, 1))
        def to(X, e=.35): h.want = 0 if abs(X - h.x) < e else (1 if X > h.x else -1)
        if q.over: to(C[1 - q.side] + (2.5 if q.side else -2.5)); (h.ground and mine == q.side and 149.8 < h.x < 154.2) and h.jump(); return
        pace = 1.5 * np.sin(t * 7.5)
        if 'perch' in q.fplan and q.stands and not q.clip.startswith('squat'):      # he stays on the other pan: what will she do now?
            to(C[1 - q.side] + (-3 if q.side == 0 else 3) + pace, .3); return
        if not st or mark or c.startswith('squat'):
            if 'perch' in plan:                         # crosses so late that he is in the air when she lands: no throw
                tg = q.goal; left_ = getattr(q, 'tland', 99) - t if not q.stands else 9
                if mine == tg and h.ground and left_ > .62: to(C[mine] + (5.6 if mine == 0 else -5.6), .3)
                else:
                    to(C[1 - tg] + (-3.4 if tg else 3.4) * (-1 if tg else -1))
                    if h.ground and mine == tg and abs(h.x - C[mine]) > 4.6: h.jump()
                return
            tg = q.goal if hasattr(q, 'goal') else q.side
            if 'stay' in plan and tg != mine or h.ev == ['thrown']: return
            if 'fool' in plan and tg != mine:
                to(C[tg])
                if h.ground and h.on == mine and abs(h.sc.top(1 - mine) - h.sc.top(mine)) >= 10.3: to(C[mine] + (5.6 if mine == 0 else -5.6), .3)
                if not (c.startswith('squat') and not mark) and abs(h.x - C[mine]) > 4.6 and h.ground and abs(h.sc.top(1 - mine) - h.sc.top(mine)) < 10.3: h.jump(); s.up = t; s.low = 1
                elif not h.ground and h.vy > 0 and t - getattr(s, 'up', 9) > .2 and getattr(s, 'low', 0): h.vy *= .5; s.low = 0
                return
            if 'cross' in plan:
                go = C[1 - tg] + (-1 if tg == 0 else 1) * -3.4
                if c.startswith('squat') and not mark and left > .02: to(C[mine] + (4.9 if mine == 0 else -4.9), .3) if mine == tg else to(go)
                else:
                    to(go)
                    if mine == tg and h.ground and h.on in (0, 1) and abs(h.sc.top(1 - mine) - h.sc.top(mine)) >= 9.4: to(C[mine] + (5.6 if mine == 0 else -5.6), .3)
                    if mine == tg and abs(h.x - C[mine]) > 4.6 and h.ground and abs(h.sc.top(1 - mine) - h.sc.top(mine)) < 9.4: h.jump(); s.up = t; s.low = h.y < 55
                    elif not h.ground and h.vy > 0 and t - getattr(s, 'up', 9) > .22 and getattr(s, 'low', 0): h.vy *= .5; s.low = 0
                    elif h.ground and mine == tg and (h.on not in (0, 1) or abs(h.sc.top(1 - mine) - h.sc.top(mine)) < 9.4): to(C[1 - mine])
                return
            m = mark if mark and mark[2] else None
            if 'fool' in plan:
                to(C[tg])
                if h.vy > 3 and not h.ground and h.y > h.sc.top(tg) + .2: h.vy = 3.
                return
            if m and mine == h.sc.sideof(m[0]):
                if s.dir == 0: s.dir = (-1 if 'left' in plan else 1) if 'left' in plan or 'right' in plan else 1 if m[0] < C[mine] else -1
                to(m[0] + s.dir * 3.5, .3)
            else: s.dir = 0; to(C[mine] + (2. if 'left' in plan else -2. if 'right' in plan else 1.5 if mine else -1.5), .6)
            return
        s.dir = 0
        if getattr(s, 'lastone', 0) and h.vy > 0 and not h.ground and getattr(s, 'cut', .085) < t - s.up < .4: h.vy *= .5; s.lastone = False      # lets the key go: a small jump is enough for one blow
        free = c in ('spent', 'outwitted', 'stuck', 'stuck_long', 'land', 'lift') and not (c == 'spent' and (left < .0)) and not (c == 'spent' and 'greedy' not in plan and left < .05)
        if c not in ('stuck', 'stuck_long', 'outwitted', 'land'): s.down = 0
        free = free or (q.part == 1 or 'extra' in q.plan) and (q.clip in ('turn', 'step', 'step_b', 'spent', 'free', 'count1', 'count2') or q.clip.startswith('squat') and q.ct < (.1 if q.part == 1 else .3)) and abs(gap) < 3.1 and t - q.hurt < .5
        if free and (c == 'spent' and q.part == 3 or q.part == 3 and q.won != 'yes' and not q.crossed) and q.hurt > q.t0 and not getattr(s, 'keen', 0): free = False      # one blow and away: he wants the next Fall, not her life
        free = free and 'hold' not in q.plan
        if c in ('spent', 'outwitted', 'stuck', 'stuck_long', 'land') and not free and mine == q.side: to(q.x + (4.3 if gap >= 0 else -4.3) + pace if abs(q.x + (4.3 if gap >= 0 else -4.3) - C[mine]) < 5.6 else C[mine] + (4.6 if gap >= 0 else -4.6) + pace, .3); return
        if free and not (q.note == 'A2' and c != 'spent'):
            s_ = 1 if gap >= 0 else -1; s_ = -s_ if not h.ground and abs(q.x + s_ * 2.35 - C[q.side]) > 6. else s_; to(q.x + s_ * 2.35, .3); near = abs(gap) < 3.1; up = h.y - q.y()
            if near and abs(h.vx) < 9 or near and not h.ground:
                if abs(gap) < 2.9 and h.face != -s_ and h.ground: h.want = -s_
                if up > 1.9 and abs(gap) < 2.3 and h.vy < 0 and not getattr(s, 'down', 0):
                    to(q.x, .4)
                    if up < 5.6 and h.hit(t, True): s.down = 1
                elif up < 4.2 and h.face == -s_: h.hit(t)
                elif up < 5.5 and getattr(s, 'down', 0): h.want = -s_
            elif up > 2.5: to(q.x, .4)
            return
        if c in ('draw', 'draw_short', 'draw_turn'):
            if 'late' in plan and h.safe < -3: return
            if left < (.19 if q.nth < 2 else .13) and h.ground and abs(gap) < 12: h.jump(); s.aim = C[mine] + 4.3 * q.face - q.face * 2.4; s.lastone = q.note in ('B', 'A2') or q.nth >= dict(B2=2, B3=3).get(q.note, 9); s.up = t; s.cut = .085
            if q.note == 'B3' and q.nth == 1 and h.ev[-1:] == ['jump']: s.lastone = True; s.cut = .085 if c == 'draw_short' else .24
            if not h.ground: to(getattr(s, 'aim', h.x), .4)
            elif abs(gap) < 3.: to(q.x + (3.9 if gap > 0 else -3.9))
            return
        if c in ('scoop', 'brake'):
            if not h.ground: to(getattr(s, 'aim', h.x), .4)
            return
        if c.startswith('peck'):
            if 'late' in plan and h.safe < -3: return
            edge = C[mine] + (6. if gap > 0 else -6.)
            if c in ('peck_draw', 'peck_next', 'peck_next_b', 'peck_turn'):
                if h.ground and left < .1 and abs(gap) < 9: h.jump(); s.over = -1 if gap > 0 else 1
                elif h.ground and abs(gap) < 9: to(edge)
            if not h.ground: to(q.x + getattr(s, 'over', 0) * 2.6, .3)
            return
        if c in ('hop_tell', 'hop', 'hop_land'):
            if c == 'hop': s.dir = 1 if h.x < C[mine] else -1; to(h.x + s.dir * 4)
            return
        d = 5.; s_ = 1 if gap >= 0 else -1; X = q.x + s_ * d; X = X if abs(X - C[mine]) < 5.9 else C[mine] + np.sign(X - C[mine]) * 5.7
        if c not in ('back', 'back_turn'): to(X if mine == q.side else C[mine] + (3 if mine == 0 else -3), .6)
class Fight:
    def __init__(s, old=False, lists=None, x=140.5, hpmax=50., life=100.):
        s.sc = Pans(); s.log = []; s.h = Hero(s.sc, x, 57.); s.h.life = life; s.she = She(s.sc, s.h, s.log, old); s.old = old; s.fr = []; s.hpmax = s.left = hpmax; s.blows = []; s.hits = []; s.thresh = []
        if old: s.sc.w = 4.; s.sc.at = s.sc.want()
        else: s.sc.at = s.sc.want()
        for _ in range(60): s.sc.him = 1 if old else 0; s.sc.step()
        s.h.on = 1 if old else 0; s.h.y = s.sc.top(s.h.on); she = s.she; g = she.oldfight() if old else she.fight(lists); man = Man(s.h, she); who = {k: PV.New(SH[k], LAYERS) for k in SH}; cur = None; t = 0.; acc = 0.; frozen = 0; fx = []; prev = None; lastland = 0
        while True:
            she.t = t
            if not old and she.hp <= 0 and not she.over: g = she.end(); she.box = None; she.soft = 1.; she.mark = None      # Die() stops whatever she was doing
            try: next(g)
            except StopIteration: break
            h = s.h; h.ev = h.ev if prev == 'keep' else []; h.safe -= DT; h.busy -= DT; man.act(t); acc += DT; n = 0; ox, oy = h.x, h.y
            while acc >= .02 - 1e-9: acc -= .02; s.sc.step(); ox, oy = h.x, h.y; h.step()
            if h.want and h.busy <= 0 and h.stun <= 0: h.face = h.want
            T = h.tier(); hitnow = 0
            if 'hit' in h.ev or 'down' in h.ev:
                s.log.append((t, 'hero swing', round(h.x, 2))); dx, up = she.x - h.x, h.y - she.y(); dn = 'down' in h.ev
                if she.seen and she.stands and abs(dx) < 3.5 and -1.5 < up < 6.3 and (dn or dx * h.face > -.6) and not she.over:
                    d = DMG[T] * she.soft; s.left -= d; she.hp = s.left / s.hpmax; she.hurt = t; s.blows.append((t, T, d, she.clip, she.crossed if hasattr(she, 'crossed') else False)); s.log.append((t, f'hero hit {d:g}', round(she.x, 2))); hitnow = round(PAUSE[T] * FPS); hx = h.x + .6 * np.sign(dx) * min(abs(dx), 2); fx.append((t, dict(whole='Hit', warm='HitWarm', hot='HitHot')[T], 'hit', she.x - np.sign(dx) * 1.1, max(she.y() + 1.6, min(she.y() + 3.2, h.y + 1.1)), h.face, 1)); s.log.append((t, 'hitstop', hitnow / FPS))
                    if dn: h.vy = 15.
            if she.box and h.safe <= 0 and not she.over:
                k, lf = she.box; b = (-2.5, 2.5, 0, 2.4) if k == 'land' else SWEEP; a0, a1 = sorted((she.x + b[0] * she.face, she.x + b[1] * she.face)); f = she.y()
                if a0 - .33 < h.x < a1 + .33 and f + b[2] < h.y + 1.48 and h.y < f + b[3]:
                    h.life -= 20 if k == 'land' else 16; h.safe = 1.; h.stun = .22; h.vx = 9. * (1 if h.x > she.x else -1); h.vy = 9.; h.ground = False; h.on = -1; h.ev.append('hurt'); hitnow = 4; s.hits.append((t, k)); s.log.append((t, 'hero hurt', round(h.x, 2))); she.shake(.2, 2.)
            if she.box: she.box = (she.box[0], she.box[1] - DT) if she.box[1] - DT > 0 else None
            if 'jump' in h.ev: s.log.append((t, 'hero jump', round(h.x, 2)))
            if 'land' in h.ev: s.log.append((t, 'hero land on ' + ('left pan', 'right pan', 'tray', 'tray', 'net')[h.on], round(h.x, 2)))
            q = dict(x=ox + (h.x - ox) * acc / .02, y=h.y if h.ground else oy + (h.y - oy) * acc / .02, vx=h.vx, vy=h.vy, ground=h.ground, dash=False, face=h.face, want=h.want, ev=list(h.ev), weapon='', wall=False, glide=False, kneel=getattr(h, 'heal', 0) > 0, dead=False)
            T = h.tier(); P_ = who['whole']; P_.sh = SH[T].m; n0 = len(P_.fx); pics, face = P_.go(q, DT); fx += [(t, 'HeroDust', p[0], p[1], p[2], p[3], 0) for p in P_.fx[n0:]]; h.ev = []
            st = dict(t=t, she=(she.pic(), she.x, she.y(), she.face, she.seen), sq=tuple(she.squash), mark=she.mark, eye=getattr(she, 'eye', None), net=getattr(she, 'net', None), pans=(s.sc.top(0), s.sc.top(1)), hero=(pics, face, q['x'], q['y']), fl=s.sc.top(h.on) if h.on in (0, 1) else None, life=h.life, hp=max(0, s.left / s.hpmax), note='hop' if she.note == 'B3' and getattr(she, 'hopped', False) else she.note, clip=she.clip, say=she.say, cap=she.cap, part=she.part, T=T, flash=h.safe > 0 and int(t * 14) % 2, speed=abs(h.vx) + abs(h.vy) * (not h.ground), flesh=t - she.hurt < .06 and not she.clip.startswith('count'))
            for i in range(2): z = she.squash[i]; she.squash[i] = z + float(np.clip(1 - z, -1.8 * DT, 1.8 * DT))
            she.ct += DT
            for _ in range(1 + hitnow): s.fr.append(st)
            t += DT
        s.fx = fx; s.sfx = she.fx; s.trail = she.trail; s.end = t
SPARK = EYE = NET = None      # EYE, NET: set by weigher_mind.py
def arts():
    global SH, LAYERS, FX, BG, PANP, ROPES_, ROPE, SHADOW, IRON, GATE
    im = lambda n: Image.open(FX_ + n + '.png').convert('RGBA'); SH = {k: Sheet(f'{OUTD}/{v}.png', f'{OUTD}/{v}.json') for k, v in dict(whole='Hero', warm='HeroWarm', hot='HeroHot').items()}; LAYERS = json.load(open(OUTD + '/layers.json'))
    import preview_tiers as PT; FX = PT.FX; PANP, ROPES_, ROPE, SHADOW, IRON, GATE = map(im, ('pan', 'pan_ropes', 'rope', 'her_shadow', 'iron', 'gate'))
    BG = im('back_0').convert('RGB').crop((0, 60, 640, 420)); a = im('back_1'); BG.paste(a, (-250, 20), a); a = im('back_2'); BG.paste(a, (-480, 10), a); b = im('branch_2'); BG.paste(b, (-64, sy(72)), b); z = im('branch_1'); BG.paste(z, (-64 - 1024, sy(72)), z)
    for x in (133.2, 170.8): BG.paste(GATE, (sx(x) - 10, sy(69.6)), GATE)
    n = im('strip_net') if os.path.exists(FX_ + 'strip_net.png') else None; t = im('tray')
    for i in range(0, 0 if NET else 608, 24): u = (i + 12) / 608; BG.paste(n, (sx(133) + i, sy(50.5 - 2.6 * 4 * u * (1 - u))), n)
    for x in (134.6, 169.4): BG.paste(t, (sx(x) - 26, sy(55.8) - 60), t)
def fade(im, k): a = np.array(im); a[..., 3] = (a[..., 3] * k).astype('u1'); return Image.fromarray(a)
def her(v, n, x, y, f, sq=(1, 1), k=1., old=False, white=False):
    g = (OLDP if old else NEW)[n]; g = g if f > 0 else g.transpose(0); px = PX if f > 0 else CW - 1 - PX
    if white: a = np.array(g); a[..., :3] = np.where(a[..., 3:] > 0, (a[..., :3] * .45 + np.array((255, 236, 205)) * .55), 0); g = Image.fromarray(a.astype('u1'))
    w_, h_ = (round(CW * sq[0]), round(CH * sq[1])); X0, Y0 = sx(x) - round(px * sq[0]), sy(y) - round((PY - 0) * sq[1])
    if sq != (1, 1) and (w_, h_) != (CW, CH): g = g.resize((w_, h_), 0)
    g = fade(g, k) if k < 1 else g; v.alpha_composite(g, (max(0, X0), max(0, Y0)), (max(0, -X0), max(0, -Y0))) if X0 < VW and Y0 < VH and X0 + w_ > 0 and Y0 + h_ > 0 and -Y0 < h_ else None
F26 = ImageFont.load_default(36); F20 = ImageFont.load_default(20); F34 = ImageFont.load_default(34); F22 = ImageFont.load_default(24)
def picture(s, i, top=''):
    top, _, dim = top.partition('|')
    st = s.fr[i]; t = st['t']; v = BG.copy().convert('RGBA'); NET and NET(v, st); sh = [(a, b, c) for n, a, b, c in [q for q in s.sfx if q[0] == 'shake'] if a <= t < a + b]
    for k in (0, 1):
        y = st['pans'][k]; c = Pans.C[k]; X0, Y0 = sx(c), sy(y); h = sy(y + 6) - sy(69.7)
        if h > 0: r = ROPE.resize((2, 16)); [v.paste(r, (X0 - 1, sy(69.7) + j), r) for j in range(0, h + 2, 16) if j < h]
        v.paste(ROPES_, (X0 - 110, Y0 - 98), ROPES_)
    def fx(layer):
        for a, S_, m, x, y, f, l in s.fx:
            if l != layer or not a <= t < a + .6: continue
            u = t - a
            for c in FX[S_][m]:
                if u < c[3]: z = c[0] if f > 0 else c[0].transpose(0); p = (sx(x) + (c[1] if f > 0 else 1 - c[1] - z.width), sy(y) + c[2]); -60 < p[0] < 640 and -60 < p[1] < 360 and v.paste(z, p, z); break
                u -= c[3]
    n, x, y, f, seen = st['she']
    for a, b, tx, ty, tf in s.trail:
        if 0 < t - a < .17: her(v, b, tx, ty, tf, k=.45 * (1 - (t - a) / .17), old=s.old)
    for q in s.sfx:
        if q[0] == 'iron' and t >= q[1]:
            u = min(1, (t - q[1]) / .45); Y = q[3] + (st['pans'][q[5]] - q[3]) * u + 4 * 5.5 * u * (1 - u); X_ = q[2] + (q[4] - q[2]) * u; g = IRON.rotate(-360 * u * np.sign(q[4] - q[2]), 0) if u < 1 else IRON; v.paste(g, (sx(X_) - 12, sy(Y) - 22), g)
    if seen: her(v, n, x, y, f, st['sq'], old=s.old, white=st['flesh'])
    for q in s.sfx:
        if q[0] == 'irons' and q[1] <= t < q[1] + .77 and seen and not s.old: g = IRS[f'irons_{q[2]}_{int((t - q[1]) * 1000 / IJ["ms"])}']; g = g if f > 0 else g.transpose(0); bx, by = J['belt'][n]; v.alpha_composite(g, (sx(x) + (bx - PX) * f - 56, sy(y) + by - PY - 56))
    for k in (0, 1): v.paste(PANP, (sx(Pans.C[k]) - 110, sy(st['pans'][k])), PANP)
    if st['mark']: m = st['mark']; yy_ = st['pans'][s.she.sc.sideof(m[0])]; z = fade(SHADOW, m[1]); w_ = 80 if m[2] else 64; z = z.resize((w_, 8), 0); v.alpha_composite(z, (sx(m[0]) - w_ // 2, sy(yy_ + .1) - 3))
    if st['eye']: EYE(v, st, s)
    fx(0); pics, face, hx, hy = st['hero']
    if not st['flash']: put(v, pics, face, sx(hx), sy(hy) - 1)
    fx(1)
    for q in s.sfx:
        if q[0].startswith('straw') and q[1] <= t:
            u = (t - q[1]) * 1000
            for nm, ms in zip(SJ['names'], SJ['ms']):
                if not nm.startswith(q[0]): continue
                if u < ms: g = STR[nm]; g = g if q[4] > 0 else g.transpose(0); v.alpha_composite(g, (max(0, sx(q[2]) - 72), max(0, sy(st['pans'][q[3]]) - 66))); break
                u -= ms
    v = v.convert('RGB')
    if sh: a, b, c = sh[-1]; k = c * (1 - (t - a) / b) * 1.1; v = ImageChops.offset(v, int(round(k * np.sin(t * 95))), int(round(k * np.cos(t * 120))))
    d = ImageDraw.Draw(v); d.rectangle((0, 0, 639, 15), fill=(16, 12, 20)); o = v.resize((1920, 1080), 0); d = ImageDraw.Draw(o)
    d.rectangle((560, 22, 1360, 36), fill=(48, 38, 50)); d.rectangle((560, 22, 560 + 800 * st['hp'], 36), fill=(214, 92, 58)); [d.rectangle((560 + 800 * k - 1, 18, 560 + 800 * k + 1, 40), fill=(240, 220, 180)) for k in (.68, .34)]
    d.rectangle((24, 22, 324, 36), fill=(48, 38, 50)); d.rectangle((24, 22, 24 + 3 * max(0, st['life']), 36), fill=(250, 176, 74)); d.text((1390, 4), top, fill=(250, 236, 205), font=F26)
    if st['note'] and not s.old: d.text((24, 52), NAMES.get(st['note'], st['note']) + f'   part {st["part"]}', fill=(250, 236, 205), font=F26, stroke_width=3, stroke_fill=(16, 12, 20))
    if t - st['cap'][0] < 1.9 and st['cap'][1]: w_ = d.textlength(st['cap'][1], font=F22); d.text((960 - w_ / 2, 1030), st['cap'][1], fill=(255, 226, 150), font=F22, stroke_width=3, stroke_fill=(16, 12, 20))
    if st['say']: w_ = d.textlength(st['say'], font=F34); d.text((960 - w_ / 2, 130), st['say'], fill=(255, 244, 220), font=F34, stroke_width=4, stroke_fill=(16, 12, 20))
    return o.point(lambda v: int(v * (.12 if dim == '1' else .5))) if dim else o
from PIL import ImageChops
NAMES = dict(hop='B3  hop, two sweeps', A='A  the Fall', B='B  sweep', A2='A2  Fall, sweep', B2='B2  sweep, sweep back', C='C  three pecks', A3='A3  Fall, Fall', B3='B3  three sweeps', C3='C3  pecks, Fall')
PLANS = dict(falls=['cross', 'cross', 'perch', 'perch', 'left', 'left'], answers=['fool', 'stay', 'right'], C32='hold', B32='hold', B21='extra', B22='extra', A5='extra', A33='hold', C33='hold', B33='late hold', C34='hold', B34='hold'); LIFE = 135.; HIS = 64.; OLD = 360
def both(): arts(); return Fight(True, x=158., hpmax=125.), Fight(False, PLANS, hpmax=LIFE, life=HIS)
def kept(b):                                            # two pairs of strings of part 3 are cut out of the film, between two strings: the fight itself is not shortened
    T = [(t, w) for t, w, _ in b.log if w.startswith('string ') and w != 'string over']; A3 = [i for i, (t, w) in enumerate(T) if w == 'string A3'][1:]; cut = [(T[i - 2][0], T[i][0]) for i in A3 if i - 2 >= 0]
    return [(i, next((k for k in (1, 2) if any(abs(f['t'] - u) < k * .07 for c in cut for u in c)), 0)) for i, f in enumerate(b.fr) if not any(u - 1e-6 <= f['t'] < v - 1e-6 for u, v in cut)], cut
def seconds(a, b): return [(a, i, 'BEFORE, part 1') for i in range(min(len(a.fr), OLD))] + [(b, i, 'AFTER' + (f'|{k}' if k else '')) for i, k in kept(b)[0]]
def events(a, b):                                       # in seconds of the film: hit pauses are in
    o = []; shift = min(len(a.fr), OLD) / 60; firsts = {}
    for n, (i, _) in enumerate(kept(b)[0]): firsts.setdefault(round(b.fr[i]['t'] * 60), (n, i))
    for t, w_, x in b.log:
        q = firsts.get(round(t * 60))
        if q: o.append(dict(t=round(shift + q[0] / 60, 3), what=w_, x=x, part=b.fr[q[1]]['part'], clip=b.fr[q[1]]['clip'], on_film=True))
    return o
def measure(f, until=None):                            # what the owner complained of, in numbers. Until she is beaten
    F = [q for q in f.fr if q['clip'] not in ('back', 'back_turn', 'dead', 'light', 'lightly')]; n = len(F); gone = sum(q['she'][2] > 72.1 or not q['she'][4] for q in F); best = run_ = 0; held = worst = 0; lp = None; hold100 = 0; gr = gb = 0
    for q in F:
        c = q['clip'].replace('old ', ''); g = q['she'][2] > 72.1 or not q['she'][4]; busy = c not in ('idle', 'lift', 'spent', 'stuck', 'stuck_long', 'free') or q['mark'] is not None; still = not busy and q['speed'] < 2 and not any('strike' in str(z) or 0 for z in ()) and len(q['hero'][0]) < 2
        run_ = run_ + 1 if still else 0; best = max(best, run_); gr = gr + 1 if g else 0; gb = max(gb, gr); k = (q['she'][0], g); held = held + 1 if k == lp and not g else 1; lp = k; worst = max(worst, held); hold100 += held > 6 and not g
    print(f"   {n / 60:.1f} s: nobody moves, strikes or threatens for at most {best / 60:.2f} s; out of the picture {100 * gone / n:.0f} %, longest {gb / 60:.2f} s; her longest single picture {worst / 60:.2f} s; she stands in a picture older than .1 s for {100 * hold100 / n:.0f} % of the time")
if __name__ == '__main__':
    a, b = both(); R_ = seconds(a, b)
    if sys.argv[1] == 'sim':
        print('old:'); measure(a); print('new:'); measure(b); json.dump(dict(about='weigher_fight.mp4, seconds of the film; x in units of the world (the picture shows 132 to 172); 0-6 s is the old fight, without events', events=events(a, b)), open(F_ + '/weigher_events.json', 'w'), indent=0)
        print('cut out of the film:', kept(b)[1]); print('film', len(R_) / 60, 's; new fight', len(b.fr) / 60, '; old', len(a.fr) / 60); print('blows', len(b.blows), 'dealt', sum(q[2] for q in b.blows), 'left', b.left, '| he is hit', b.hits, 'life', b.h.life)
        for q in b.log:
            if q[1].startswith(('string', 'part', 'ANSWER', 'counts', 'fooled', 'he fell', 'hero hit', 'hero hurt', 'pan rise', 'dead', 'gone', 'land')) or 'v' in sys.argv: print(f'  {q[0]:6.2f} {q[1]} {q[2]}', end=';' if not q[1].startswith('string') else '\n')
    elif sys.argv[1] == 'strip':
        t0, t1, st = map(float, sys.argv[2:5]); I = [min(len(R_) - 1, int(round(u * 60))) for u in np.arange(t0, t1, st)]; cols = 5; o = Image.new('RGB', (cols * 384, -(-len(I) // cols) * 216))
        for k, i in enumerate(I): z = picture(R_[i][0], R_[i][1], R_[i][2]).resize((384, 216), Image.BOX); ImageDraw.Draw(z).text((4, 190), f'{i / 60:.2f} {R_[i][0].fr[R_[i][1]]["clip"]}', fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0)); o.paste(z, (k % cols * 384, k // cols * 216))
        o.save(sys.argv[5])
    elif sys.argv[1] == 'zoom':                             # near her, every STEP seconds
        t0, t1, st = map(float, sys.argv[2:5]); I = [min(len(R_) - 1, int(round(u * 60))) for u in np.arange(t0, t1, st)]; cols = 7; o = Image.new('RGB', (cols * 270, -(-len(I) // cols) * 200))
        for k, i in enumerate(I):
            f, n, w_ = R_[i]; q = f.fr[n]; X_ = (sx(q['she'][1]) + sx(q['hero'][2])) // 2; Y_ = sy(min(q['she'][2], q['pans'][f.she.sc.sideof(q['she'][1])] + 2)) - 50; X_ = min(505, max(135, X_)); Y_ = min(260, max(100, Y_)); z = picture(f, n, '').resize((640, 360), 0).crop((X_ - 135, Y_ - 100, X_ + 135, Y_ + 100)); ImageDraw.Draw(z).text((4, 186), f'{i / 60:.2f} {q["clip"]}', fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0)); o.paste(z, (k % cols * 270, k // cols * 200))
        o.save(sys.argv[5])
    elif sys.argv[1] == 'part':
        i, n = int(sys.argv[2]), int(sys.argv[3]); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-threads', '1', '-pix_fmt', 'yuv420p', sys.argv[4]], stdin=subprocess.PIPE)
        for q, k, w_ in R_[len(R_) * i // n:len(R_) * (i + 1) // n]: p.stdin.write(picture(q, k, w_).tobytes())
        p.stdin.close(); p.wait()
