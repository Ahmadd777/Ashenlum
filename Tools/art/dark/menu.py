# The picture behind the menu: the last page of the story, "climb the tree", dark where the words and buttons lie.
#   py -3 Tools/art/dark/menu.py
import os
import numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
m = Image.open(os.path.join(R, 'Docs/concept/last_spark/climb.webp')).convert('RGB'); m = m.resize((round(m.width * 1080 / m.height), 1080), Image.LANCZOS); x = (m.width - 1920) // 2; a = np.asarray(m.crop((x, 0, x + 1920, 1080))).astype(float)
Y, X = np.mgrid[0:1080, 0:1920]; hold = .80 * np.exp(-((X - 960) / 300.) ** 4) * np.clip((Y - 330) / 160, 0, 1) + .62 * np.exp(-((Y - 215) / 120.) ** 4) * np.exp(-((X - 960) / 720.) ** 6)
a *= (1 - np.clip(hold, 0, .86))[..., None] * (1 - .35 * np.clip((np.hypot((X - 960) / 960, (Y - 540) / 540) - .8) / .6, 0, 1))[..., None]
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(R, 'Assets/Sprites/Background/Temp-MenuBG.png')); print('menu')
