# The Kiwi three times on one path: as the game has it today, Dima's new one, mine. Code times: .75 warning, 16 u/s for .66 s, then velocity 0 at once.    python3 preview_kiwi.py OUT.mp4 | strip A B STEP X0 | feet
import sys; sys.dont_write_bytecode = True
import os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
import preview_foes as P, foes_flow as F, kit
DIMA = os.path.join(F.ROOT, 'Docs', 'Studio', 'Art', 'dima'); HERO = kit.hero().transpose(0); CW, CH, FL = 320, 60, 51
short = lambda f: {c['clip'].split('/')[-1].lower(): c for c in json.load(open(f))['items'] if 'Kiwi' in c['clip']}
ROWS = [('TODAY', P.cells(f'{P.SH}/Kiwi.json', f'{P.GAME}/Kiwi.png'), short(f'{P.SH}/Clips.json')), ('DIMA', P.cells(f'{DIMA}/Kiwi.json', f'{DIMA}/Kiwi.png'), short(f'{DIMA}/Clips_kiwi.json')), ('NOW', P.cells(f'{F.HERE}/Kiwi/Kiwi.json', f'{F.HERE}/Kiwi/Kiwi.png'), short(f'{F.HERE}/Clips_kiwi.json'))]
L = [('walk', .8, 89, -24, -1), ('turn', .24, 70, 0, 1), ('peck', 1.1, 70, 0, 1), ('notice', .5, 70, 0, 1), ('chase', .6, 70, 40, 1), ('prepare', .75, 94, 0, 1), ('attack', .66, 94, 256, 1), ('skid', .99, 263, 0, 1), ('turn', .24, 263, 0, -1), ('walk', .5, 263, -24, -1), ('hurt', .26, 251, 0, -1), ('walk', .3, 251, -24, -1), ('dead', 1.8, 244, 0, -1)]; END = sum(q[1] for q in L)
def still(t):
    im = Image.new('RGB', (CW, CH * 3), (16, 14, 22)); T = 0; said = []
    for clip, d, x, v, face in L:
        if t < T + d - 1e-9: break
        T += d
    u = min(t - T, d); x = round(x + v * u)
    for r, (name, (G, px, py), B) in enumerate(ROWS):
        b = Image.new('RGB', (CW, CH - 2), (112, 104, 116)); q = ImageDraw.Draw(b); q.rectangle((0, FL + 1, CW, CH), fill=(38, 35, 48)); [q.line((i, FL + 2, i, FL + 4), fill=(110, 104, 122)) for i in range(0, CW, 16)]; b.paste(HERO, (300 - HERO.width // 2, FL + 1 - HERO.height), HERO)
        c = B.get(clip); s = u * 100 + 1e-6; n = ('walk_0' if not c else c['frames'][max(i for i, a in enumerate(c['at']) if a <= (s % c['end'] if c['loop'] else s))]); g = G[n]; said.append(n); g = g if face > 0 else g.transpose(0); low = LOW[r]
        b.paste(g, (x - (px if face > 0 else g.width - 1 - px), FL - low), g); im.paste(b, (0, r * CH))
    return im, clip, said
LOW = [max(np.nonzero(np.array(G[f'walk_{i}'])[..., 3].any(1))[0].max() for i in range(6)) for _, (G, px, py), _ in ROWS]
def feet():                                                 # every flat sole in the run, where it is on the ground from picture to picture
    G, px, py = ROWS[2][1]; c = ROWS[2][2]['attack']
    for k in range(9):
        i = k % 8; a = np.array(G[c['frames'][i]])[..., 3] > 0; at = (c['at'][i] + 20 * (k // 8)) / 100; xs = np.nonzero(a[LOW[2]])[0]; print(f'{at:.2f} {c["frames"][i]:6} soles in the cell', (xs - px).tolist(), '| on the ground', [round(float(q - px + 256 * at), 1) for q in xs])
if __name__ == '__main__':
    if sys.argv[1] == 'feet': feet()
    elif sys.argv[1] == 'strip':
        a, b, st, x0 = map(float, sys.argv[2:6]); I = np.arange(a, b, st); o = Image.new('RGB', (5 * 390, -(-len(I) // 5) * 560)); d = ImageDraw.Draw(o)
        for i, t in enumerate(I): im, cl, s = still(t); z = im.crop((int(x0), 0, int(x0) + 128, CH * 3)).resize((384, 540), 0); o.paste(z, (i % 5 * 390, i // 5 * 560)); d.text((i % 5 * 390 + 3, i // 5 * 560 + 541), f'{t:.2f} {cl} ' + ' / '.join(s), fill=(255, 255, 140))
        o.save('/tmp/t/ks.png')
    else:
        f = ImageFont.load_default(28); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
        for k in (1, 4):
            for i in range(int(END * 60 * k)):
                im, cl, s = still(i / 60 / k); b = im.resize((1920, 1080), 0); d = ImageDraw.Draw(b); [d.text((14, 8 + r * 360), R[0], fill=(250, 240, 210), font=f) for r, R in enumerate(ROWS)]; d.text((1500, 8), f'{cl}   ' + ('true speed' if k == 1 else '1/4 speed'), fill=(250, 240, 210), font=f); p.stdin.write(b.tobytes())
        p.stdin.close(); print('ffmpeg', p.wait(), END * 5, 's')
