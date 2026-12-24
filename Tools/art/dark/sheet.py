# The pictures side by side, to look at: py -3 sheet.py out.png name name ...
import sys; from PIL import Image; import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Docs', 'concept', 'last_spark'); ims = [Image.open(os.path.join(D, n + '.webp')) for n in sys.argv[2:]]
H = 640; ims = [i.resize((int(i.width * H / i.height), H)) for i in ims]; W = 1900; rows = [[]]
for i in ims:
    if sum(j.width + 8 for j in rows[-1]) + i.width > W and rows[-1]: rows.append([])
    rows[-1].append(i)
o = Image.new('RGB', (max(sum(j.width + 8 for j in r) for r in rows), len(rows) * (H + 8)), (60, 60, 70))
for k, r in enumerate(rows):
    x = 0
    for j in r: o.paste(j, (x, k * (H + 8))); x += j.width + 8
o.save(sys.argv[1])
