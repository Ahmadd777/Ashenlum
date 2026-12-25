# Brings the pictures of the sample into the game's folders: sheets with a list of frames for ArtSheetImporter, the times of every frame, and the six sheets of the room.
#   py -3 unity.py picturefolder        (first pack.py and room.py into that folder)
import sys, json, os, shutil
from PIL import Image
import numpy as np
d = sys.argv[1]; R = 'Assets/Resources/Pixel'; S = 'Assets/Sprites/Pixel'; os.makedirs(R, exist_ok=True); os.makedirs(S, exist_ok=True); times = []
def sheet(name, folder, out, up):                        # up: how many dots the middle of the body lies above the feet
    book = json.load(open(f'{d}/book_{name}.json'))[name]; im = Image.open(f'{d}/{name}.png'); shutil.copy(f'{d}/{name}.png', f'{folder}/{out}.png'); items = []
    for move, fr in book.items():
        times.append(' '.join([out, move] + [str(f[6]) for f in fr]))
        for i, (x, y, w, h, dx, dy, ms) in enumerate(fr): items.append(dict(name=f'{move}_{i}', x=x, y=y, w=w, h=h, px=-dx / w, py=(dy + h + up) / h))
    json.dump(dict(w=im.width, h=im.height, items=items), open(f'Tools/art/pixel/{out}.json', 'w'))
sheet('hero', R, 'Hero', 19); sheet('hot', R, 'HeroHot', 19); sheet('mourner', S, 'Mourner', 0); sheet('fx', S, 'Fx', 0); sheet('hit', R, 'Hit', 0); open(f'{R}/Times.txt', 'w', newline='\n').write('\n'.join(times) + '\n')
for n in ('sky', 'far', 'mid', 'near', 'game', 'front'): shutil.copy(f'{d}/{n}{"_room" if n == "mid" and os.path.exists(f"{d}/mid_room.png") else ""}.png', f'{S}/Room_{n}.png')
for n in ('warm', 'small', 'half'):                      # the light is added to the picture (Assets/Shaders/PixelLight.shader)
    shutil.copy(f'{d}/{n}.png', f'{S}/Light_{n}.png')
print(len(times), 'moves')
