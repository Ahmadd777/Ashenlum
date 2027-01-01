import sys; from PIL import Image
# peek.py sheet sky x y w h scale
p, sky, x, y, w, h, k = sys.argv[1:8]; x, y, w, h, k = map(int, (x, y, w, h, k)); a = Image.open(p).convert('RGBA'); b = Image.new('RGBA', (w, h), (150, 150, 125, 255))
if sky != '-': b.paste(Image.open(sky).convert('RGBA'), (0, -y))
c = a.crop((x, y, x + w, y + h)); b.paste(c, (0, 0), c); b.convert('RGB').resize((w * k, h * k), 0).save('/tmp/s/peek.png')
