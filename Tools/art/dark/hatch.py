# The strokes that lie over the whole game (Assets/Shaders/Ink.shader): noise dragged along lines that bend slowly, and
# that fits onto itself on all four sides. R: long strokes, G: the same kind crossing them. Every grey is equally common,
# so "ink where the light is stronger than the paper" covers exactly as much paper as there is light.
#   py -3 Tools/art/dark/hatch.py        writes Assets/Sprites/World/Ink/Hatch.png
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 2048


def layer(seed, base, length, fine):
    r = np.random.default_rng(seed); n = nd.gaussian_filter(r.standard_normal((N, N)).astype(np.float32), fine, mode='wrap'); y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi
    a = base + .30 * np.sin(2 * x + 1.3 * np.sin(y)) + .22 * np.cos(3 * y + x) + .14 * np.sin(5 * x - 3 * y); c, d = np.cos(a), np.sin(a); out = n.copy()
    cut = nd.gaussian_filter(r.standard_normal((N, N)), 5, mode='wrap'); cut /= cut.std() # the pen leaves the paper
    for sg in (1, -1):
        px, py = np.meshgrid(np.arange(N, dtype=float), np.arange(N, dtype=float))
        for _ in range(length): i, j = py.astype(int) % N, px.astype(int) % N; px += sg * c[i, j]; py += sg * d[i, j]; out += n[py.astype(int) % N, px.astype(int) % N]
    out = out / out.std() + .45 * cut; q = np.empty(N * N); q[np.argsort(out, None)] = np.linspace(0, 1, N * N); return q.reshape(N, N)


if __name__ == '__main__':
    a, b = layer(3, -.25, 24, 1.05), layer(8, 1.05, 17, 1.05); o = sys.argv[1] if len(sys.argv) > 1 else 'Assets/Sprites/World/Ink/Hatch.png'; os.makedirs(os.path.dirname(o), exist_ok=True)
    Image.fromarray((np.dstack([a, b, a * 0]) * 255).astype(np.uint8)).save(o); print(o)
