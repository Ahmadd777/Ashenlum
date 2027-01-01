# After every run of Tools/art/pixel/town.py: it paints over نور's pictures and writes the old list of ropes. From the project folder:
#   py -3 Docs/Studio/Code/step2/town_after.py        then PlaceBuilder.Town()
import json, glob, shutil, os
from PIL import Image
A = 'Docs/Studio/Art/samer/'; T = 'Assets/Sprites/Pixel/Places/Town/'; P = 'Tools/art/pixel/place_Town.json'
for f in glob.glob(A + 'Town/*.png'): shutil.copyfile(f, T + os.path.basename(f))
for i in range(3): shutil.copyfile(A + f'story/king_light_{i}.png', T + f'king_light_{i}.png')
for f in glob.glob(A + 'Town/throats/*.png'): shutil.copyfile(f, 'Assets/Sprites/Pixel/Places/Throats/' + os.path.basename(f))
town = json.load(open(P)); rope = json.load(open(A + 'Town/ropes.json', encoding='utf-8')); rest = town['pieces']; near = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1])) < .05
assert not any(x['file'] == 'king_light_0' for x in rest), 'already done: run town.py first'
for new in rope['ropes'] + rope['near']:
    if new.get('was'):
        old = [x for x in rest if x['file'] == new['was'] and near(x['at'], new['at'])]; assert len(old) == 1, new; rest.remove(old[0])
left = [x['file'] for x in rest if x['file'].startswith(('hang_', 'near_dark'))]; assert not left, left
rest += [dict(file=x['file'], at=x['at'], order=x['order'], follow=x.get('follow', 0.)) for x in rope['ropes'] + rope['near']]
gone = [x for x in rest if x['file'] == 'washing' and x['at'][0] == 18.5]; assert len(gone) == 1; rest.remove(gone[0])
rest.append(dict(file='king_light_0', at=[94.64, 42.2687], order=-57, follow=0., far=[.881, .77], anchor=[79.6, 39.8], frames=[f'king_light_{i}' for i in range(3)], seconds=.45))
# The higher roof of the lit house is a picture only (كريم): from there he would reach the second bell.
n = len(town['solids']); town['solids'] = [s for s in town['solids'] if s['name'] != rope['roof']['name']]; assert n - len(town['solids']) == 1
# The nets that hang upright where the ground ends, each in one piece.
net, top, foot = (Image.open(f'{A}Town/side_net{k}.png').convert('RGBA') for k in ('', '_top', '_foot')); ends = 0
for s in town['solids']:
    if not s['name'].startswith('upright '): continue
    x, lo, _, hi = s['line']; h = round((hi + .5 - lo) * 16); im = Image.new('RGBA', (16, h)); im.paste(top, (0, 0))
    for y in range(32, h - 13, 64): im.paste(net.crop((0, 0, 16, min(64, h - 13 - y))), (0, y))
    im.alpha_composite(foot, (0, h - 16)); name = f'upright_{int(x)}'; im.save(T + name + '.png'); rest.append(dict(file=name, at=[x - .5, lo], order=0, follow=0.)); ends += 1
# One place to come back to between the arrival and the market's far end.
back = [t for t in town['things'] if t['kind'] == 'return']; assert len(back) == 1; back[0].update(x=36., y=13., zone=[-.5, 74.5, 5., 17.5])
json.dump(town, open(P, 'w', newline='\n')); print('town:', len(rest), 'pictures,', ends, 'upright nets')

# The town's redraw brings back the passage picture with its black middle: the walls go in again.
import runpy, os
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')))
runpy.run_path('Docs/Studio/Code/shaft_walls.py')
