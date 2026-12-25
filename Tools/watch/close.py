# py -3 Tools/watch/close.py name every first count cols: cut-outs of the middle of a filmed test, big enough to judge a figure.
import sys, glob
from PIL import Image
name, every, first, count, cols = sys.argv[1], *map(int, sys.argv[2:6]); f = sorted(glob.glob(f'Temp/watch/{name}/*.jpg') + glob.glob(f'Temp/watch/{name}/*.png'))[first::every][:count]
ims = [Image.open(x).convert('RGB') for x in f]; w, h = ims[0].size; b = (int(w * .36), int(h * .30), int(w * .64), int(h * .72)); s = (470, int(470 * (b[3] - b[1]) / (b[2] - b[0])))
o = Image.new('RGB', (s[0] * cols, s[1] * -(-len(ims) // cols))); [o.paste(m.crop(b).resize(s), ((i % cols) * s[0], (i // cols) * s[1])) for i, m in enumerate(ims)]
o.save('Temp/shots/s.png'); print(len(f), o.size)
