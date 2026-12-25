# The bird's pictures as a short moving one: it comes creeping, warns, bites, and goes on. For looking at, not for the game.
import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from move import TMP, GY, PY
from brush import ash, floor
K = .4; W, H = 1180, 500; gy = 440
bg = (np.clip(floor(ash(W, H, light=(.3, .25)), gy, edge=.62, thick=3), 0, 1) * 255).astype('u1'); bg = Image.fromarray(bg[..., :3])
step = 190 / .64 / 8 * K; x = 470.; out = []; ms = []
def put(n, d):
    im = Image.open(os.path.join(TMP, n + '.png')); f = bg.copy(); f.paste(im, (int(x), int(gy - (GY + PY) * K)), im); out.append(f); ms.append(d)
for r in range(2):
    for i in range(8): put(f'walk_{i}', 90); x -= step
put('warn_0', 90); put('warn_1', 90); put('warn_2', 90); put('warn_3', 420); put('warn_2', 110)
put('bite_0', 40); x -= 40; put('bite_1', 260); put('bite_2', 130)
for i in range(4): put(f'idle_{i}', 160)
pal = out[14].quantize(96, dither=Image.Dither.NONE); q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in out]
q[0].save(sys.argv[1], save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True); print(len(q), os.path.getsize(sys.argv[1]) // 1024, 'KB')
s = Image.new('RGB', (W, H * 2)); s.paste(out[5], (0, 0)); s.paste(out[-6], (0, H)); s.save(os.path.join(TMP, 'look.png'))
