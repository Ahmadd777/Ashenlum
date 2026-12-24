"""Lays out what Watcher.cs recorded: pictures with their times, the sound of the game under each row.
   py -3 Tools/watch/sheet.py first_minute        reads Temp/watch/first_minute, writes Temp/watch/first_minute.png"""
import csv, glob, math, os, sys
from PIL import Image, ImageDraw
name, cols, W, H, S = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8, 240, 135, 60
base = os.path.join('Temp', 'watch', name)
shots = sorted(glob.glob(base + '/*.png'))
times = [float(os.path.basename(p)[4:-4]) for p in shots]
gap = (times[-1] - times[0]) / max(1, len(times) - 1)
rows = math.ceil(len(shots) / cols)
sheet = Image.new('RGB', (W * cols, rows * (H + S))); d = ImageDraw.Draw(sheet)
def place(t):
    k = max(0, (t - times[0]) / gap); r = int(k // cols); return (k - r * cols) * W, r * (H + S)
sound = [[float(x) for x in r] for r in csv.reader(open(base + '/sound.csv'))]
top = max([r[1] for r in sound] + [1e-6])
for r in sound:
    x, y = place(r[0])
    if y >= sheet.height: continue
    for i, n in enumerate(r[2:]):
        b = max(0, min(255, 255 + 42 * math.log10(n + 1e-7)))
        if b > 40: d.rectangle([x, y + H + S - (i + 1) * S / 48, x + 7, y + H + S - i * S / 48], fill=(int(b), int(min(255, 330 - b)) if b > 150 else int(b), 40))
for r in sound:
    x, y = place(r[0]); d.rectangle([x, y + H + S - 2 - r[1] / top * (S - 4), x + 3, y + H + S - r[1] / top * (S - 4)], fill='white')
for i, p in enumerate(shots):
    at = ((i % cols) * W, i // cols * (H + S)); sheet.paste(Image.open(p).convert('RGB').resize((W, H)), at); d.text((at[0] + 4, at[1] + 2), str(times[i]), fill='yellow')
sheet.save(base + '.png'); print(base + '.png', len(shots), 'pictures, loudest', round(top, 4), 'silent share', round(sum(r[1] < 1e-4 for r in sound) / len(sound), 2))
