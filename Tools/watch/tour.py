# The pictures of Playtest.Tour on one sheet. py -3 Tools/watch/tour.py [names like Mire_1,Mire_2 or nothing for all] [columns] [width]
import glob, os, sys
from PIL import Image, ImageDraw
a = sys.argv[1:]; fs = [f'Temp/tour/{n}.png' for n in a[0].split(',')] if a and a[0] else sorted(glob.glob('Temp/tour/*.png')); fs = [f for f in fs if os.path.exists(f)]; c = int(a[1]) if len(a) > 1 else 4; w = int(a[2]) if len(a) > 2 else 640; h = w * 9 // 16
s = Image.new('RGB', (w * c, h * -(-len(fs) // c)))
for i, f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h)); ImageDraw.Draw(s).text((i % c * w + 6, i // c * h + h - 14), os.path.basename(f)[:-4], fill=(90, 190, 255))
s.save('Temp/art/tour.png'); print(s.size)
