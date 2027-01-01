"""What the owner hears. python3 preview.py   -> /mnt/project-files/studio/sound/*.mp3 and index.json. Always: what the game has now, 0.7 s of nothing, the new one."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess, time
from compare import *
from longlook import load
import scene
OUT = '/mnt/project-files/studio/sound'; O, N = groups([scene.OLD, scene.old_extra()]), groups([scene.NEW])
M_OLD, M_NEW = scene.MUS, os.path.join(scene.HERE, 'Music'); index = {}
def take(g, q, i=0): return read(g[q][i % len(g[q])])
def seq(g, plan):
    """plan: (name, second, take, volume) -> one piece"""
    parts = [(take(g, q, i) * v, int(a * SR)) for q, a, i, v in plan if q in g]; y = np.zeros((max(i + len(x) for x, i in parts), 2))
    for x, i in parts: y[i:i + len(x)] += x
    return y
class Tape:
    def __init__(self, file): self.file, self.x, self.at, self.log = file, [], 0., []
    def add(self, x, what, gap=.0, cut=None):
        if cut and len(x) > cut * SR: x = x[:int(cut * SR)].copy(); k = int(.25 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
        self.log.append({'second': round(self.at, 1), 'what': what}); self.x += [x, np.zeros((int(gap * SR), 2))]; self.at += len(x) / SR + gap
    def pair(self, old, new, what, cut=2.2, level=-20, old_what='now in the game'):
        """Both by the same step, set by the new one, so quiet things can be heard; nothing is made louder against the other."""
        g = 10 ** (min(24, max(0, level - loud(new.mean(1)))) / 20); g = min(g, .95 / max(np.abs(new).max(), 1e-3)) if g > 1 else 1
        if old is not None: self.add(old * g, f'{what}: OLD ({old_what})', .7, cut)
        self.add(new * g, f'{what}: NEW', .75, cut)
    def write(self, limit=60.):
        y = np.concatenate(self.x); pk = np.abs(y).max(); y *= min(1, .93 / pk); w = '/tmp/' + self.file + '.wav'; wavfile.write(w, SR, (y * 32767).astype(np.int16)); os.makedirs(OUT, exist_ok=True); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', f'{OUT}/{self.file}.mp3'], check=True)
        index[self.file + '.mp3'] = {'seconds': round(len(y) / SR, 1), 'heard': self.log}; print(self.file, round(len(y) / SR, 1), 's', '' if len(y) / SR < limit else 'TOO LONG')
def speak(g, q, text, per=3, letter=.0333, maxs=2.5):
    """As DialogueManager does it: one letter every 0.03 s (two frames at 60), a syllable every third letter, a breath after a comma or stop."""
    r = np.random.default_rng(3); at = 0.; k = 0; plan = []
    for c in text:
        if c.isalnum():
            if k % per == 0: plan.append((q, at, int(r.integers(99)), 1.))
            k += 1
        elif c in '.,?!': k = 0; at += .15
        at += letter
        if at > maxs: break
    return seq(g, plan)
if __name__ == '__main__':
    T = Tape('hits_before_after'); two = lambda g, q: seq(g, [(q, 0, 0, 1), (q, .5, 1, 1)])
    for q, old, what in (('HitDealt', 'HitDealt', 'light blow on flesh'), ('HitFleshHeavy', 'HitDealt', 'heavy blow on flesh'), ('HitFleshLast', 'HitDealt', 'blow on flesh when nearly dead'), ('HitBone', 'HitDealt', 'light blow on bone and armour'), ('HitBoneLast', 'HitDealt', 'blow on bone when nearly dead'), ('HitWood', 'HitDealt', 'blow on wood'), ('HitWoodLast', 'HitDealt', 'blow on wood when nearly dead'), ('HitStone', 'HitDealt', 'blow on stone'), ('HitStoneLast', 'HitDealt', 'blow on stone when nearly dead'), ('Clang', 'Clang', 'iron that does not give'), ('ClangWall', 'Clang', 'his blade on the wall'), ('Kill', 'Kill', 'the blow that kills'), ('HitTaken', 'HitTaken', 'the hero is hit')): T.pair(take(O, old), take(N, q), what, 1.45, old_what='now in the game' if old == q else f'the game has only {old}')
    T.write()
    T = Tape('hero_before_after'); walk = lambda g, q: seq(g, [(q, i * .18, i, 1) for i in range(6)])
    for q, what in (('Footstep', 'running on ash'), ('FootstepStone', 'running on stone'), ('FootstepWood', 'running on wood')): T.pair(walk(O, 'Footstep'), walk(N, q), what, 1.3)
    for q, what in (('Jump', 'jump'), ('Land', 'soft landing'), ('LandHard', 'hard landing'), ('DoubleJump', 'second jump'), ('Dash', 'dash')): T.pair(take(O, 'Land' if q == 'LandHard' else q), take(N, q), what, .95)
    sl = lambda g: seq(g, [('WallSlide', i * .25, i, .8) for i in range(3)]); T.pair(sl(O), sl(N), 'sliding down a wall', 1.1); T.pair(None, take(N, 'RunStop'), 'stopping from a run (the game has none)', .7); T.pair(None, take(N, 'ClothTurn'), 'cloth when he turns (the game has none)', .5)
    for q, what in (('Attack', 'swing, ember blade'), ('SwingFist', 'swing, fists'), ('SwingSpear', 'swing, spear'), ('SwingKatana', 'swing, katana')): T.pair(take(O, q), take(N, q), what, .75)
    T.pair(take(O, 'Heal'), take(N, 'Heal'), 'healing', 1.9); T.pair(take(O, 'Death'), take(N, 'Death'), 'his death (cut short here, 7 s in the game)', 3.1); T.write()
    T = Tape('enemies')
    for b, step, w, atk, what in (('Scavenger', 'Step', .85, 'EnemyLunge', 'the carrion bird'), ('Pegion', 'Wing', .80, 'EnemyDive', 'the ragged flyer'), ('Kiwi', 'Step', .75, 'EnemyLunge', 'the round bristly one'), ('Weaver', 'Sway', .8, 'EnemyDive', 'the weaver on her thread')):
        T.add(seq(O, [('BirdScream' if b == 'Weaver' else 'EnemyTell', 0, 0, .6 if b == 'Weaver' else 1), (atk, w, 0, 1)]), f'{what}: OLD warning and attack (shared by many enemies)', .7, 1.9)
        y = seq(N, [(b + step, i * (.45 if b != 'Weaver' else .7), i, 2.2) for i in range(3 if b != 'Weaver' else 2)]); T.add(y, f'{what}: NEW, {"wings" if step == "Wing" else "thread" if step == "Sway" else "steps"}', .05, 1.5); T.add(take(N, b + 'Alert'), f'{what}: it has seen him', .1, 1.)
        T.add(seq(N, [(b + 'Tell', 0, 0, 1), (b + 'Attack', w, 0, 1)] + ([('WeaverStick', w + .36, 0, 1)] if b == 'Weaver' else []) + ([('KiwiRun', w, 0, 1), ('KiwiSkid', w + .66, 0, 1)] if b == 'Kiwi' else [])), f'{what}: warning, then the attack', .1, 2.); T.add(take(N, b + 'Hurt'), f'{what}: hurt', .05, .6); T.add(take(N, b + 'Death'), f'{what}: death', .5, 1.9)
    T.write()
    T = Tape('voices_before_after')
    for q, who, text in (('VoiceSoft', 'the traveller', 'You came down the long way, did you. Nobody does.'), ('VoiceDealer', 'the dealer', 'Hey. Looking for something? I may have it, I may not.'), ('VoiceBird', 'the Secretary', 'Wings. On you. What a waste of a good design.'), ('VoiceSmith', 'the old smith', 'The iron was good once. So was the one who held it.'), ('VoiceOld', 'the old one', 'Sit, sit. It was warmer here, before they took it.')): T.pair(speak(O, q, text), speak(N, q, text), who, 3.0)
    T.pair(None, seq(N, [('TextOpen', 0, 0, 1), ('TextNext', .9, 0, 1), ('TextClose', 1.6, 0, 1)]), 'text box: opens, next page, closes (the game has none)', 2.3, -24); T.write()
    T = Tape('scene_mock')
    for old in (True, False): y, _ = scene.build(old, duck=0 if old else 5); y *= min(1, .93 / np.abs(y).max()); T.add(y, 'a walk and four fights, ' + ('OLD sounds' if old else 'NEW sounds: 0 the kiwi, +9 s the flyer, +15 s the carrion bird on stone, +23 s the weaver on wood'), .7 if old else 0, 29.3)
    T.write(60.1)
    T = Tape('weigher_moves')
    for q, w, then, what in (('WeigherSquat', .5, 'WeigherLeave', 'WARNING 1, she goes up: the wicker sinks. Then she leaves the pan'), ('WeigherDraw', .5, 'WeigherSweep', 'WARNING 2, the sweep: the bill dragged back, rising. Then the sweep'), ('WeigherPeckTell', .38, 'WeigherPeck', 'WARNING 3, pecks: clacks that come closer. Then a peck'), ('WeigherHopTell', .40, 'WeigherHopLand', 'WARNING 4, she hops over: the irons jump on her belt. Then she lands')): T.add(seq(N, [(q, 0, 0, 1), (then, w + (.48 if q == 'WeigherHopTell' else 0), 0, 1)]), what, .35, 1.7)
    T.add(seq(N, [('WeigherShadow', 0, 0, 1), ('WeigherFall', .7, 0, 1), ('WeigherLand', .87, 0, 1), ('PanRise', .87, 0, .6)]), 'the shadow, the fall, she lands, his pan flies up', .3, 2.4)
    for q, what in (('WeigherStuck', 'her bill is stuck'), ('WeigherFree', 'it comes free'), ('WeigherHurt', 'hurt'), ('WeigherIron', 'hurt by an iron he struck at her'), ('PanCreak', 'the scales swing')): T.add(take(N, q), what, .2, 1.2)
    y, _ = scene.build(ev=scene.fight(), music=M_NEW + '/BossWeigher.mp3', air='AirTown', sec=34, duck=5); y = y[:int(33.5 * SR)]; y *= min(1, .93 / np.abs(y).max()); T.add(y, 'the fight in short with her music: 0 "Next.", +4.2 the fall, +9.6 sweep, +12 hop, +14 part two, +15.6 pecks, +18 two sweeps and he is nearly dead, +21 the fall again, +24.4 an iron, +26.6 her irons come off one by one, +30.5 she goes up', 0, 33.5); T.write()
    T = Tape('bird_scene'); y, _ = scene.build(ev=scene.bird(), sec=17); T.add(y * 10 ** (4 / 20) * min(1, .93 / np.abs(y * 10 ** (4 / 20)).max()), 'the sleeping bird as it plays, no pictures: 0.9 two blows on cold roots, 2.6 he gives, 3.2 feathers and a deep breath, 4.0 nothing but wind, 4.8 his flame catches, 5.6 sparks, 7.6 the roots burn, then the carrion bird falls to three blows with the lower body under them, 13.4 one note', .8)
    for q, what in (('ColdRoots', 'a blow on cold roots'), ('BirdGive', 'a breath out, fire walks across'), ('BirdFeathers', 'feathers, one deep breath in'), ('FlameCatch', 'his flame catches'), ('BirdSparks', 'twenty sparks'), ('RootsBurn', 'the roots burn')): T.add(take(N, q), 'alone: ' + what, .3, 1.6)
    hit2 = lambda under: seq(N, [(q, i * .5, i, 1) for i in range(2) for q in (('HitDealt', 'HitUnder') if under else ('HitDealt',))]); T.add(hit2(False), 'his blow, whole', .3, 1.4); T.add(hit2(True), 'the same blow, cracked: a lower body under it', .5, 1.4)
    for q, what in (('FlameFall', 'the opening: the flame falls into him'), ('WindowLight', 'a window lights up'), ('HabitAsh', 'the Old Bird turns ash'), ('HabitStone', 'the Boy ties a stone and hops'), ('HabitLoaf', 'the Baker sets the loaf out'), ('HabitRope', 'the Rope Man pulls a hand of rope'), ('HabitWring', 'the Washer wrings the coat')): y = take(N, q); T.add(y * 10 ** (min(10, -24 - loud(y.mean(1))) / 20), what + ' (louder here than in the game)', .2, 1.5)
    T.write()
    T = Tape('world_before_after')
    for q, what, c in (('Interact', 'touching a thing', .5), ('Pickup', 'picking up light', .7), ('UIClick', 'menu, yes', .3), ('UIBack', 'menu, back', .3), ('Buy', 'buying', .8), ('Ignite', 'a fire takes', 1.4), ('Rest', 'resting at the fire', 1.7), ('Arrive', 'a new place', 1.4), ('GateShut', 'the gate shuts', 1.3), ('Break', 'something breaks', 1.3), ('DrawCut', 'the draw cut', 1.2), ('Lance', 'the lance', .9), ('BurstCharge', 'the burst, held', 1.2), ('Burst', 'the burst', 1.4), ('DiveFall', 'the dive', .7), ('DiveLand', 'the dive lands', 1.2), ('FlareDash', 'the burning dash', 1.)): T.pair(take(O, q), take(N, q), what, c)
    T.write()
    keep = json.load(open(OUT + '/index_round1.json'))['files'] if os.path.exists(OUT + '/index_round1.json') else {}
    for f, w in keep.items(): index[f.replace('.mp3', '_round1.mp3')] = w; index.setdefault(f, w)
    json.dump({'note': 'Round two; round one is kept as *_round1.mp3. Measured, not heard by its maker. OLD is what the game has today (the old Clang and BirdScream were made again from its own script, their files were not at hand). In hits, hero and voices quiet sounds are lifted, old and new by the same amount.', 'files': index}, open(OUT + '/index.json', 'w'), indent=1, ensure_ascii=False)
