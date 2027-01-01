"""The mix: does anything cover a warning? Thirty seconds of walking, hitting and being warned, at the loudness the game plays (every effect through bank.py, music at 0.62).
Also the first boss: fight() is her dance from 02_foes.md, second by second.
python3 scene.py [old]  -> /tmp/scene_new.wav, a table. A warning is counted as heard in a moment (50 ms) when in at least three of 24 bands between 150 and 5000 Hz it is
3 dB or more over everything else together."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, glob
from scipy.io import wavfile
from compare import read, SR, stft, groups, loud
from longlook import load
import bank
from timing import WIND
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.abspath(HERE + '/../../../Assets/Sound/Effects'); NEW = os.environ.get('EFF', HERE + '/Effects'); MUS = os.path.abspath(HERE + '/../../../Assets/Resources/Music')
def old_extra(d="/tmp/ash_old_extra"):
    """Sounds the copy of the project came without, made again by its own Tools/audio/effects.py (same recipe, other dice)."""
    if not glob.glob(d + "/LampFeed*.wav"):
        os.makedirs(d, exist_ok=True); sys.path.insert(0, os.path.abspath(HERE + "/../../../Tools/audio")); import effects
        for q in ("Clang", "BirdScream", "UIClick", "UIBack", "Rest", "Arrive", "Ignite", "DrawCut", "Lance", "Burst", "BurstCharge", "DiveFall", "DiveLand", "FlareDash", "GateShut", "Break", "Buy", "LampFeed"): effects.render(*effects.SOUNDS[q], d + "/" + q)
    return d
MAP = {'FootstepStone': 'Footstep', 'FootstepWood': 'Footstep', 'LandHard': 'Land', 'RunStop': None, 'ClothTurn': None, 'HitFleshHeavy': 'HitDealt', 'HitFleshLast': 'HitDealt', 'HitBone': 'HitDealt', 'HitBoneLast': 'HitDealt', 'HitWood': 'HitDealt', 'HitStone': 'HitDealt', 'ClangWall': 'Clang', 'WeaverAttack': 'EnemyDive', 'WeaverStick': None, 'PegionAttack': 'EnemyDive', 'KiwiAttack': 'EnemyLunge', 'ScavengerAttack': 'EnemyLunge'}
def script():
    """(name, second, volume). 0-9 the kiwi, 9-16 the pigeon, 16-23 the carrion bird, 23-30 the weaver. Every warning has a blow or steps of ours on top of it: the worst that happens."""
    r = np.random.default_rng(5); ev = []
    def steps(a, b, s='Footstep', gap=.18): ev.extend((s, x + r.uniform(-.01, .01), 1) for x in np.arange(a, b, gap))
    steps(.3, 2.2); ev += [('RunStop', 2.25, 1), ('ClothTurn', 2.5, 1), ('KiwiStep', 1.2, .8), ('KiwiStep', 1.5, .8), ('KiwiStep', 1.8, .9), ('KiwiAlert', 2.0, 1)]
    steps(2.7, 3.3); ev += [('KiwiTell', 3.1, 1), ('Jump', 3.6, 1), ('KiwiAttack', 3.85, 1), ('KiwiRun', 3.85, 1), ('Land', 4.25, 1), ('Attack', 4.45, 1), ('HitDealt', 4.48, 1), ('KiwiHurt', 4.5, 1), ('Attack', 4.85, 1), ('HitDealt', 4.88, 1), ('KiwiHurt', 4.91, 1), ('KiwiTell', 5.05, 1), ('Attack', 5.25, 1), ('HitDealt', 5.28, 1), ('Attack', 5.6, 1), ('ClangWall', 5.62, 1), ('KiwiAttack', 5.8, 1), ('KiwiRun', 5.8, 1), ('HitTaken', 5.9, 1)]
    ev += [('Attack', 6.5, 1), ('HitFleshHeavy', 6.53, 1), ('Kill', 6.55, 1), ('KiwiDeath', 6.6, 1)]; steps(7.5, 9.2)
    ev += [('PegionWing', 8.2, .7), ('PegionWing', 8.55, .8), ('PegionWing', 8.9, .9), ('PegionAlert', 9.1, 1), ('PegionWing', 9.5, 1)]; steps(9.4, 10.5)
    ev += [('PegionTell', 10.1, 1), ('Dash', 10.55, 1), ('PegionAttack', 10.9, 1), ('Attack', 11.5, 1), ('HitDealt', 11.53, 1), ('PegionHurt', 11.55, 1), ('PegionWing', 11.9, 1), ('PegionWing', 12.25, 1), ('PegionTell', 12.5, 1), ('DoubleJump', 12.7, 1), ('Attack', 12.9, 1), ('ClangWall', 12.92, 1), ('PegionAttack', 13.3, 1), ('Attack', 13.9, 1), ('Kill', 13.93, 1), ('PegionDeath', 13.95, 1), ('LandHard', 14.9, 1)]
    steps(15.4, 17.4, 'FootstepStone'); ev += [('ScavengerStep', 15.9, .8), ('ScavengerStep', 16.5, .9), ('ScavengerAlert', 16.8, 1), ('ScavengerTell', 17.5, 1), ('Attack', 17.7, 1), ('HitBone', 17.73, 1), ('Attack', 18.1, 1), ('HitBone', 18.13, 1), ('ScavengerAttack', 18.35, 1), ('HitTaken', 18.4, 1)]
    ev += [('ScavengerTell', 19.6, 1), ('Attack', 19.9, 1), ('HitBoneLast', 19.93, 1), ('ScavengerHurt', 19.96, 1), ('ScavengerAttack', 20.45, 1), ('Attack', 21., 1), ('HitFleshLast', 21.03, 1), ('ScavengerDeath', 21.05, 1)]
    steps(22.8, 24.4, 'FootstepWood'); ev += [('WeaverSway', 23., .7), ('WeaverTell', 24.3, 1)]; steps(24.5, 25.1, 'FootstepWood'); ev += [('WeaverAttack', 25.1, 1), ('WeaverStick', 25.45, 1), ('Attack', 25.9, 1), ('HitDealt', 25.93, 1), ('WeaverHurt', 25.95, 1), ('Attack', 26.3, 1), ('HitWood', 26.33, 1), ('WeaverTell', 27., 1), ('Attack', 27.2, 1), ('HitFleshLast', 27.23, 1), ('WeaverAttack', 27.8, 1), ('WeaverStick', 28.15, 1), ('Attack', 28.6, 1), ('Kill', 28.63, 1), ('WeaverDeath', 28.65, 1)]
    return sorted(ev, key=lambda e: e[1])
def old_name(q): return MAP[q] if q in MAP else q if not any(q.startswith(b) for b in ('Kiwi', 'Pegion', 'Scavenger', 'Weaver')) else 'BirdScream' if q == 'WeaverTell' else 'EnemyTell' if q.endswith('Tell') else None
def fight():
    """The Weigher, first meeting and one string of each kind; he answers as a man of middling skill does. Second 0 is "Next."."""
    ev = [('VoiceWeigher', .1, 1), ('PanCreak', .6, .8), ('WeigherTurn', 1.5, 1), ('PanRise', 1.95, .6)] + [('VoiceWeigher', 2.3 + a, 1) for a in (0, .21, .42, .7, .92)]
    def fall(a, squat='WeigherSquat', w=.5, sh=.70, far=True, stuck=2.8): ev.extend([(squat, a, 1), ('WeigherLeave', a + w, 1), ('WeigherShadow', a + w + .42, 1), ('WeigherFall', a + w + .42 + sh, 1), ('WeigherLand', a + w + .42 + sh + .17, 1)] + ([('PanRise', a + w + .42 + sh + .17, 1)] if far else []) + [('WeigherStuck', a + w + 1.5 + .9 * i, 1) for i in range(int(stuck / .9))] + [('WeigherFree', a + w + .42 + sh + .17 + stuck, 1)]); return a + w + .42 + sh + .17
    def cut(a, hit='HitDealt', hurt=True): ev.extend([('Attack', a, 1), (hit, a + .03, 1)] + ([('WeigherHurt', a + .05, 1)] if hurt else []))
    def steps(a, b): ev.extend(('FootstepWood', x, 1) for x in np.arange(a, b, .18))
    L = fall(4.2); steps(4.9, 5.1); ev.append(('Jump', 5.15, 1)); ev.append(('DoubleJump', 5.5, 1)); ev.append(('Land', 7.6, 1)); [cut(x, hurt=i % 2 == 0) for i, x in enumerate((7.7, 8.1, 8.5))]          # A, he crosses: three blows
    a = 9.6; ev += [('WeigherDraw', a, 1), ('WeigherSweep', a + .5, 1), ('Jump', a + .42, 1), ('Land', a + 1.2, 1)]; cut(a + .1, hurt=False); cut(a + 1.25); cut(a + 1.65, hurt=False)                                      # B, he is cutting as it begins
    a = 12.; ev += [('WeigherHopTell', a, 1), ('WeigherLeave', a + .4, .6), ('WeigherHopLand', a + .88, 1)]; steps(a, a + .9); cut(a + 1.3)                                                                              # hop
    ev += [('WeigherPart', 14., 1)]; steps(14.3, 15.)                                                                                                                                                                   # part 2
    a = 15.6; ev += [('WeigherPeckTell', a, 1), ('HitTaken', a + .9, 1)] + [('WeigherPeck', a + .38 + .38 * i, 1) for i in range(3)]; cut(a + .1, hurt=False); cut(a + 1.5, 'HitFleshHeavy')                                # C
    a = 18.; ev += [('WeigherDraw', a, 1), ('WeigherSweep', a + .45, 1), ('WeigherDrawShort', a + .77, 1), ('WeigherSweep', a + 1.04, 1)]; cut(a + 1.6, 'HitFleshLast'); cut(a + 2., 'HitFleshLast', False)                  # B2, he burns
    a = 21.; L = fall(a, far=False, stuck=.9); ev += [('Dash', a + 1.3, 1)]; cut(L + .3, 'HitFleshLast'); cut(L + .7, 'HitFleshLast', False)                                                                              # A, aside
    ev += [('WeigherIron', 24.4, 1)]; cut(25.1, 'HitFleshLast'); ev += [('Kill', 25.5, 1)]
    ev += [('IronOff', 26.6 + .6 * i, 1) for i in range(4)] + [('PanCreak', 27.4, .8)] + [('VoiceWeigher', 29.6 + q, 1) for q in (0, .24, .5)] + [('WeigherEnd', 30.5, 1)]
    return sorted(ev, key=lambda e: e[1])
def bird():
    """The sleeping bird, from 03_story.md c: he tries the roots, wakes the bird (second 2.6 here is 0 there), burns them, and the first foe falls to three blows."""
    Z = 2.6; ev = [('Footstep', .1 + .18 * i, 1) for i in range(4)] + [('Attack', .9, 1), ('ColdRoots', .93, 1), ('Attack', 1.35, 1), ('ColdRoots', 1.38, 1), ('Interact', Z - .15, 1), ('BirdGive', Z, 1), ('BirdFeathers', Z + .6, 1), ('FlameCatch', Z + 2.2, 1), ('BirdSparks', Z + 3., 1)]
    a = Z + 5.; ev += [('Footstep', a - .7 + .18 * i, 1) for i in range(4)] + [('Attack', a, 1), ('RootsBurn', a + .03, 1), ('ScavengerAlert', a + 1.4, 1), ('ScavengerStep', a + 1.9, 1), ('ScavengerStep', a + 2.35, 1), ('ScavengerTell', a + 2.7, 1), ('ScavengerAttack', a + 3.55, 1)]
    for i, q in enumerate((3.95, 4.35, 4.75)): ev += [('Attack', a + q, 1), ('HitBone' if i < 2 else 'Kill', a + q + .03, 1), ('HitUnder', a + q + .03, 1), ('ScavengerHurt' if i < 2 else 'ScavengerDeath', a + q + .06, 1)]
    return sorted(ev + [('TuneNote', a + 4.75 + 1., 1)], key=lambda e: e[1])
def level(q, old=False): return bank.volume(q, old)
OURS = ('Hit', 'Attack', 'Swing', 'Kill', 'Clang', 'DrawCut', 'Dash', 'DoubleJump', 'Jump', 'Land')
def build(old=False, music=None, duck=0., ev=None, air=None, sec=30.5):
    """duck: his own blows this many dB quieter while a warning runs, as HANDOFF.md proposes (down in 20 ms, up in 150)."""
    G = groups([OLD, old_extra()] if old else [NEW]); r = np.random.default_rng(1); parts = []; N_ = int(sec * SR); y = np.zeros((N_, 2)); mine = np.zeros((N_, 2)); g = np.zeros(N_); ev = ev or script()
    for q, at, vol in ev:
        nm = old_name(q) if old else q
        if q in WIND: a = int(at * SR); b = a + int(WIND[q] * SR); g[a:b] = 1
        if nm is None or nm not in G: continue
        x = read(G[nm][r.integers(len(G[nm]))]) * vol * level(nm, old); i = int(at * SR); k = min(len(x), N_ - i); own = q.startswith(OURS); (mine if own else y)[i:i + k] += x[:k]; parts.append((q, at, i, x[:k]))
    if duck:
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        g = uniform_filter1d(g, int(.05 * SR)); mine *= 10 ** (-duck * g / 20)[:, None]
    y += mine; z = load((MUS if old else HERE + '/Music') + f'/{air or "AirAshfall"}.mp3')[4 * SR:][:N_]; y[:len(z)] += z
    if music: m = load(music)[:N_] * .62; y[:len(m)] += m
    return y, parts
def heard(y, parts, ends=('Tell',)):
    ed = np.geomspace(150, 5000, 25); out = []
    def B(x): f, t, z = stft(x.mean(1), SR, nperseg=2205, noverlap=0); P = np.abs(z) ** 2; return np.stack([P[(f >= l * .98) & (f <= h * 1.02)].mean(0) for l, h in zip(ed, ed[1:])]) + 1e-13
    for q, at, i, x in parts:
        if q not in WIND: continue
        w = int(WIND.get(q, .4) * SR); a = np.zeros((w, 2)); a[:min(w, len(x))] = x[:w]; rest = y[i:i + w] - a; s = 10 * np.log10(B(a) / B(rest)); n_ = (s >= 3).sum(0); ok = n_ >= 3; out.append((q, at, 100 * ok.mean(), n_.mean(), ok.argmax() * 50))
    return out
if __name__ == '__main__':
    W = HERE + '/Music/BossWeigher.mp3'
    for nm, kw in (('old, as the game plays it', dict(old=True)), ('new', {}), ('new, blows 5 dB down under warnings', dict(duck=5)), ('Weigher with her music', dict(ev=fight(), music=W, air='AirTown', sec=34)), ('Weigher with her music, duck 5', dict(ev=fight(), music=W, air='AirTown', sec=34, duck=5))):
        y, parts = build(**kw); a = np.abs(y).max(1); print(f'-- {nm}: peak {a.max():.2f}, {1000 * (a > .99).mean():.2f} thousandths of the samples over full scale; loudest 0.4 s {loud(y.mean(1)):.1f}'); wavfile.write(f'/tmp/mix_{nm.split(",")[0].split()[0]}{len(kw)}.wav', SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
        for q, at, pc, bands, first in heard(y, parts): print(f'   {q:17} at {at:5.1f} s  heard {pc:3.0f} % of its wind-up, {bands:4.1f} of 24 bands clear, first after {first} ms')
