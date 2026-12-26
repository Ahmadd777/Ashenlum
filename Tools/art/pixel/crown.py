# Where the fire sits on his head in every picture of the small hero, in dots from the middle he turns around. For Assets/Scripts/World/Cave/CaveFlame.cs.
#   py -3 Tools/art/pixel/crown.py    -> Assets/Resources/Pixel/Crown.txt
import os, re, numpy as np
from PIL import Image
from scipy import ndimage as nd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); P = os.path.join(ROOT, 'Assets', 'Resources', 'Pixel')
a = np.asarray(Image.open(f'{P}/Hero.png').convert('RGBA')).astype(int); meta = open(f'{P}/Hero.png.meta', encoding='utf8').read(); out = []
for m in re.finditer(r'name: (\w+)\n\s+rect:\n\s+serializedVersion: 2\n\s+x: ([\d.]+)\n\s+y: ([\d.]+)\n\s+width: ([\d.]+)\n\s+height: ([\d.]+)\n\s+alignment: \d+\n\s+pivot: \{x: ([\d.-]+), y: ([\d.-]+)\}', meta):
    n = m[1]; x, y, w, h, px, py = map(float, m.groups()[1:]); q = a[int(a.shape[0] - y - h):int(a.shape[0] - y), int(x):int(x + w)]
    fire = (q[..., 3] > 0) & (q[..., 0] > 190) & (q[..., 2] < 130) & (q[..., 0] - q[..., 2] > 90); l, k = nd.label(fire, np.ones((3, 3)))
    if k == 0: continue
    s = nd.sum(fire, l, range(1, k + 1)); ys, xs = np.where(l == 1 + int(np.argmax(s))); base = ys >= np.percentile(ys, 55)
    out.append(f'{n} {xs[base].mean() + .5 - px * w:.1f} {h - ys[base].mean() - .5 - py * h:.1f}')
open(f'{P}/Crown.txt', 'w', newline='\n').write('\n'.join(out) + '\n'); print(len(out), out[:12])
