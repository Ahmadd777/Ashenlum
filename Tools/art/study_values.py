# How dark, how colourful and how restless our own pictures are, counted the way `values()` in Tools/watch/watch.js
# counts a video, so that both can stand in one table (Docs/study/art.md).
#   py -3 Tools/art/study_values.py                       every picture in Temp/tour
#   py -3 Tools/art/study_values.py Emberfall_1 BossMire  only names that begin like this
#   py -3 Tools/art/study_values.py --box Temp/tour/Emberfall_1.png 1170,850,1270,960   one body against what is round it
#   py -3 Tools/art/study_values.py --squint out.jpg a.png b.png    small, grey and blurred: what is left in half a second
# Brightness runs from 0 black to 100 white, on the screen's own scale (no gamma taken off).
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

W, H = 320, 180
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def small(path):
    return np.asarray(Image.open(path).convert("RGB").resize((W, H), Image.BILINEAR), dtype=float)


def light(d):
    return (0.3 * d[..., 0] + 0.59 * d[..., 1] + 0.11 * d[..., 2]) / 2.55


def colour(d):
    hi, lo = d.max(-1), d.min(-1)
    return np.where(hi > 0, (hi - lo) / np.maximum(hi, 1), 0)


# How much a dot differs from its neighbours: 0 is a flat wall, 10 and more is a wall that wriggles.
def restless(l):
    return (np.abs(np.diff(l, axis=1))[:-1] + np.abs(np.diff(l, axis=0))[:, :-1]) / 2


# Share of the 16 x 9 blocks of the picture that are black and hold no shape at all.
def dead(l):
    b = l.reshape(9, H // 9, 16, W // 16).transpose(0, 2, 1, 3).reshape(144, -1)
    return 100 * ((np.median(b, 1) < 8) & (np.quantile(b, .95, 1) - np.quantile(b, .05, 1) < 3)).mean()


def whole(path):
    d = small(path); l = light(d); q = lambda f: np.quantile(l, f)
    # Colour that can be seen: strong and not black.
    seen = (colour(d) > .35) & (l > 12)
    return dict(d10=q(.1), mid=q(.5), b10=q(.9), top=q(.99), black=100 * (l < 8).mean(), grey=100 * ((l >= 15) & (l <= 60)).mean(),
                col=100 * colour(d).mean(), seen=100 * seen.mean(), busy=restless(l).mean(), dead=dead(l))


# A tight box on a body, in the pixels of the picture. Compared with the ring round it, half a box wide on every side.
def body(path, box):
    im = Image.open(path); d = small(path); l = light(d); r = restless(np.pad(l, ((0, 1), (0, 1)), "edge"))
    x0, y0, x1, y1 = [int(round(v * s)) for v, s in zip(box, (W / im.width, H / im.height) * 2)]
    x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1); w, h = max(3, (x1 - x0) // 2), max(3, (y1 - y0) // 2)
    ring = np.zeros((H, W), bool); ring[max(0, y0 - h):y1 + h, max(0, x0 - w):x1 + w] = True; ring[y0:y1, x0:x1] = False
    b = l[y0:y1, x0:x1]
    return dict(body=np.median(b), body10=np.quantile(b, .1), body90=np.quantile(b, .9), ring=np.median(l[ring]), ring10=np.quantile(l[ring], .1), ring90=np.quantile(l[ring], .9),
                apart=abs(b.mean() - l[ring].mean()), noise=r[ring].mean(), inside=r[y0:y1, x0:x1].mean())


def say(name, d):
    print(f"{name:24s}" + "  ".join(f"{k} {v:4.1f}" if v < 10 else f"{k} {v:4.0f}" for k, v in d.items()))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--box":
        for b in a[2:]:
            say(b, body(a[1], [float(v) for v in b.split(",")]))
    elif a and a[0] == "--squint":
        n = len(a) - 2; out = Image.new("RGB", (480 * 2, 270 * n))
        for i, p in enumerate(a[2:]):
            im = Image.open(p).convert("RGB").resize((480, 270), Image.LANCZOS)
            out.paste(im, (0, 270 * i)); out.paste(im.convert("L").filter(ImageFilter.GaussianBlur(6)), (480, 270 * i))
        out.save(a[1], quality=88)
    else:
        files = sorted(glob.glob(os.path.join(ROOT, "Temp", "tour", "*.png"))); rows = []
        for f in files:
            n = os.path.basename(f)[:-4]
            if a and not any(n.startswith(x) for x in a):
                continue
            r = whole(f); rows.append(r); say(n, r)
        if len(rows) > 1:
            say("MIDDLE OF ALL", {k: float(np.median([r[k] for r in rows])) for k in rows[0]})
