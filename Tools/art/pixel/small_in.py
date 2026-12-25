# Brings the small hero into the game: his two sheets with the foot point of the new body, and the times of every picture.
#   py -3 small_in.py        (first small_hero.py, which writes Temp/small_hero)      then in Unity: Ashenlum > Pixel world > Hero: bring the small one in
import json, os, shutil
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); os.chdir(ROOT); SRC, R = 'Temp/small_hero', 'Assets/Resources/Pixel'
UP = 13                                                  # so many dots from his soles to the middle of his root: 1.18 units of the prefab at .68
new = []
for name in ('Hero', 'HeroHot'):
    b = json.load(open(f'{SRC}/{name}.json')); moves = {}; items = []
    for i in b['items']:
        move, _, n = i['name'].rpartition('_'); moves.setdefault(move, []).append((int(n), i['ms']))
        items.append(dict(name=i['name'], x=i['x'], y=i['y'], w=i['w'], h=i['h'], px=-i['dx'] / i['w'], py=(i['dy'] + i['h'] + UP) / i['h']))
    json.dump(dict(w=b['w'], h=b['h'], items=items), open(f'Tools/art/pixel/{name}.json', 'w')); shutil.copy(f'{SRC}/{name}.png', f'{R}/{name}.png')
    new += [' '.join([name, m] + [str(ms) for _, ms in sorted(f)]) for m, f in moves.items()]
old = [l for l in open(f'{R}/Times.txt').read().splitlines() if l and l.split()[0] not in ('Hero', 'HeroHot')]
open(f'{R}/Times.txt', 'w', newline='\n').write('\n'.join(new + old) + '\n'); print(len(new), 'moves in,', len(old), 'kept')
