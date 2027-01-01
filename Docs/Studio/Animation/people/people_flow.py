# The five people of the town, moving. Dima's pictures stay as they are at the head of each sheet; what is new comes after them in the same cells.
#   python3 people_flow.py [Name ...]          -> people/<Name>.png, .json and Clips_people.json (all five)
#   python3 people_flow.py look Name clip ...  -> /tmp/t/pl.png, every picture of these clips, big
import json, sys, os, functools; import people_draw as D; import numpy as np
from PIL import Image
from people_draw import L, HERE, DIMA
EASE = dict(go=lambda t: t * t * (3 - 2 * t), out=lambda t: 1 - (1 - t) ** 2, in_=lambda t: t * t, line=lambda t: t, snap=lambda t: 1 - (1 - t) ** 3)
CLIPS = {}
class Film:                                              # poses, held and travelled between; every time in thousandths
    def __init__(s, fn, **rest): s.fn, s.p, s.fr, s.ev, s.cut = fn, dict(rest), [], [], []
    def t(s): return sum(m for _, m in s.fr)
    def hold(s, ms, **k): s.p.update(k); s.fr.append((dict(s.p), ms)); return s
    def to(s, n, ms, ease='go', **k):                    # n pictures, the last one is the pose itself
        a = dict(s.p); b = {**a, **k}
        for i in range(1, n + 1): s.fr.append(({q: L(a[q], b[q], EASE[ease](i / n)) if i < n else b[q] for q in b}, ms))
        s.p = b; return s
    def on(s, sound, note=''): s.ev.append(dict(ms=s.t(), frame=len(s.fr), sound=sound, note=note)); return s         # the sound starts with the next picture
    def free(s, pre=''): s.cut.append((len(s.fr), pre)); return s       # before this picture he may break off and listen
    def back(s, n=None): a = s.fr[:-1][::-1]; s.fr += a if n is None else a[:n]; return s
def clip(who, name, f, loop, **more): CLIPS.setdefault(who, {})[name] = dict(film=f, loop=loop, **more)
# ------------------------------------------------ the Old Bird
def oldbird():
    H = D.heron; ice = dict(head=(6.5, 26.5), ha=-62, neck=((5.5, 21),), frost=1., look='shut', r=-3, plume=((-3, -1), (-7, -5)), bend=.8, jaw=0., claw=(3, 1.5), ash=0., breath=0.); low = dict(head=(8.2, 24), ha=-72, neck=((6.6, 20),), bend=1.5); near = dict(head=(8.6, 22.6), ha=-66, neck=((7.2, 19.6),), bend=2.)
    f = Film(H, **ice).free().hold(1500).to(3, 110, **low).hold(420)
    def rake(f, there):                                  # there: pull the ash to her; else push it away again
        f.to(2, 90, 'out', claw=(5, 7.6)).hold(120)       # out of the ash, and a moment in the air
        f.to(2, 80, claw=(12, 6.4) if there else (4, 6)).hold(130).to(1, 60, claw=(12, 2.6) if there else (3.4, 4.)).on('HabitAsh', 'the claw goes through the ash')
        return f.to(5, 80, 'go', claw=(5.4, 3) if there else (10.4, 2.6), ash=1. if there else 0.).hold(160).to(2, 90, claw=(5, 7) if there else (8, 6.4)).hold(150).to(2, 70, claw=(3, 1.5))
    rake(f, 1).to(3, 130, **near).hold(1700).to(1, 120, head=(8.8, 23), ha=-62).hold(700).to(4, 140, **{k: ice[k] for k in ('head', 'ha', 'neck', 'bend')}).hold(2600, ash=1.).to(3, 110, **low).hold(300)
    rake(f, 0).hold(260); f.to(2, 110, **near).hold(1100).to(4, 150, **{k: ice[k] for k in ('head', 'ha', 'neck', 'bend')}).free().hold(1000); clip('OldBird', 'habit', f, True, rest='frozen')
    ear = dict(head=(8.8, 28.6), ha=-30, neck=((6.8, 22.6),), r=-3, bend=.8)
    def listen(w0, ear, who, pre, ahead, **say):
        f = Film(H, **w0).to(3, 80, 'go', **{k: v for k, v in ear.items() if k != 'look'}).hold(90, look='open'); e = dict(f.p); clip(who, pre + 'listen' + ahead, f, False); g = Film(f.fn, **{**w0, **{k: v for k, v in ear.items() if k != 'look'}, 'look': 'open'}); g.to(1, 90, look='shut').to(3, 90, 'go', **{k: w0[k] for k in ear if k != 'look'}); clip(who, pre + 'resume' + ahead, g, False)
        w = Film(H, **e).hold(1900).to(1, 220, breath=.7).hold(700, breath=.7).to(1, 200, breath=0.).hold(900).hold(90, look='shut').hold(2300, look='open').hold(90, look='shut').hold(140, look='open').hold(80, look='shut').to(1, 260, look='open', breath=.7).hold(600).to(1, 200, breath=0.); clip(who, pre + 'wait' + ahead, w, True)
        h, a = e['head'], e['ha']; s = 1 if e.get('d', 1) > 0 else -1; t = Film(H, **e).hold(90, jaw=1., head=(h[0] + .3 * s, h[1] + .6), ha=a + 4).hold(80, jaw=.5).hold(120, jaw=0., head=h, ha=a).hold(90, jaw=.6, head=(h[0] + .5 * s, h[1] - .5), ha=a - 5).hold(150, jaw=0.).hold(80, jaw=1., head=h, ha=a).hold(210, jaw=0.); clip(who, pre + 'talk' + ahead, t, True)
    listen(ice, ear, 'OldBird', '', '')
    # the fire catches at 0. She does not look at him and not at it: the frost runs off her, the head goes up and round to one light far off, high, behind her. That look is the goal of the game, so it has the longest hold
    c = {k: v for k, v in ice.items() if k not in ('frost', 'claw', 'ash')}; f = Film(D.thawing, **c, melt=0., warm=0., ruffle=0., d=1).on('Ignite', 'the hearth catches').hold(110).hold(60, breath=.5).on('BirdFeathers', 'the frost runs off; short, .6 s is enough')
    for m, r, b in ((.16, .9, .5), (.32, .2, .1), (.48, 1., .6), (.64, .3, .2), (.8, .8, .5)): f.hold(60, melt=m, ruffle=r, breath=b)
    f.to(2, 60, 'go', melt=1., ruffle=0., breath=1.2, head=(8, 29), ha=-34, neck=((6.8, 22.6), (7.4, 25.6)), r=-2.).hold(60, look='open')
    far = dict(head=(2.6, 29.6), ha=40, d=-1, neck=((7.4, 24.4), (5.8, 28.4)), plume=((-3, -4), (-5, -9)), bend=-.4, r=-.5)
    f.to(1, 60, head=(6.4, 31), ha=-6, d=.7, neck=((7.4, 24.4), (7, 28.6)), breath=1., bend=.2, r=-1.2).to(1, 60, head=(4.6, 31), ha=18, d=-.7).to(2, 60, 'out', **far, breath=.8).on('', 'she has found the light. No sound: the wind, or one note of the tune of the fire').hold(160, look='lit').to(1, 120, breath=0.).hold(480).hold(80, look='shut').hold(180, look='lit')
    him = dict(head=(8.4, 32.4), ha=-8, d=1, neck=((7.6, 24.6), (5, 28.6)), plume=((-4, -2), (-7, -6)), bend=.2, r=-1.)
    f.to(1, 60, head=(5, 31.4), ha=10, d=-.7, look='open').to(1, 60, head=(6.6, 32), ha=-2, d=.7).to(1, 70, **him).on('', 'the words may appear from here'); f.hold(200); clip('OldBird', 'thaw', f, False, start='frozen', end='told_wait', note='0 is the moment the fire catches. From the look at the light on she is turned away from him; do not flip her')
    told = {**dict(f.p), 'look': 'open', 'breath': 0.}; told = {k: v for k, v in told.items() if k not in ('melt', 'warm', 'ruffle')}; told['frost'] = 0.
    t = Film(H, **told); h, a = told['head'], told['ha']; t.hold(90, jaw=1., head=(h[0] + .3, h[1] + .6), ha=a + 4).hold(80, jaw=.5).hold(120, jaw=0., head=h, ha=a).hold(90, jaw=.6, head=(h[0] + .5, h[1] - .5), ha=a - 5).hold(150, jaw=0.).hold(80, jaw=1., head=h, ha=a).hold(210, jaw=0.); clip('OldBird', 'told_talk', t, True)
    clip('OldBird', 'told_wait', Film(H, **told).hold(1700).to(1, 220, breath=.7).hold(700).to(1, 200, breath=0.).hold(900).hold(90, look='shut').hold(1900, look='open'), True)
    warm = dict(head=(8, 30), ha=-12, neck=((8, 23), (4.6, 26)), frost=0., look='shut', hands=((13, 14), (15, 18)), r=-2, plume=((-3, -2), (-6, -6)), bend=.5, palm=0., breath=0., jaw=0., d=1)
    g = Film(H, **{**warm, **told, 'hands': ((7.5, 15), (7.5, 18)), 'palm': 0.}).hold(90, look='shut').to(6, 90, **{k: v for k, v in warm.items() if k != 'look'}).hold(200); clip('OldBird', 'to_warm', g, False, start='told_wait', end='warm')
    f = Film(H, **warm).free().hold(1900).to(1, 200, breath=.8).hold(800).to(1, 200, breath=0.).free().hold(1200)
    f.to(3, 100, hands=((12, 15.6), (13, 17.6)), palm=1.).on('HabitWarm', 'optional, very soft: dry palms. No file yet')                     # she rubs them, twice and a half, and holds them out again
    for i in range(5): f.hold(110, hands=((12.4, 16.4), (12.8, 17)) if i % 2 else ((12, 15), (13.2, 18.2)))
    f.to(3, 110, hands=((13.6, 13.4), (15.6, 17.4)), palm=0.).free().hold(2500).to(2, 160, head=(8.4, 28.8), ha=-20, hands=((13.6, 13), (15.6, 16.6))).hold(1300).to(1, 200, breath=.8).hold(600).to(3, 130, breath=0., head=(8, 30), ha=-12, hands=((13, 14), (15, 18))).free().hold(900); clip('OldBird', 'warm_habit', f, True, rest='warm')
    listen(warm, dict(head=(8, 32), ha=-4, neck=((8, 24), (4.6, 28)), hands=((12, 13), (13.6, 16.4))), 'OldBird', 'warm_', ''); listen(warm, dict(head=(5, 32), ha=-8, neck=((7.4, 24), (5.4, 28)), d=-1, hands=((12, 13), (13.6, 16.4))), 'OldBird', 'warm_', '_back')
# ------------------------------------------------ the rest: one habit, and how each of them hears
def hears(who, fn, rest, ear, pre='', post='', breath=None, blink=True, words=None, n=3, ms=70, stay=2100):       # settle (once), wait (loop), talk (loop, the head alone), and back to the habit (once)
    def k(d): return {a: b for a, b in d.items() if a != 'look'}
    f = Film(fn, **rest).to(n, ms, 'go', **ear).hold(120); e = dict(f.p); clip(who, pre + 'listen' + post, f, False); clip(who, pre + 'resume' + post, Film(fn, **e).to(n, ms + 20, 'go', **{a: rest[a] for a in ear}).hold(150), False)
    w = Film(fn, **e).hold(stay); b = breath or {}; h = {a: e[a] for a in b}
    if b: w.to(1, 200, **b).hold(620).to(1, 180, **h)
    w.hold(stay * .55)
    if blink: w.hold(90, look='shut').hold(stay * 1.2, look=e.get('look', 'open')).hold(90, look='shut').hold(130, look=e.get('look', 'open')).hold(80, look='shut')
    w.hold(stay * .4, **({'look': e.get('look', 'open')} if blink else {})); clip(who, pre + 'wait' + post, w, True); t = Film(fn, **e)
    for m, q in words: t.hold(m, **{**{a: e[a] for m_, q_ in words for a in q_}, **q})
    clip(who, pre + 'talk' + post, t, True)
def boy():
    B = D.boy_sit; z = ((0, 0), (0, 0)); still = (0,) * 5; s = dict(D.SIT, d=1, jaw=0., up=0., bow=0., feet=z, sway=still, tug=0.); tie = dict(D.TIE)
    f = Film(B, **s).free().hold(1300).to(4, 80, **tie).hold(260).on('HabitStone', 'he draws the knot tight, the stone knocks')
    f.to(2, 60, 'snap', arm=((0, 12.6), (4, 8), (8.6, 2.4)), hand=((8.6, 2), (8, -4)), tug=1., head=(5.4, 14.6), ha=-42, sway=(0, 0, .6, 0, 0)).hold(200).to(1, 80, tug=0., sway=(0, 0, -.8, .4, 0), **{k: tie[k] for k in ('arm', 'hand', 'head', 'ha')}).hold(130)
    f.to(2, 50, 'snap', arm=((0, 12.6), (4, 8.6), (8.8, 3.2)), hand=((8.8, 2.8), (8, -4)), tug=1.3, head=(5.2, 15), ha=-40, sway=(0, 0, .8, 0, 0)).hold(340).to(1, 90, tug=0., sway=(0, 0, -.6, .5, 0), **{k: tie[k] for k in ('arm', 'hand', 'head', 'ha')}).to(4, 90, sway=still, **{k: D.SIT[k] for k in ('arm', 'hand', 'head', 'ha', 'look', 'thin')}).free().hold(1900)
    push = dict(arm=((-3, 12), (-5.6, 6.6), (-2.6, 1.8)), hand=((-2.6, 1.6), (-1, .6)))                # one small hop: he pushes off, his stones do not
    def hop(f, u, wait): 
        f.to(3, 70, **push, head=(4, 16.4), ha=-34, bow=-.4, up=-.8).hold(wait).to(2, 45, 'snap', up=u, head=(4.2, 17.4 + u), ha=-6, bow=.4, feet=((-.4, 1.2), (.6, 1.8)), sway=(-.4, -.2, .2, .3, .6)).hold(110).on('', 'the stones catch him: a soft clack is enough, HabitStone at half volume')
        return f.to(2, 60, 'in_', up=-1., head=(4.8, 16.2), ha=-34, bow=.2, feet=z, sway=(1, .7, .9, 1, 1.2)).to(2, 90, sway=(-.8, -.6, -.7, -.7, -.9), up=-.4).to(2, 110, sway=(.4, .3, .3, .4, .4), up=0., bow=0.)
    hop(f, 2.6, 220).hold(900, sway=still).to(3, 100, **{k: D.SIT[k] for k in ('arm', 'hand', 'head', 'ha')}).free().hold(3100).to(4, 90, **tie).hold(420).on('HabitStone', '').to(2, 55, 'snap', arm=((0, 12.6), (4, 8), (8.6, 2.4)), hand=((8.6, 2), (8, -4)), tug=1., head=(5.4, 14.6), ha=-42, sway=(0, 0, .6, 0, 0)).hold(420).to(1, 80, tug=0., sway=(0, 0, -.8, .4, 0), **{k: tie[k] for k in ('arm', 'hand', 'head', 'ha')}).to(4, 100, sway=still, **{k: D.SIT[k] for k in ('arm', 'hand', 'head', 'ha', 'look', 'thin')}).free().hold(1100); clip('Boy', 'habit', f, True, rest='sit')
    for post, ear in (('', dict(head=(4.8, 18.6), ha=-4)), ('_back', dict(head=(-.6, 19.2), ha=-2, d=-1, bow=-.5))):
        (x, y), a = ear['head'], ear['ha']; hears('Boy', B, s, ear, '', post, dict(up=.7, head=(x, y + .6)), words=((90, dict(jaw=1., head=(x, y + .6))), (80, dict(jaw=.4)), (110, dict()), (80, dict(jaw=1., ha=a - 6)), (170, dict()), (90, dict(jaw=.7, head=(x, y + .6), ha=a + 5)), (200, dict())))
    U = D.boy_up; u = dict(coat=True, hop=0., sink=0., dangle=0., arm=0., flare=0., nod=0., tilt=0., look='open', d=1, jaw=0.)
    for pre, on, top in (('tall_', False, 5.), ('coat_', True, 6.4)):
        v = dict(u, coat=on); f = Film(U, **v).free().hold(1700).to(2, 90, nod=1., tilt=-16).hold(420).to(2, 70, nod=0., tilt=0.).hold(200)
        def jump(f, top, stay):
            f.to(2, 70, sink=2.6, nod=.6, tilt=-8, arm=.25).hold(110).on('BoyHop', 'optional: cloth and a small breath. No file yet').to(1, 40, 'line', sink=-.4, hop=top * .35, arm=.5, tilt=6).to(3, 50, 'out', hop=top, sink=0., arm=1., dangle=1., flare=.5 if on else 0., tilt=10, nod=0.)
            if stay: f.hold(240).to(2, 90, tilt=-16, nod=.8, arm=.8).hold(stay).to(1, 90, tilt=4, arm=1.)        # he looks down: why is he still up here
            f.to(3, 45, 'in_', hop=0., dangle=.2, flare=1.1 if on else 0., arm=.7).on('FootstepWood', 'he lands, light').hold(60, sink=2.4, dangle=0., flare=.3 if on else 0., arm=.4, nod=.6, tilt=-6).hold(80, sink=1.4, arm=.15, flare=0.); return f.to(2, 80, sink=0., nod=0., tilt=0., arm=0.)
        jump(f, top * .5, 0).hold(500).free(); jump(f, top, 560 if on else 0).hold(300).to(2, 80, tilt=12).hold(1100).to(2, 90, tilt=0.).free().hold(2400); clip('Boy', pre + 'habit', f, True, rest=pre[:-1])
        hears('Boy', U, v, dict(tilt=10, nod=-.3), pre, '', dict(nod=-.9), words=((90, dict(jaw=1., nod=-.9)), (80, dict(jaw=.4)), (110, dict()), (80, dict(jaw=1., tilt=3)), (170, dict()), (90, dict(jaw=.7, nod=-.9, tilt=14)), (190, dict())))
def bakerf():
    B = D.baker; s = dict(out=0., d=1, nod=0., tilt=0., lean=0., look='open', jaw=0., ride=0., breath=0.)
    f = Film(B, **s).free().hold(1500).to(2, 90, nod=.9, tilt=-14).hold(520).to(2, 80, nod=0., tilt=0., lean=-.6).to(5, 60, 'go', out=1., lean=2.4, nod=1., tilt=-8).on('HabitLoaf', 'the loaf is set down').hold(90, ride=-.7).hold(420, ride=0.)
    f.to(2, 90, lean=.6, nod=0., tilt=0.).free('out_').hold(700)
    def look(f, d, ms, **k): return f.to(1, 50, d=.7 * (1 if d > 0 else -1), nod=.4).to(1, 60, d=d, nod=0.).hold(ms, **k)
    look(f, -1, 900).hold(90, look='shut').hold(620, look='open'); look(f, 1, 260).free('out_').to(2, 90, tilt=10, nod=-.8, lean=1.4).hold(1500).hold(90, look='shut').hold(500, look='open').to(3, 120, tilt=-16, nod=1.6, lean=.4).hold(820)         # nobody. She waits a little longer than there is reason to
    f.to(4, 100, out=0., lean=-.5, ride=0.).on('', 'she takes it back: no sound, or cloth').hold(300).to(3, 110, nod=0., tilt=0., lean=0.).to(1, 250, breath=1.).hold(300).to(1, 250, breath=0.).free().hold(2700); clip('Baker', 'habit', f, True, rest='loaf_in')
    for pre, o in (('', 0.), ('out_', 1.)):
        for post, e in (('', dict(nod=-.7, tilt=6, d=1)), ('_back', dict(nod=-.7, tilt=6, d=-1))): hears('Baker', B, dict(s, out=o, lean=.6 * o), e, pre, post, dict(breath=1.), words=((100, dict(jaw=1., nod=-1.)), (90, dict(jaw=.3)), (120, dict()), (90, dict(jaw=.9, tilt=-2)), (190, dict()), (90, dict(jaw=.6, nod=-1.2, tilt=8)), (230, dict())))
def ropeman():
    R = D.rope; s = dict(hand=(12.4, 14), lean=0., neck=0., head=(0, 0), ha=0., d=1, jaw=0., slid=0., knee=0., look='open', hip=0.)
    f = Film(R, **s).free().hold(1700).to(3, 110, head=(1., -1.8), ha=-18, lean=1.4).hold(620).to(2, 80, knee=1.6, lean=2.2, hand=(12.8, 12.6), slid=-1.2, head=(.2, -1.6), ha=-6).hold(150).on('HabitRope', 'the pull: fibres under load')
    f.to(2, 60, 'in_', lean=-1., hand=(11.4, 14), slid=.6, knee=2.2, head=(.6, -1), ha=-4).to(5, 80, 'out', lean=-7.2, hip=1.2, hand=(6.8, 16.4), slid=5.6, knee=3.2, head=(1., -1.4), ha=2)
    for i in range(3): f.hold(90, lean=-7.4, hand=(6.4, 16.6), slid=6., look='shut').hold(110, lean=-6.6, hand=(7, 16.2), slid=5.4)                   # his whole back is in it
    f.to(2, 100, lean=-6.2, knee=2., hand=(7, 16), slid=5.2, look='open').hold(260).to(3, 110, head=(2.4, -1.6), ha=-20).hold(1900)                                           # he waits: does anybody pull back
    f.to(2, 110, head=(1.4, -1), ha=-10).hold(300).on('', 'the rope runs back: HabitRope very soft, or nothing').to(8, 90, 'go', lean=0., hand=(12.4, 14), slid=0., knee=.4, hip=0., head=(.6, -.6), ha=-6).to(2, 110, knee=1.2, lean=.8, head=(1.4, -2.4), ha=-14).hold(1100).to(4, 120, **{k: s[k] for k in ('knee', 'lean', 'head', 'ha')}).free().hold(3300); clip('RopeMan', 'habit', f, True, rest='hold')
    e = dict(head=(-2.6, .6), ha=8, d=-1, lean=-.6); h = e['head']; hears('RopeMan', R, s, e, '', '', dict(head=(h[0], h[1] + .9)), words=((100, dict(jaw=1., head=(h[0], h[1] + .7))), (90, dict(jaw=.4)), (130, dict()), (90, dict(jaw=1., ha=2)), (200, dict()), (100, dict(jaw=.6, head=(h[0] - .4, h[1]), ha=12)), (230, dict())), blink=True)
def washerf():
    A = D.washer; s = dict(coat='wring', at_=(12, 16), hands=((9, 15), (12.6, 18.5)), w=1., drip=1, turn=0., lean=0., a=-1.4, side=0., nod=-1.4, wag=0., swing=0., low=0.); f = Film(A, **s).free().hold(900, drip=0)
    for i, m in enumerate((260, 420)): f.on('HabitWring', 'water runs out of the coat').to(2, 70, 'snap', w=1.4, turn=1.4, at_=(12, 18.4), hands=((9.6, 17.4), (12.8, 21)), lean=-.6, a=-1., drip=1).hold(90, drip=2).hold(90, drip=3).hold(m, drip=0).to(2, 90, w=1., turn=0., at_=(12, 16), hands=((9, 15), (12.6, 18.5)), lean=0., a=-1.4)
    f.hold(300); up = dict(hands=((9, 21), (12.4, 27)), lean=0., a=0., nod=1.4, wag=-1.); f.to(3, 75, hands=((9, 18.6), (12.6, 23)), at_=(13, 21), w=1.15, a=-.8, nod=0.)            # up and open
    f.p.update(coat='open', at_=(15, 25.4), swing=2.4); f.fr.append((dict(f.p, hands=((9, 20), (12, 25))), 70)); f.p['hands'] = ((9, 20), (12, 25)); f.to(2, 80, 'out', at_=(16, 28), swing=-1.4, **up).to(2, 100, swing=.7).to(1, 110, swing=0.).free('hold_').hold(1500).to(2, 110, side=8).hold(1300).to(2, 110, side=-7, a=-.6).hold(700).to(3, 130, side=0., a=-2., nod=-1.6).hold(1000)        # clean. She knew
    f.to(3, 85, 'in_', at_=(15.4, 21), hands=((9.4, 17), (13, 20)), lean=1.4, swing=-.8).to(3, 80, 'line', at_=(15, 12), hands=((10, 12), (13, 12)), lean=3.4, a=-2.2, swing=0.).on('HabitWater', 'optional: a small splash. No file yet')
    f.p.update(coat='in', at_=(15, 8), hands=((10.4, 11), (13.6, 8.6))); f.hold(90, low=.6, lean=4.)
    for d, m in ((1.8, 130), (0., 130), (1.8, 130), (.2, 420), (1.6, 140), (0., 900)): f.to(1, 90, low=-d * .5, hands=((10.4, 11 - d * .4), (13.6, 8.6 - d)), lean=4. + d * .4).hold(m)
    f.free('water_').to(1, 90, lean=3.4); f.p.update(coat='wring', at_=(14, 10.6), hands=((10, 12), (13.6, 12.6)), drip=0, w=1.); f.hold(80).to(3, 90, 'go', at_=(12, 16), hands=((9, 15), (12.6, 18.5)), lean=0., a=-1.4, nod=-1.4, wag=0.).hold(120, drip=1).hold(120, drip=2).hold(2100, drip=0); clip('Washer', 'habit', f, True, rest='wring')
    q = dict(s, drip=0); k = ((110, dict(a=-.4, nod=.2)), (100, dict(nod=-.6)), (140, dict()), (100, dict(a=-.4, side=-5)), (210, dict()), (110, dict(nod=.6)), (240, dict()))
    hears('Washer', A, q, dict(a=-.8, side=-9, nod=-.6), words=k, blink=False, breath=dict(a=-.2), n=2, ms=90)                       # her head leaves the work, no more: never her face
    hears('Washer', A, dict(s, coat='open', at_=(16, 28), drip=0, **up), dict(a=-1.2, side=-7, nod=.4), 'hold_', words=((110, dict(a=-.4, nod=.8)), (100, dict(nod=-.2)), (140, dict()), (100, dict(a=-.4, side=-3)), (210, dict()), (240, dict())), blink=False, breath=dict(a=-.6), n=2, ms=90)
    hears('Washer', A, dict(s, coat='in', at_=(15, 8), hands=((10.4, 11), (13.6, 8.6)), lean=4., a=-2.2), dict(a=-1.2, side=-9, nod=-.6, lean=3.), 'water_', words=((110, dict(a=-.4, nod=.2)), (100, dict(nod=-.6)), (140, dict()), (100, dict(a=-.4, side=-5)), (240, dict())), blink=False, breath=dict(a=-.6), n=2, ms=90)
WHO = dict(OldBird=oldbird, Boy=boy, Baker=bakerf, RopeMan=ropeman, Washer=washerf)
# ------------------------------------------------ out
def old(n): j = json.load(open(f'{DIMA}/{n}.json')); im = Image.open(f'{DIMA}/{n}.png').convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; G = np.array([np.asarray(im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))) for i in range(len(j['names']))]); G[G[..., 3] == 0] = 0; return j, G
def shot(fn, p, j): im = D.image(fn(**p)); x0, y0 = 40 - j['px'], 46 - j['py']; b = im.getbbox(); out = b[0] < x0 or b[1] < y0 or b[2] > x0 + j['cw'] or b[3] > y0 + j['ch']; return np.asarray(im.crop((x0, y0, x0 + j['cw'], y0 + j['ch']))), (b[0] - x0, b[1] - y0, x0 + j['cw'] - b[2], y0 + j['ch'] - b[3]) if out else None
def put_out(who):
    WHO[who](); j, G = old(who); hers = {k[1]: v for k, v in D.hers().items() if k[0] == who}
    for i, n in enumerate(j['names']): a, _ = shot(lambda: hers[n], {}, j); assert (a == G[i]).all(), (who, n, 'my strings at rest do not give her picture')
    names, pics, seen, book, cuts = list(j['names']), list(G), {g.tobytes(): n for g, n in zip(G, j['names'])}, [], {}
    for name, c in CLIPS[who].items():
        f = c['film']; fr = []; k = 0
        for p, ms in f.fr:
            a, out = shot(f.fn, p, j); out and cuts.setdefault(name, []).append(out); key = a.tobytes()
            if key not in seen: seen[key] = f'{name}_{k}'; names.append(f'{name}_{k}'); pics.append(a); k += 1
            n = seen[key]; ms = int(round(ms / 10) * 10); fr.append([n, ms])
        ev = [dict(ms=sum(m for _, m in fr[:e['frame']]), picture=fr[min(e['frame'], len(fr) - 1)][0], **{q: e[q] for q in ('sound', 'note')}) for e in f.ev]; free = [dict(ms=sum(m for _, m in fr[:q]), then=q_ + 'listen') for q, q_ in f.cut]; free = [{**q, 'then': ('warm_' if name == 'warm_habit' else name[:-5] if name in ('tall_habit', 'coat_habit') else '') + q['then']} for q in free]; l = []
        for q in fr: l.append(list(q)) if not l or l[-1][0] != q[0] else l[-1].__setitem__(1, l[-1][1] + q[1])
        t = np.cumsum([0] + [q[1] for q in l]); free = [dict(ms=int(t[i]), until=int(t[i + 1]), then=q['then']) for q in free for i in [int(np.searchsorted(t, q['ms'], 'right')) - 1]]
        book.append(dict(sheet=who, clip=f'{who}/{name}', loop=c['loop'], ms=sum(m for _, m in l), frames=[q[0] for q in l], time=[q[1] for q in l], events=ev, **({'stopAt': free} if free else {}), **{q: v for q, v in c.items() if q not in ('film', 'loop')}))
    cols = max(j['cols'], min(12, len(names))); cols = 12; w, h = j['cw'], j['ch']; o = np.zeros((-(-len(names) // cols) * h, cols * w, 4), np.uint8)
    for i, a in enumerate(pics): o[i // cols * h:i // cols * h + h, i % cols * w:i % cols * w + w] = a
    Image.fromarray(o).save(f'{HERE}/{who}.png', optimize=True); json.dump(dict(cw=w, ch=h, cols=cols, px=j['px'], py=j['py'], names=names), open(f'{HERE}/{who}.json', 'w')); print(who, len(names), 'pictures,', len(names) - len(j['names']), 'new; leaves the cell:', {k: (len(v), np.min(v, 0).tolist()) for k, v in cuts.items()}); return book
def look(who, names, k=5, cols=12):
    WHO[who](); j, _ = old(who); L_ = []
    for n in names:
        last = None
        for p, ms in CLIPS[who][n]['film'].fr:
            a, _ = shot(CLIPS[who][n]['film'].fn, p, j)
            if last is None or a.tobytes() != last: L_.append(a); last = a.tobytes()
    w, h = j['cw'] + 1, j['ch'] + 1; o = Image.new('RGB', (w * cols, h * -(-len(L_) // cols)), (150, 147, 123) if who == 'OldBird' else (200, 150, 110)); [o.paste(Image.fromarray(a), (i % cols * w, i // cols * h), Image.fromarray(a)) for i, a in enumerate(L_)]; o.resize((o.width * k, o.height * k), 0).save('/tmp/t/pl.png'); print(len(L_))
if __name__ == '__main__':
    if sys.argv[1:2] == ['look']: look(sys.argv[2], sys.argv[3:])
    else:
        b = [c for n in WHO for c in put_out(n)]; json.dump(dict(about='frames and time go together: time[i] is how long frames[i] stands, in ms. loop true: round and round. events: ms from the start of the clip, sound is the name in Sound/. stopAt: from `ms` to `until` (one picture) the habit may break off into the clip named in `then`. He comes near in between: run on to the next one, but no picture longer than 45 ms (he hurries to put it down). After listen: wait (loop, same beginning of the name); while a line is being written: talk (loop); when he leaves: resume, then the habit goes on from the ms where it broke off. _back: the hero stands behind him and the sheet cannot be flipped.', clips=b), open(f'{HERE}/Clips_people.json', 'w'), indent=0)
