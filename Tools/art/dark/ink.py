# Dark pictures in ink. Every thing put on the plate has a height, a slope and a direction of its strokes; then the
# lights are worked out like in a real room, and the result is scratched white out of black: more light, more strokes.
# Only fire gives colour. Units are 1600 x 900 whatever the size of the plate.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.special import erf

TAU = 2 * np.pi
BONE, FIRE, COLD = np.array([.93, .90, .84]), np.array([1., .47, .12]), np.array([.62, .70, .80])


def curve(p, closed=True, k=9):
    """Smooth line through points. A point with a third value is a sharp corner."""
    p = [tuple(q) for q in p]
    n = len(p); out = []
    def cr(a, b, c, d):
        a, b, c, d = (np.array(q[:2], float) for q in (a, b, c, d))
        for t in np.linspace(0, 1, k, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    for i in range(n if closed else n - 1):
        b, c = p[i], p[(i + 1) % n]
        a = b if len(b) > 2 or (not closed and i == 0) else p[i - 1]
        d = c if len(c) > 2 or (not closed and i == n - 2) else p[(i + 2) % n]
        cr(a, b, c, d)
    if not closed: out.append(np.array(p[-1][:2], float))
    return np.array(out)


def fbm(h, w, cell, rng, octaves=4):
    y = np.zeros((h, w), np.float32); amp = 1
    for o in range(octaves):
        c = max(2, cell / 2 ** o); g = rng.random((int(h / c) + 4, int(w / c) + 4)).astype(np.float32)
        yy, xx = np.meshgrid(np.arange(h) / c + 1, np.arange(w) / c + 1, indexing='ij')
        y += amp * nd.map_coordinates(g, [yy, xx], order=1); amp *= .5
    return (y - y.min()) / (y.max() - y.min())


class Plate:
    def __init__(s, w=1600, h=900, k=1.6, seed=1):
        s.k, s.W, s.H = k, int(w * k), int(h * k); s.rng = np.random.default_rng(seed)
        f = lambda v=0.: np.full((s.H, s.W), v, np.float32)
        s.z, s.nx, s.ny, s.a, s.d, s.fog, s.em, s.back = f(-900), f(), f(), f(), f(), f(1), np.zeros((s.H, s.W, 3), np.float32), f()
        s.X, s.Y = np.meshgrid(np.arange(s.W, dtype=np.float32) / k, np.arange(s.H, dtype=np.float32) / k)
        s.lights = []; s.glows = []

    # ---- putting things on it
    def mask(s, pts):
        q = np.asarray(pts, float)[:, :2] * s.k; x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 3
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(s.W, x1), min(s.H, y1)
        if X1 - X0 < 2 or Y1 - Y0 < 2: return None
        im = Image.new('L', (X1 - X0, Y1 - Y0)); ImageDraw.Draw(im).polygon([tuple(v) for v in q - (X0, Y0)], fill=1)
        m = np.asarray(im, bool)
        return (slice(Y0, Y1), slice(X0, X1), m) if m.any() else None

    def shape(s, pts, z=0, puff=30, height=None, a=.8, ang=None, tilt=(0, 0), fog=0, edge=1.5, tex=None, smooth=True, rough=0, lum=None):
        """A solid thing. puff: how far from its edge it is round. ang: direction of the strokes (None: across the slope)."""
        got = s.mask(curve(pts) if smooth else pts)
        if got is None: return
        ys, xs, m = got; r = puff * s.k; height = puff if height is None else height
        d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1].astype(np.float32); u = np.clip(d / r, 0, 1); h = np.sqrt(1 - (1 - u) ** 2) * height
        if r > 6: h = nd.gaussian_filter(h, r * .12)
        if rough: h = h + rough * fbm(*h.shape, 26 * s.k, s.rng) * np.clip(d / 6, 0, 1)
        gy, gx = np.gradient(h, 1 / s.k); gx = np.clip(-gx, -3, 3) + tilt[0]; gy = np.clip(-gy, -3, 3) + tilt[1]
        A = a * np.clip(d / (edge * s.k), 0, 1) if edge else np.full(m.shape, a, np.float32)
        if tex is not None: A = A * tex(s.X[ys, xs], s.Y[ys, xs])
        dr = np.arctan2(gy, gx) + np.pi / 2 if ang is None else (ang(s.X[ys, xs], s.Y[ys, xs]) if callable(ang) else np.full(m.shape, ang, np.float32))
        for buf, v in ((s.z, z + h), (s.nx, gx), (s.ny, gy), (s.a, A), (s.d, dr), (s.fog, fog)): b = buf[ys, xs]; b[m] = v[m] if np.ndim(v) else v
        s.em[ys, xs][m] = 0 if lum is None else (np.asarray(lum) * (np.clip(d / (edge * s.k), 0, 1) if edge else np.ones(m.shape))[..., None])[m]
        return got

    def feather(s, x, y, l, w, ang, z=0, tilt=(0, 0), a=.8, fog=0, rag=.4, bend=0.):
        r = s.rng; n = 9; us = np.linspace(0, 1, n); prof = np.sin(np.pi * us ** .72) ** .8 * (1 - .15 * us); up, dn = [], []
        for u, q in zip(us, prof):
            c = bend * l * u * u
            up.append((u * l, c - w * .5 * q * (1 - rag * .5 * r.random() * (u > .3)))); dn.append((u * l, c + w * .5 * q * (1 - rag * .5 * r.random() * (u > .3))))
        pts = np.array(up + dn[::-1]); ca, sa = np.cos(ang), np.sin(ang); P = np.stack([x + pts[:, 0] * ca - pts[:, 1] * sa, y + pts[:, 0] * sa + pts[:, 1] * ca], 1)
        got = s.mask(P)
        if got is None: return
        ys, xs, m = got; dx, dy = s.X[ys, xs] - x, s.Y[ys, xs] - y; U = (dx * ca + dy * sa) / l; V = (-dx * sa + dy * ca - bend * l * U * U) / (w * .5)
        side = np.sign(V); v = np.abs(V); own = .55 * V
        barbs = .72 + .28 * np.sin((U * l - v * w * .55) * 1.15 + r.random() * 6)
        A = a * barbs * np.clip((1.02 - v) * w * s.k * .3, 0, 1) * (.55 + .6 * np.clip(U * 1.6, 0, 1)); shaft = v < (1.1 / (w * .5) + .03); A = np.where(shaft, a * 1.25, A)
        for buf, q in ((s.z, z + 3 * (1 - v)), (s.nx, tilt[0] - own * sa), (s.ny, tilt[1] + own * ca), (s.a, A), (s.d, ang + side * .6), (s.fog, fog)): b = buf[ys, xs]; b[m] = q[m] if np.ndim(q) else q
        s.em[ys, xs][m] = 0

    def coat(s, got, flow, size, gap=.42, a=.8, fog=0, z=2, rag=.4, wide=.36, only=None, vary=.25):
        """Cover a shape that is already there with feathers, tail end first, so that they lie like roof tiles."""
        ys, xs, m = got; nx, ny, zz = s.nx[ys, xs].copy(), s.ny[ys, xs].copy(), s.z[ys, xs].copy(); pts = []; r = s.rng
        y = 0
        while y < m.shape[0]:
            x = r.random() * 8; L0 = None
            while x < m.shape[1]:
                i, j = int(y), int(x); X, Y = (xs.start + j) / s.k, (ys.start + i) / s.k; L = size(X, Y); L0 = L if L0 is None else min(L0, L)
                if m[i, j] and (only is None or only(X, Y)): pts.append((X + r.normal() * L * .06, Y + r.normal() * L * .06, L * (1 + r.normal() * vary), nx[i, j], ny[i, j], zz[i, j]))
                x += max(3, L * wide * .95 * s.k)
            y += max(3, (L0 or 20) * gap * s.k * .6)
        e = 4
        key = lambda q: (lambda t: q[0] * np.cos(t) + q[1] * np.sin(t))(flow(q[0], q[1]))
        for X, Y, L, tx, ty, zz_ in sorted(pts, key=key, reverse=True):
            s.feather(X, Y, max(e, L), max(3, L * wide * (1 + r.normal() * .12)), flow(X, Y) + r.normal() * .13, zz_ + z, (np.clip(tx, -1.6, 1.6), np.clip(ty, -1.6, 1.6)), a * (1 + r.normal() * .16), fog, rag, r.normal() * .06)

    def limb(s, pts, widths, z=0, a=.7, fog=0, rough=0, ang=None, height=None, edge=1.5):
        """A branch, a root, a leg: a line with a width at each point."""
        p = curve(pts, False); w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6; nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        if rough: w = w * (1 + rough * nd.gaussian_filter1d(s.rng.normal(size=len(w)), 1.2))
        P = np.concatenate([p + nrm * w[:, None] / 2, (p - nrm * w[:, None] / 2)[::-1]]); A = np.arctan2(t[:, 1], t[:, 0])
        def along(X, Y):
            q = p[::3]; b = A[::3]; i = np.argmin((X[..., None] - q[:, 0]) ** 2 + (Y[..., None] - q[:, 1]) ** 2, -1) if X.size * len(q) < 6e7 else np.zeros(X.shape, int); return b[i]
        return s.shape(P, z, max(1.2, max(widths) / 2), height, a, along if ang is None else ang, fog=fog, smooth=False, edge=edge)

    def light(s, x, y, z, power, reach, c=FIRE, shadow=.8): s.lights.append((x, y, z, power, reach, np.asarray(c), shadow))
    def glow(s, x, y, r, power, c=FIRE, squash=1.): s.glows.append((x, y, r, power, np.asarray(c), squash))

    # ---- light, then ink
    def shade(s, ambient=.03, rim=None, mist=.0, mistc=COLD, sky=None):
        k = s.k; nl = 1 / np.sqrt(s.nx ** 2 + s.ny ** 2 + 1); solid = s.z > -800; rgb = np.zeros((s.H, s.W, 3), np.float32)
        low = nd.gaussian_filter(np.where(solid, s.z, s.z[solid].min() if solid.any() else 0), 9 * k); occ = np.clip(1 - np.clip(low - s.z, 0, 60) / 46, .12, 1)
        for x, y, z, p, reach, c, sh in s.lights:
            dx, dy, dz = x - s.X, y - s.Y, z - s.z; dz = np.where(solid, dz, z + 60); D = np.sqrt(dx ** 2 + dy ** 2 + dz ** 2) + 1
            lam = (s.nx * dx + s.ny * dy + dz) * nl / D; v = np.clip(lam * 1.1, 0, None) * p / (1 + (D / reach) ** 2)
            if sh:
                dark = np.zeros((s.H, s.W), np.float32); N = 26
                for i in range(1, N): # walk towards the light and see whether anything stands higher than the ray
                    q = (i / N) ** 1.6 * .92; Xi = np.clip((s.X + dx * q) * k, 0, s.W - 1).astype(np.int32); Yi = np.clip((s.Y + dy * q) * k, 0, s.H - 1).astype(np.int32)
                    dark = np.maximum(dark, np.clip((s.z[Yi, Xi] - (s.z + dz * q) - 5) / 26, 0, 1))
                v *= 1 - sh * nd.gaussian_filter(dark, 1.5 * k)
            rgb += (v * solid)[..., None] * c
        if rim: # a cold light from behind: only edges that look at it
            rx, ry, p, c = rim; m = np.hypot(rx, ry); e = np.clip((s.nx * rx + s.ny * ry) / m * nl - .45, 0, 1) * 2.2; rgb += (e ** 1.4 * p * solid)[..., None] * np.asarray(c)
        rgb += (ambient * solid)[..., None] * COLD * (.5 + .5 * nl)[..., None]
        rgb *= (s.a * occ)[..., None]
        rgb += s.em # what burns by itself
        if sky is not None: rgb += np.where(solid, 0, 1)[..., None] * sky
        air = np.zeros_like(rgb); cloud = .45 + .75 * fbm(s.H, s.W, 210 * k, s.rng, 5)
        for x, y, r, p, c, sq in s.glows: air += (p * np.exp(-np.sqrt(((s.X - x)) ** 2 + ((s.Y - y) / sq) ** 2) / r) * cloud)[..., None] * c
        air += (mist * cloud)[..., None] * mistc
        f = np.clip(s.fog, 0, 1)[..., None]; rgb = rgb * (1 - f * .93) + air * (.10 + .9 * f)
        return rgb

    def strokes(s, ang, length=22, seed=5, fine=.8):
        """Noise dragged along a direction: this is what the pen does."""
        r = np.random.default_rng(seed); n = nd.gaussian_filter(r.standard_normal((s.H, s.W)).astype(np.float32), fine * s.k / 1.6); c, d = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32); out = n.copy(); L = int(length * s.k / 1.6)
        for sg in (1, -1):
            x, y = np.meshgrid(np.arange(s.W, dtype=np.float32), np.arange(s.H, dtype=np.float32)); px, py = sg * c, sg * d
            for _ in range(L):
                xi, yi = np.clip(x, 0, s.W - 1).astype(np.int32), np.clip(y, 0, s.H - 1).astype(np.int32); cx, cy = c[yi, xi], d[yi, xi]; f = np.where(cx * px + cy * py < 0, -1, 1); px, py = cx * f, cy * f; x += px; y += py
                out += n[np.clip(y, 0, s.H - 1).astype(np.int32), np.clip(x, 0, s.W - 1).astype(np.int32)]
        loc = np.sqrt(nd.uniform_filter(out ** 2, 61)) + 1e-6
        return .5 * (1 + erf(out / loc / 1.414))

    def ink(s, rgb, gamma=.95, wash=.3, cross=True, backdir=None, hard=9, out=(1600, 900)):
        v = rgb.max(-1); hue = rgb / (v[..., None] + 1e-6); val = np.clip(1 - np.exp(-v * 1.5), 0, 1) ** gamma; solid = s.z > -800
        D = np.where(solid, s.d, backdir if backdir is not None else .12 * np.sin(s.X / 190) + .1 * np.cos(s.Y / 90))
        t = s.strokes(D); pen = np.clip((val * 1.12 - t) * hard * .5 + .5, 0, 1) * np.clip(val * 14, 0, 1)
        if cross: t2 = s.strokes(D + 1.15, 16, 9); pen = np.maximum(pen, np.clip((val * 1.35 - .5 - t2) * hard * .5 + .5, 0, 1))
        white = np.clip((val - .72) / .28, 0, 1)[..., None]; hue = hue * (1 - white * .75) + (hue * .35 + np.array([1, .93, .74]) * .65) * white * .75
        col = hue * (pen * (.35 + .65 * val))[..., None] + hue * (val ** 1.5 * wash)[..., None]
        zz = np.where(solid, s.z, -300); e = nd.maximum_filter(zz, 3) - zz; col *= (1 - np.clip((e - 9) / 14, 0, 1) * .85)[..., None] # ink line round what stands in front
        paper = np.array([.027, .024, .032]); img = np.clip(paper + col * (1 - paper), 0, 1)
        im = Image.fromarray((img ** .92 * 255).astype(np.uint8))
        return im.resize(out, Image.LANCZOS) if out else im


class Rig:
    """Draws in the creature's own measures: feet at 0,0, up is minus, it looks to the right; f = -1 turns it round."""
    def __init__(r, p, x, y, s=1., f=1, z=0, fog=0, lean=0.): r.p, r.x, r.y, r.s, r.f, r.z, r.fog, r.c, r.n, r.lean = p, x, y, s, f, z, fog, np.cos(lean), np.sin(lean), lean
    def at(r, q): X, Y = q[0] * r.c - q[1] * r.n, q[0] * r.n + q[1] * r.c; return (r.x + X * r.s * r.f, r.y + Y * r.s) + tuple(q[2:])
    def back(r, X, Y): X = (X - r.x) / (r.s * r.f); Y = (Y - r.y) / r.s; return X * r.c + Y * r.n, -X * r.n + Y * r.c
    def turn(r, a): a = a + r.lean; return a if r.f > 0 else np.pi - a
    def shape(r, pts, z=0, puff=30, height=None, a=.8, ang=None, **o):
        g = None if ang is None else (lambda X, Y: r.turn(ang(*r.back(X, Y)))) if callable(ang) else r.turn(ang); o.setdefault('edge', max(.7, 1.5 * min(1, r.s)))
        return r.p.shape([r.at(q) for q in pts], r.z + z * r.s, max(1, puff * r.s), None if height is None else height * r.s, a, g, fog=r.fog, **o)
    def coat(r, got, flow, size, a=.8, z=2, only=None, **o):
        if got: r.p.coat(got, lambda X, Y: r.turn(flow(*r.back(X, Y))), lambda X, Y: size(*r.back(X, Y)) * r.s, a=a, fog=r.fog, z=z * r.s, only=(lambda X, Y: only(*r.back(X, Y))) if only else None, **o)
    def limb(r, pts, widths, z=0, a=.7, **o): return r.p.limb([r.at(q) for q in pts], [w * r.s for w in widths], r.z + z * r.s, a, r.fog, **o)
    def feather(r, x, y, l, w, ang, z=0, tilt=(0, 0), a=.8, rag=.4, bend=0.): X, Y = r.at((x, y)); r.p.feather(X, Y, l * r.s, w * r.s, r.turn(ang), r.z + z * r.s, (tilt[0] * r.f, tilt[1]), a, r.fog, rag, bend * r.f)
    def light(r, x, y, z, power, reach, c=FIRE, shadow=.8): X, Y = r.at((x, y)); r.p.light(X, Y, r.z + z * r.s, power, reach * r.s, c, shadow)
    def glow(r, x, y, rad, power, c=FIRE, squash=1.): X, Y = r.at((x, y)); r.p.glow(X, Y, rad * r.s, power, c, squash)
