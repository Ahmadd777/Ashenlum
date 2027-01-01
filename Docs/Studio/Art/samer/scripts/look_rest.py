# the story pieces where they will hang: look_hall.png, look_rest.png
from view import *; import view; from PIL import ImageDraw, ImageFont
F = ImageFont.load_default(18)
def tag(i, n): d = ImageDraw.Draw(i); d.rectangle([6, 6, 20 + d.textlength(n, F), 30], fill=(10, 10, 14)); d.text((13, 7), n, fill=(230, 225, 200), font=F); return i
def cut(i, x, y, w, h, z, n): return tag(i.crop((x, y, x + w, y + h)).resize((w * z, h * z), 0), n)
def sheet(rows, p):
    W_ = max(sum(i.width + 8 for i in r) for r in rows); o = Image.new('RGB', (W_, sum(max(i.height for i in r) + 8 for r in rows)), (10, 10, 14)); y = 0
    for r in rows:
        x = 0
        for i in r: o.paste(i, (x, y)); x += i.width + 8
        y += max(i.height for i in r) + 8
    o.save(p, optimize=True)
def change(**k):                                         # another picture in the same place
    base = story('Town'); return [dict(q, file=k.get(q['file'], q['file'])) for q in base if k.get(q['file'], 1)]
def shot(pieces, **q):
    old = view.story; view.story = lambda sc: pieces if sc == 'Town' else old(sc)
    try: return town3(True, **q)
    finally: view.story = old
def hall():
    h = town3(True, eye=(117.5, 64.85), hero=(108.5, 61)); l = town3(True, eye=(182.3, 64.85), hero=(181.3, 61)); c = load(f'{STORY}nails_close.png'); b = Image.new('RGBA', (160, 180), (46, 20, 24, 255)); b.alpha_composite(c, (32, 10))
    sheet([[cut(h, 150, 60, 430, 190, 4, 'the hall, 4x')], [cut(l, 245, 76, 216, 180, 3, 'last hall, 3x'), cut(b.convert('RGB'), 0, 0, 160, 180, 3, 'nails_close, 3x'), cut(h, 0, 0, 640, 360, 1, 'as in the game, 1x')]], f'{STORY}look_hall.png')
W3 = [n for n in ('win_boy', 'win_baker', 'win_rope_man', 'win_house_8', 'win_torn')]
def rest():
    off = change(**{n: 0 for n in W3[1:]}, lamp_lit='lamp_dark'); wo = change(win_torn=0); on = change(wax_shut='wax_gone'); R = []
    m0, m1 = (shot(p, eye=(67, 18.3), hero=(66, 14.5)) for p in (off, wo)); b = town3(True, eye=(32, 17), hero=(35.5, 13)); g = town3(True, eye=(12, 23), hero=(5, 19.5))
    R.append([cut(m0, 190, 120, 230, 150, 3, 'market, all dark'), cut(m1, 190, 120, 230, 150, 3, 'baker and rope man lit, lamp L1')]); R.append([cut(b, 250, 130, 153, 130, 3, 'boy'), cut(g, 180, 120, 153, 130, 3, 'house 8'), cut(shot(on, eye=(37, 36), hero=(38.4, 33)), 230, 110, 148, 130, 3, 'torn house, after the bells')])
    R.append([cut(shot(change(win_torn=0, wax_shut=n), eye=(36, 36), hero=(33.6, 33)), 265, 140, 90, 110, 3, n) for n in ('wax_shut', 'wax_melt_1', 'wax_melt_2', 'wax_melt_3', 'wax_gone')])
    R.append([cut(shot(wo, eye=(71.5, 38), hero=(68.5, 35.6)), 200, 120, 230, 150, 3, 'the gap under the weaver'), cut(shot(wo, eye=(96, 37.85), hero=(93.5, 34)), 220, 120, 230, 150, 3, 'grain on the long deck')])
    P = f'{ROOT}/Assets/Sprites/Pixel/Places/Town/'; pan = load(P + 'pan.png'); s = []
    for n in ('her_shadow_follow', 'her_shadow_still'): v = Image.new('RGBA', (230, 90), (176, 112, 96, 255)); v.alpha_composite(pan, (115 - pan.width // 2, 40)); sh = load(f'{STORY}{n}.png'); v.alpha_composite(sh, (75, 38)); s.append(cut(v.convert('RGB'), 0, 0, 230, 90, 3, n))
    R.append(s); sheet(R, f'{STORY}look_rest.png')
if __name__ == '__main__': hall(); rest()
