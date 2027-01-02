# the real shop screen with the new pieces; the old board comes off where nothing stands before it
import json, sys; sys.dont_write_bytecode = True
from PIL import Image; import numpy as np, os
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OLD = '/tmp/s/shop_old/'; L = lambda p: Image.open(p).convert('RGBA'); PIECES = json.load(open(f'{ART}/shop/shop_pieces.json'))['pieces']
def board(d): o = Image.new('RGBA', (1024, 992)); [o.paste(L(f'{d}{n}.png'), q) for n, q in (('g_01_00', (0, 0)), ('g_02_00', (512, 0)), ('g_01_01', (0, 512)), ('g_02_01', (512, 512)))]; return o
REAL = np.asarray(Image.open('/root/real3/Docs/Studio/Test/real_screens_3/s_counter.png').convert('RGB').resize((640, 360), 0)).astype(int); B0 = board(OLD); _a = np.asarray(B0).astype(int)
_s = max(((np.abs(_a[oy:oy + 360:3, ox:ox + 640:3, :3] - REAL[::3, ::3]).sum(2)[_a[oy:oy + 360:3, ox:ox + 640:3, 3] > 0] < 8).sum(), ox, oy) for ox in range(-0, 20) for oy in range(330, 375)); OX, OY = _s[1:]
def frame(t):
    b = board(f'{ART}/shop/')
    for p in PIECES:
        n = p['files']; 
        if len(n) > 1: T = sum(p['ms']); u = t % T; k = next(i for i in range(len(n)) if u < sum(p['ms'][:i + 1]))
        else: k = 0
        im = L(f'{ART}/shop/{n[k]}.png'); b.alpha_composite(im, (round((p['at'][0] - 177.8) * 16), round((71.4 - p['at'][1]) * 16) - im.height))
    n = np.asarray(b).astype(int)[OY:OY + 360, OX:OX + 640]; o = _a[OY:OY + 360, OX:OX + 640]; same = (np.abs(o[..., :3] - REAL).sum(2) < 8) & (o[..., 3] > 0); r = REAL.copy(); ch = same & (n[..., 3] > 0); r[ch] = n[ch][:, :3]; return Image.fromarray(r.astype('u1'))
if __name__ == '__main__':
    G = [frame(t).crop((150, 50, 550, 300)).resize((800, 500), 0) for t in range(0, 2580, 10)]; F, D = [G[0]], [10]
    for g in G[1:]:
        if np.array_equal(np.asarray(g), np.asarray(F[-1])): D[-1] += 10
        else: F.append(g); D.append(10)
    F[0].save(f'{ART}/shop/shop_live.gif', save_all=True, append_images=F[1:], duration=D, loop=0); print(len(F), sum(D));
    print(_s); f = frame(0); f.save('/tmp/s/shop3.png'); o = Image.new('RGB', (1600, 1290)); o.paste(f.crop((200, 60, 540, 300)).resize((1020, 720), 0), (0, 0)); [o.paste(frame(t).crop((285, 72, 415, 170)).resize((520, 392), 0), (1030 if k < 2 else (k - 2) * 530, (k * 400) if k < 2 else 800)) for k, t in enumerate((0, 120, 210, 340))]; o.save('/tmp/s/h.png')
