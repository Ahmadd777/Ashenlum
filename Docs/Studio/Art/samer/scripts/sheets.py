# Lays the proofs together: before/after at 2x, and the rounds (kept in /tmp/s/rounds while working).
import glob, os
from PIL import Image, ImageDraw, ImageFont
from view import *
F = ImageFont.load_default(); R = '/tmp/s/rounds/'
def tag(im, t): d = ImageDraw.Draw(im); w = int(d.textlength(t, F)) + 8; d.rectangle([4, im.height - 18, 4 + w, im.height - 4], fill=(10, 10, 14)); d.text((8, im.height - 17), t, fill=(230, 225, 200), font=F); return im
def pair(f, L, out): o = Image.new('RGB', (len(L) * 646 - 6, 726), (10, 10, 14)); [o.paste(tag(f(n, **q), 'after' if n else 'before'), (i * 646, n * 366)) for i, q in enumerate(L) for n in (0, 1)]; o.resize((o.width * 2, o.height * 2), 0).save(out)
pair(ember, [EM[0], EM[2], EM[3], EU[1]], f'{ART}/before_after_emberfall.png'); pair(town, [TO[1], TO[0], TO[3]], f'{ART}/before_after_town.png')
def rounds(fs, out): I = [tag(Image.open(f).convert('RGB'), t) for f, t in fs if os.path.exists(f)]; W_ = max(i.width for i in I); o = Image.new('RGB', (W_, sum(i.height + 6 for i in I)), (10, 10, 14)); y = 0; [(o.paste(i, (0, sum(k.height + 6 for k in I[:n])))) for n, i in enumerate(I)]; o.save(out)
if os.path.isdir(R): rounds([(f'{R}e1b.png', 'round 1'), (f'{R}e2.png', 'round 2: mourners, bird behind trees'), (f'{R}e2b.png', 'round 2: under the earth'), (f'{R}e3.png', 'round 3: ledges'), (f'{R}e3b.png', 'round 3'), (f'{R}e4b.png', 'round 4: jointed talons, new roots'), (f'{R}e5.png', 'round 5: the burnt city has windows'), (f'{R}e5b.png', 'round 5'), (f'{R}e6b.png', 'round 6: supports, darker talons'), (f'{R}e7.png', 'round 7: one landmark for each stretch, back_open_1 at .8'), (f'{R}e7b.png', 'round 7: final')], f'{ART}/rounds_emberfall.png'); rounds([(f'{R}t{i}.png', f'round {i}') for i in range(1, 7)], f'{ART}/rounds_town.png')
