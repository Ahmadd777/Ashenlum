"""Sound on the animators' films. python3 film.py thaw|sleeper|kiwi   -> *_sound.mp4. The pictures lead: every event is a picture in their own clips, put on the first frame that shows it
(60 a second, timing as in people/preview_people.py and foes/preview_kiwi.py). Air and music as the game plays them (.62), effects through bank.py, no pitch variance."""
import sys, os, subprocess, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3
A = '/mnt/project-files/studio/animation/'; E = mock3.scene.HERE + '/Effects'; G = groups([E]); ANI = mock3.scene.HERE + '/../Animation/'
fr = lambda t: math.ceil(t * 60 - 1e-6) / 60
def thaw():
    Z = 1.5; c = mock3.CL; ev = [(Z + .0, 'HearthCatch', 1)]; T = c['OldBird/thaw']; at = dict(zip(T['frames'][::-1], (np.cumsum([0] + T['time'][:-1]) / 1000)[::-1])); w = T['ms'] / 1000
    ev += [(Z + at['thaw_1'], 'FrostRun', 1), (Z + at['thaw_13'], 'GoalNote', 1)]
    for s, text, L in ((w, 'The King took our fire.', .066), (w + 2.5, 'Bring it back, or your daughter freezes.', .037)): ev += [(t_, q, 1) for q, t_, _ in mock3.talk('VoiceOld', text, Z + s, L)[0] if t_ < Z + s + 1.5]
    b0 = w + 4.14 + c['OldBird/to_warm']['ms'] / 1000; ev.append((Z + b0 + c['OldBird/warm_habit']['events'][0]['ms'] / 1000, 'HabitWarm', 1)); ev += [(x, 'HabitAsh', 1) for e in c['OldBird/habit']['events'] for x in [e['ms'] / 1000 - 9.5] if 0 <= x < Z - .35]
    return ev, 12.5, 'AirAshfall', (Z, Z + w)
def sleeper():
    W = {c['clip'].split('/')[1]: c for c in json.load(open(ANI + 'people/Clips_sleeper.json'))['clips']}['wake']; return [(1.5 + e['ms'] / 1000, e['sound'], 1) for e in W['events'] if e['sound']], 17.5, 'AirAshfall', (1.5, 3.7)
def kiwi():
    L = [('walk', .8), ('turn', .24), ('peck', 1.1), ('notice', .5), ('chase', .6), ('prepare', .75), ('attack', .66), ('skid', .99), ('turn', .24), ('walk', .5), ('hurt', .26), ('walk', .3), ('dead', 1.8)]; src = open(ANI + 'foes/preview_kiwi.py').read(); assert all(f"('{a}', {str(b).lstrip('0')}," in src for a, b in L)
    C = {c['clip'].split('/')[-1].lower(): c for c in json.load(open(ANI + 'foes/Clips_kiwi.json'))['items']}; one = dict(turn='KiwiTurn', notice='KiwiAlert', prepare='KiwiTell', attack='KiwiRun', skid='KiwiSkid', hurt='KiwiHurt', dead='KiwiDeath'); ev = []; T = 0.
    for q, d in L:
        if q in one: ev.append((T, one[q], 1))
        if q == 'attack': ev.append((T, 'KiwiAttack', 1))
        for a, f in zip(C[q]['at'], C[q]['frames']):
            if a / 100 < d - 1e-6 and ((q in ('walk', 'chase') and f in ('walk_0', 'walk_3')) or (q in ('peck', 'skid') and f == 'peck_0')): ev.append((T + a / 100, 'KiwiStep' if f[0] == 'w' else 'KiwiPeck', 1))
        T += d
    return ev, T, 'AirTown', None
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        ev, sec, air, dip = globals()[nm](); y = mock3.bed(sec, air, dip); last = {}; log = []
        for t_, q, v in sorted(e for e in ev if e[0] < sec - .05):
            t_ = fr(t_); k = last[q] = (last.get(q, -1) + 1) % len(G[q]); x = read(G[q][k]) * v * bank.volume(q); i = int(round(t_ * SR)); m = min(len(x), len(y) - i); y[i:i + m] += x[:m]; log.append((t_, q, k))
        k = int(.4 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; full = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', A + nm + '.mp4'], capture_output=True, text=True).stdout); y = np.pad(y, ((0, max(0, int(full * SR) - len(y))), (0, 0))); print(nm, 'peak', round(np.abs(y).max(), 2)); w = f'/tmp/{nm}.wav'; wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16)); o = A + nm + '_sound.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', A + nm + '.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o], check=True)
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', o, '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True).stdout; z = np.frombuffer(r, np.float32).reshape(-1, 2).mean(1).astype(float)
        for t_, q, k in log:                     # where does it really lie in the finished file?
            x = read(G[q][k]).mean(1)[:int(.25 * SR)]; i = int(t_ * SR); a = max(0, i - 2205); s = z[a:i + 2205 + len(x)]; c = fftconvolve(s, x[::-1], 'valid'); e = np.sqrt(np.maximum(fftconvolve(s ** 2, np.ones(len(x)), 'valid'), 1e-9)); print(f'   {t_:6.3f} {q:13} found at {(a + (c / e).argmax()) / SR - t_:+.4f} s')
