# After every run of Tools/art/pixel/town.py: it paints over نور's pictures and writes the old list of ropes. From the project folder:
#   py -3 Docs/Studio/Code/step2/town_after.py        then PlaceBuilder.Town()
import json, glob, shutil, os
from PIL import Image
A = 'Docs/Studio/Art/samer/'; T = 'Assets/Sprites/Pixel/Places/Town/'; P = 'Tools/art/pixel/place_Town.json'
for f in glob.glob(A + 'Town/*.png'): shutil.copyfile(f, T + os.path.basename(f))
for i in range(3): shutil.copyfile(A + f'story/king_light_town_{i}.png', T + f'king_light_town_{i}.png')
for f in glob.glob(A + 'Town/throats/*.png'): shutil.copyfile(f, 'Assets/Sprites/Pixel/Places/Throats/' + os.path.basename(f))
town = json.load(open(P)); rope = json.load(open(A + 'Town/ropes.json', encoding='utf-8')); rest = town['pieces']; near = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1])) < .05
assert not any(x['file'] == 'king_light_town_0' for x in rest), 'already done: run town.py first'
for new in rope['ropes'] + rope['near']:
    if new.get('was'):
        old = [x for x in rest if x['file'] == new['was'] and near(x['at'], new['at'])]
        if old: rest.remove(old[0])
        else: new['gone'] = True
rest += [dict(file=x['file'], at=x['at'], order=x['order'], follow=x.get('follow', 0.)) for x in rope['ropes'] + rope['near'] if 'gone' not in x]
# What moved since she drew them (round 5) hangs on a piece of her longest rope, two units further into the branch like all of hers.
long = Image.open(T + 'hang_855.png').convert('RGBA')
def piece_of(h): long.crop((0, 0, long.width, h)).save(T + f'hang_{h}.png'); return f'hang_{h}'
for x in rest:
    if x['file'].startswith('hang_') and x.get('follow') != 0. or x['file'].startswith('hang_') and not os.path.exists(A + 'Town/' + x['file'] + '.png'): x['file'] = piece_of(int(x['file'][5:]) + 32)
# The lift (Art, twelfth delivery), and two kinds of boards in turn.
for f in glob.glob(A + 'lift/*.png'):
    if os.path.basename(f).startswith(('lift_', 'hold_', 'right_', 'tray_b', 'jar_far', 'basket_hooks_far', 'rope_far', 'tray.')): shutil.copyfile(f, T + os.path.basename(f))
for i, x in enumerate(sorted((x for x in rest if x['file'] == 'tray'), key=lambda x: x['at'])): x['file'] = 'tray_b' if i % 2 else 'tray'
gone = [x for x in rest if x['file'] == 'washing' and x['at'][0] == 18.5]; assert len(gone) == 1; rest.remove(gone[0])
rest.append(dict(file='king_light_town_0', at=[92.64, 37.2688], order=-57, follow=0., far=[0.881, 0.77], anchor=[79.6, 39.8], frames=[f'king_light_town_{i}' for i in range(3)], seconds=.45))
# What the first net hangs on.
rest += [dict(file=f, at=a, order=o, follow=0.) for f, a, o in (('hang_855', [-.625, 12.375], -9), ('net_end', [-.8125, 9.375], 5), ('net_tie_0', [33.1875, 12.6875], 5), ('net_tie_1', [31.8125, 8.0625], 5))]
# The higher roof of the lit house is a picture only (كريم): from there he would reach the second bell.
n = len(town['solids']); town['solids'] = [s for s in town['solids'] if s['name'] != rope['roof']['name']]; assert n - len(town['solids']) == 1
# The nets that hang upright where the ground ends, each in one piece.
net, top, foot = (Image.open(f'{A}Town/side_net{k}.png').convert('RGBA') for k in ('', '_top', '_foot')); ends = 0
for s in town['solids']:
    if not s['name'].startswith('upright ') or s['name'].startswith('upright 79'): continue   # the one in the lift has a picture of its own (PlaceBuilder)
    x, lo, _, hi = s['line']; h = round((hi + .5 - lo) * 16); im = Image.new('RGBA', (16, h)); im.paste(top, (0, 0))
    for y in range(32, h - 13, 64): im.paste(net.crop((0, 0, 16, min(64, h - 13 - y))), (0, y))
    im.alpha_composite(foot, (0, h - 16)); name = f'upright_{int(x)}'; im.save(T + name + '.png'); rest.append(dict(file=name, at=[x - .5, lo], order=0, follow=0.)); ends += 1
# One place to come back to between the arrival and the market's far end.
back = [t for t in town['things'] if t['kind'] == 'return']; assert len(back) == 1; back[0].update(x=36., y=13., zone=[-.5, 74.5, 5., 17.5])
# town.py leaves ropes behind that nothing hangs on any more.
used = {x['file'] for x in rest}
for h in (416, 580, 671, 807):
    if f'hang_{h}' not in used:
        for f in glob.glob(T + f'hang_{h}.png*'): os.remove(f)
json.dump(town, open(P, 'w', newline='\n')); print('town:', len(rest), 'pictures,', ends, 'upright nets')
