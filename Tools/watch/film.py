"""Cuts a short film for the phone: how a place looked, how it looks now, and one moment slowly and from near.
   py -3 Tools/watch/film.py out.mp4 played.mp4 from-to near=from-to@x,y before1.png before2.png ...
   Times in seconds. x,y: the middle of the close look, in the 1280x720 picture. Needs PyAV and PIL."""
import re, sys
import av, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1280, 720, 30
FONT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 54)
WORD = dict(before='\uFEDE\uFE92\uFED7', now='\uFEAA\uFECC\uFE91')      # Arabic, already joined and turned round, because PIL draws from the left
def label(im, word):
    d = ImageDraw.Draw(im); t = WORD[word]; a, b, c, e = d.textbbox((0, 0), t, font=FONT); x, y = W - 40 - (c - a), H - 110
    d.rectangle([x - 22, y - 12, x + c - a + 22, y + 70], fill=(8, 8, 12) if word == 'before' else (196, 98, 28)); d.text((x - a, y + 29 - (b + e) / 2), t, font=FONT, fill=(255, 255, 255)); return im
def read(path):
    with av.open(path) as f: return [x.to_ndarray(format='rgb24') for x in f.decode(video=0)]
def main():
    out, played, span, near = sys.argv[1:5]; a, b = map(float, span.split('-')); na, nb, nx, ny = map(float, re.match(r'near=([\d.]+)-([\d.]+)@(\d+),(\d+)', near).groups()); frames = read(played); film = []
    for p in sys.argv[5:]:
        im = Image.open(p).convert('RGB'); im = im.resize((W, H), Image.NEAREST if im.width % W == 0 else Image.BOX); film += [np.asarray(label(im, 'before'))] * int(1.9 * FPS)
    for i, f in enumerate(frames[int(a * FPS):int(b * FPS)]): film.append(np.asarray(label(Image.fromarray(f), 'now')) if i < 2.2 * FPS else f)
    w, h = W // 2, H // 2; x, y = int(np.clip(nx - w / 2, 0, W - w)) // 2 * 2, int(np.clip(ny - h / 2, 0, H - h)) // 2 * 2
    for f in frames[int(na * FPS):int(nb * FPS)]: film += [np.repeat(np.repeat(f[y:y + h, x:x + w], 2, 0), 2, 1)] * 2      # half as fast, twice as near
    with av.open(out, 'w') as f:
        s = f.add_stream('libx264', rate=FPS); s.width, s.height, s.pix_fmt = W, H, 'yuv420p'; s.options = dict(crf='17', preset='slow', movflags='+faststart')
        for q in film: [f.mux(p) for p in s.encode(av.VideoFrame.from_ndarray(np.ascontiguousarray(q), format='rgb24'))]
        [f.mux(p) for p in s.encode()]
    print(out, round(len(film) / FPS, 1), 's')
main()
