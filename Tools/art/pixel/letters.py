# The big letters of the game as pure dots: Cinzel, eleven dots high, one dark dot around each. One row of cells, and how wide each one is.
# py -3 Tools/art/pixel/letters.py -> Assets/Resources/Pixel/Letters.png + Letters.txt (read by BossBar)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ALL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ'-"; CELL, HIGH, TOP, CAP = 26, 20, 2, 11
font = ImageFont.truetype('Assets/Fonts/Cinzel-VariableFont_wght.ttf', 16); font.set_variation_by_axes([900])
sheet = np.zeros((HIGH, CELL * len(ALL), 4), np.uint8); wide = []
for i, c in enumerate(ALL):
    im = Image.new('L', (40, 40)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((8, 28), c, font=font, fill=255, anchor='ls'); a = np.array(im) > 0
    ys, xs = np.where(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = a.shape
    # Every capital stands on one line; what hangs (Q, J) hangs below it, and the two small marks keep their own height.
    y = TOP if c not in '-' else TOP + 5
    cell = np.zeros((HIGH, CELL), bool); cell[y:y + h, 1:1 + w] = a
    p = np.pad(cell, 1); round_ = np.zeros_like(cell)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): round_ |= p[1 + dy:1 + dy + HIGH, 1 + dx:1 + dx + CELL]
    # ... and a second one below, so that they stand off a light sky
    round_[1:] |= round_[:-1]
    o = sheet[:, i * CELL:(i + 1) * CELL]; o[round_] = (20, 9, 14, 255); shade = np.arange(HIGH)[:, None] * np.ones((1, CELL)) > TOP + 6
    o[cell & ~shade] = (0xf6, 0xe9, 0xcd, 255); o[cell & shade] = (0xd9, 0xb9, 0x88, 255); wide.append(w)
    if h != CAP and c not in "'-": print(c, 'is', h, 'high')
Image.fromarray(sheet).save('Assets/Resources/Pixel/Letters.png'); open('Assets/Resources/Pixel/Letters.txt', 'w', newline='\n').write(ALL + '\n' + ' '.join(map(str, wide)) + '\n')
Image.fromarray(sheet).resize((sheet.shape[1] * 3, HIGH * 3), 0).save('Temp/letters.png')
