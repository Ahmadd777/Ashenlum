# her in the real screens, as big as the game shows her (x 1.15).   python3 look.py [round]
import sys; sys.dont_write_bytecode = True
from bird import *
R3, R2_ = '/root/bird/Docs/Studio/Test/round3/before_after.jpg', '/root/real2/Docs/Studio/Test/real_screens_2/'
def place(v, a, x=244, y=306, k=1.15):
    q = a if isinstance(a, Image.Image) else Image.fromarray(a); q = q.resize((round(W * k), round(HH * k)), 0); v.paste(q, (x, y - q.height), q); return v
def clean():                                                # the real screen without her: each row goes on from the left and from the right
    v = np.array(Image.open(R2_ + '6_awake.png').convert('RGB').resize((640, 360), 0)); y0, y1, x0, x1 = 210, 305, 240, 368
    for y in range(y0, y1): r = 306 if y < 245 else 0; v[y, x0:x1] = v[y, x1:x1 + x1 - x0][::-1] if not r else v[y, x0:x1]
    v[245:305, 262:323] = v[245:305, 190:251]; v[205:246, 318:368] = v[205:246, 414:464]; v[205:228, 300:318] = v[205:228, 414:432]; v[228:246, 302:320] = v[228:246, 230:248]; return Image.fromarray(v)
BG = clean(); HERO = hero('idle_0')
def dark():                                                 # the darker place of the first test, on its left the black bird of that day
    j = Image.open(R3).convert('RGB').crop((0, 0, 960, 540)).resize((640, 360), 0); v = np.array(j); v[225:296, 0:105] = v[225:296, 250:145:-1] if 0 else v[225:296, 105:210][:, ::-1]; return j, Image.fromarray(v)
def crowd(n, x=206): v = BG.copy(); place(v, n); q = HERO; paste(v, q, x, 306 - q.height); return v
def look():
    names, cells = build(); D = dict(zip(names, cells)); d0, d1 = dark(); N = [d0, crowd(old('sleeper')), crowd(D['sleep_0']), crowd(D['sleep_3']), place(d1.copy(), D['sleep_3'], 8, 297), crowd(D['twitch_1'])]; C = [(0, 190, 200, 305)] + [(186, 196, 386, 311)] * 3 + [(0, 190, 200, 305), (186, 196, 386, 311)]
    o = Image.new('RGB', (1930, 1085 + 350), (16, 14, 14))
    for i, q in enumerate(N): o.paste(q, (i % 3 * 645, i // 3 * 365)); o.paste(q.crop(C[i]).resize((640 if 0 else 600, 345), 0), (i % 3 * 645, 735 + i // 3 * 350))
    o.save(f'{H}/bird_look.png'); return D
def film(D):
    br = [(f'sleep_{i}', c[3]) for i, c in enumerate(CYCLE)]; st = [(f'twitch_{i}', c[1]) for i, c in enumerate(STIR)]; wk = next(c for c in json.load(open(os.path.dirname(SRC) + '/Clips_sleeper.json'))['clips'] if c['clip'].endswith('wake')); wk = list(zip(wk['frames'], wk['time'])); fr, ms = [], []; today = crowd(old('sleeper'), 190).crop((170, 190, 390, 312)); x = 130.
    for n, t in br * 2 + st + br[:1] + wk + [('wake_29', 900)]:
        v = crowd(D[n], 190).crop((170, 190, 390, 312)); o = Image.new('RGB', (884, 244), (16, 14, 14)); o.paste(today.resize((440, 244), 0), (0, 0)); o.paste(v.resize((440, 244), 0), (444, 0)); fr.append(o); ms.append(max(20, round(t / 10) * 10))
    pal = Image.new('RGB', (884, 244 * 3)); [pal.paste(fr[i], (0, k * 244)) for k, i in enumerate((3, 22, len(fr) - 1))]; pal = pal.quantize(255); fr = [f.quantize(palette=pal, dither=0) for f in fr]; fr[0].save(f'{H}/bird.gif', save_all=True, append_images=fr[1:], duration=ms, loop=0); print('gif', len(fr), sum(ms), 'ms; one breath', sum(c[3] for c in CYCLE))
if __name__ == '__main__': film(look())
