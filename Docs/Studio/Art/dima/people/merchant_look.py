# the merchant in Samer's shop, before and after, in the same place and beside the same hero
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, '/root/ash/Docs/Studio/Art/samer/scripts')
from shop_view import *
ME = '/root/ash/Docs/Studio/Art/dima/people'; eye = (203, 35); out = []
for i in (None, 0, 1, 2):
    v = shop(True, eye, (202, 31.2), (207, 31.2) if i is None else None)
    if i is not None: at(v, load(f'{ME}/traveller_{i}.png'), eye, 207 - 26 / 16, 31.1)
    out.append(v.crop((240, 110, 500, 250)))
o = Image.new('RGB', (524, 284), (20, 18, 24)); [o.paste(q, (i % 2 * 264, i // 2 * 144)) for i, q in enumerate(out)]; o.resize((1572, 852), 0).save(f'{ME}/merchant_before_after.png')
v = shop(True, (196, 37), (199, 31.2)); at(v, load(f'{ME}/traveller_0.png'), (196, 37), 206 - 26 / 16, 31.1); v.resize((1280, 720), 0).save(f'{ME}/looks/merchant_screen.png')
