"""Round three, as it would play: the town's people, the Old Bird at her hearth, the running kiwi, the sleeping bird again with music that steps back. python3 mock3.py [write]
Times of the habits are read from Animation/people/Clips_people.json. Town = Ashfall at .62 and AirTown, as MusicDirector would have it with our air."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import scene, preview, bank
from longlook import load
M = scene.HERE + '/Music/'; CL = {c['clip']: c for c in json.load(open(scene.HERE + '/../Animation/people/Clips_people.json'))['clips']}
def bed(sec, air, dip=None, start=8.):
    """music and air; dip: (from, to) seconds in which the music lies 9 dB lower"""
    N_ = int(sec * SR); m = load(M + 'Ashfall.mp3')[int(start * SR):][:N_] * .62; u = np.arange(len(m)) / SR
    if dip: m = m * (10 ** (np.interp(u, (dip[0], dip[0] + .4, dip[1], dip[1] + 2), (0, -9, -9, 0)) / 20))[:, None]
    y = np.zeros((N_, 2)); y[:len(m)] = m; a = load(M + air + '.mp3')[4 * SR:][:N_]; y[:len(a)] += a; return y
def play(ev, sec, r=None):
    G = preview.N; r = r or np.random.default_rng(4); y = np.zeros((int(sec * SR), 2)); last = None
    for q, at, vol in sorted(ev, key=lambda e: e[1]):
        k = int(r.integers(len(G[q]))); k = (k + 1) % len(G[q]) if (q, k) == last else k; last = (q, k); x = read(G[q][k]) * vol * bank.volume(q); i = int(at * SR); n_ = min(len(x), len(y) - i); y[i:i + n_] += x[:n_]
    return y
def talk(q, text, at, letter=.0333): # as preview.speak, but as events
    ev = []; k = 0
    for c in text:
        if c.isalnum(): ev += [(q, at, 1)] if k % 4 == 0 else []; k += 1
        elif c in '.,?!': k = 0; at += .15
        at += letter
    return ev, at
HALF = {('Boy/habit', 5820): 'HabitStone', ('RopeMan/habit', 7290): 'HabitRope'}
def people():
    """windows of the real clips one after another"""
    at = .5; ev, log = [], []
    for clip, a, b, who in (('OldBird/habit', 1500, 4600, 'the Old Bird turns the ash (she belongs to the first area; here only to compare)'), ('OldBird/warm_habit', 4000, 6300, 'the Old Bird by the fire, dry palms'), ('Boy/habit', 1000, 7200, 'the Boy: knot and stone, and again at half loudness'), ('Boy/tall_habit', 2300, 5500, 'the Boy without stones: he hops twice and lands'), ('Baker/habit', 1900, 4300, 'the Baker sets the loaf down'), ('RopeMan/habit', 2200, 8300, 'the Rope Man pulls, and it runs back at half loudness'), ('Washer/habit', 300, 3000, 'the Washer wrings the coat twice'), ('Washer/habit', 8800, 10800, 'and puts it back into the water')):
        log.append((at, who))
        for e in CL[clip]['events']:
            if a <= e['ms'] < b and (e['sound'] or (clip, e['ms']) in HALF): ev.append((e['sound'] or HALF[clip, e['ms']], at + (e['ms'] - a) / 1000, 1. if e['sound'] and e['sound'] != 'FootstepWood' else .5))
        at += (b - a) / 1000
    return ev, at + .3, log
def old_bird():
    Z = 1.; ev = [('Interact', Z - .15, 1), ('HearthCatch', Z, 1), ('FrostRun', Z + .17, 1), ('GoalNote', Z + .89, 1)]; a, t1 = talk('VoiceOld', 'The King took our fire.', Z + 2.3); b, t2 = talk('VoiceOld', 'Bring it back, or your daughter freezes.', t1 + 1.1); return ev + a + b, t2 + 2.5, Z
def kiwi(a=1.6):
    """It pecks, it sees him, it warns, it runs over him, it skids and pecks again. Second try: he is cutting at it while it warns."""
    ev = [('KiwiPeck', x, 1) for x in (.1, .44)] + [('KiwiAlert', 1., 1), ('KiwiTell', a, 1), ('KiwiRun', a + .75, 1), ('KiwiAttack', a + .75, 1), ('FootstepWood', a + .3, 1), ('FootstepWood', a + .48, 1), ('Jump', a + 1.05, 1), ('Land', a + 1.8, 1), ('KiwiSkid', a + 1.41, 1), ('KiwiPeck', a + 2.13, 1)]
    b = a + 3.; ev += [('Attack', b - .35, 1), ('HitDealt', b - .32, 1), ('KiwiHurt', b - .3, 1), ('KiwiTell', b, 1), ('Attack', b + .1, 1), ('HitDealt', b + .13, 1), ('KiwiRun', b + .75, 1), ('KiwiAttack', b + .75, 1), ('Dash', b + .8, 1), ('KiwiSkid', b + 1.41, 1), ('Attack', b + 1.9, 1), ('Kill', b + 1.93, 1), ('KiwiDeath', b + 1.96, 1)]; return ev, b + 4.
def over(y, rest): # dB over everything else in the loudest 50 ms, best three of 24 bands
    ed = np.geomspace(150, 5000, 25)
    def B(x): f, t, z = stft(x.mean(1), SR, nperseg=2205, noverlap=0); P = np.abs(z) ** 2; return np.stack([P[(f >= l * .98) & (f <= h * 1.02)].mean(0) for l, h in zip(ed, ed[1:])]) + 1e-13
    a, b = B(y), B(rest); j = a.sum(0).argmax(); return np.sort(10 * np.log10(a[:, j] / b[:, j]))[-3]
if __name__ == '__main__':
    ev, sec, log = people(); b = bed(sec, 'AirTown'); G = preview.N; print('bed', round(loud(b.mean(1)), 1))
    for q in ('HabitAsh', 'HabitWarm', 'HabitStone', 'BoyHop', 'HabitLoaf', 'HabitRope', 'HabitWring', 'HabitWater'):
        xs = [read(f) * .6 for f in G[q]]; v = loud(read(G['VoiceSoft'][0]).mean(1)) - 1.9; o = [over(np.pad(x, ((int(s * SR), 0), (0, 0))), b[int(0):][:int(s * SR) + len(x)]) for x in xs for s in (1., 7., 13., 19.)]
        cen = [max(shares(x.mean(1))[3:]) for x in xs]; print(f'{q:11} {len(xs)} takes, {np.mean([loud(x.mean(1)) for x in xs]):.1f} in the game = {v - np.mean([loud(x.mean(1)) for x in xs]):.0f} dB under a voice; over music and air by {np.median(o):.0f} dB (worst {min(o):.0f}); -20 dB after {np.mean([np.nonzero(env(x.mean(1), 20) > env(x.mean(1), 20).max() * .1)[0][-1] / SR for x in xs]):.2f} s; over 2.5 kHz {max(shares(x.mean(1))[4] for x in xs):.0f} %')
    for name, mus in (('town music and air', True),):
        ev, sec = kiwi(); y, p = scene.build(ev=ev, air='AirTown', music=M + 'Ashfall.mp3', sec=sec); print('kiwi warning', [(round(a, 1), f'{h:.0f} %', f'{bb:.0f} of 24 bands', f'first after {f} ms') for q, a, h, bb, f in scene.heard(y, p)]); y, p = scene.build(ev=ev, air='AirTown', music=M + 'Ashfall.mp3', sec=sec, duck=5); print('   with the 5 dB duck', [f'{h:.0f} %' for q, a, h, *_ in scene.heard(y, p)])
    ev, sec, Z = old_bird(); voice = play([e for e in ev if e[0] == 'VoiceOld'], sec); rest = play([e for e in ev if e[0] != 'VoiceOld'], sec) + bed(sec, 'AirAshfall', (Z, Z + 2.3)); note = play([e for e in ev if e[0] == 'GoalNote'], sec); nb = bed(sec, 'AirAshfall', (Z, Z + 2.3)); s = [int((Z + x) * SR) for x in (1., 2.1)]
    print('her voice over the note and the rest, in its loud moments: %.0f dB; the note over music and air: %.0f dB' % (over(voice, rest), over(note[s[0]:s[1]], nb[s[0]:s[1]])))
    if 'write' in sys.argv:
        T = preview.Tape; up = 10 ** (7 / 20)
        ev, sec, log = people(); t = T('town_people'); y = (play(ev, sec) + bed(sec, 'AirTown')) * up; t.add(y, 'the people as the game would play them, music and air of the town under them, everything 7 dB up: ' + '; '.join(f'{a:.1f} {w}' for a, w in log), .6)
        for q, w in (('HabitAsh', 'claw in ash'), ('HabitWarm', 'dry palms'), ('HabitStone', 'knot and stone'), ('BoyHop', 'his hop'), ('HabitLoaf', 'the loaf'), ('HabitRope', 'the rope'), ('HabitWring', 'the coat'), ('HabitWater', 'into the water')):
            z = np.zeros((int(1.9 * SR), 2)); [z.__setitem__(slice(i, i + len(x)), z[i:i + len(x)] + x) for i, x in ((int(.55 * k * SR), read(preview.N[q][k])[:int(.8 * SR)]) for k in range(2))]; t.add(z * 10 ** (10 / 20), 'alone, two takes, louder than in the game: ' + w, .1)
        t.write()
        t = T('old_bird'); ev, sec, Z = old_bird(); t.add((play(ev, sec) + bed(sec, 'AirAshfall', (Z, Z + 2.3))) * up, '1.0 he lights the hearth and it catches; 1.17 the frost runs off her; 1.89 she looks at the far light, one held note; 3.3 she speaks, two lines, the note goes on very softly. Music 9 dB down from 1.0 to 3.3', .6)
        for q, w in (('HearthCatch', 'the hearth catches'), ('FrostRun', 'the frost'), ('GoalNote', 'the note of the goal')): t.add(read(preview.N[q][0]) * bank.volume(q) * up, 'alone: ' + w, .3)
        t.write()
        t = T('kiwi'); ev, sec = kiwi(); y, _ = scene.build(ev=ev, air='AirTown', music=M + 'Ashfall.mp3', sec=sec, duck=5); t.add(y * 1.3, 'with the music of the town: it pecks, 1.0 sees him, 1.6 WARNING, 2.35 runs over him, 3.01 skids and pecks; 4.6 WARNING again under his blow, 5.35 runs, it dies', .6)
        for a, w in (([('KiwiTell', 0, 1)], 'the warning'), ([('ScavengerTell', 0, 1)], 'for comparison: the warning of the carrion bird'), ([('KiwiTell', 0, 1), ('KiwiRun', .75, 1), ('KiwiAttack', .75, 1), ('KiwiSkid', 1.41, 1)], 'warning, run, skid'), ([('KiwiRun', 0, 1.6)], 'the run: seven feet in .66 s'), ([('KiwiPeck', .3 * i, 4) for i in range(4)], 'pecking grain, four takes, louder than in the game'), ([('KiwiStep', .1 * i * 2, 4) for i in range(5)], 'its walk, louder than in the game'), ([('KiwiHurt', 0, 1)], 'hurt'), ([('KiwiDeath', 0, 1)], 'death')): t.add(play(a, a[-1][1] + 1.5), w, .25)
        t.write()
        t = T('bird_scene'); ev = scene.bird(); t.add((play(ev, 17.) + bed(17., 'AirAshfall', (2.6, 4.8))) * 10 ** (4 / 20), 'THE SLEEPING BIRD with music: 0.9 two blows on cold roots, 2.6 he gives (music 9 dB down), 3.2 feathers and a deep breath, 4.0 nothing but wind, 4.8 his flame catches and the music comes back, 5.6 sparks, 7.6 the roots burn, the carrion bird falls to three blows with the lower body under them, 13.4 one note', .8)
        for q in ('BirdGive', 'BirdFeathers', 'BirdSparks'): t.add(read(preview.N[q][0]), 'made again, alone: ' + q, .4)
        t.write()
        f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); ix['files'].setdefault('bird_scene_round2.mp3', {'seconds': 41.7, 'heard': 'round two, without music'}); ix['note'] = ix['note'].replace('Round two;', 'Round three (town_people, old_bird, kiwi, bird_scene) and two;'); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)
