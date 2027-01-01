# نور's fourth and sixth delivery (Docs/Studio/Art/HANDOFF.md). Pictures and the key prompts. Goes in together with hook1.py. From the project folder:
#   py -3 Docs/Studio/Code/art6/apply.py        checks, changes nothing
#   py -3 Docs/Studio/Code/art6/apply.py go     puts it in. Then:
#     1. cd Tools/art/pixel && py -3 town.py; back, py -3 Docs/Studio/Code/step2/town_after.py
#     2. after hook1's world.py: Unity refresh, ArtSix.Build(), PlaceBuilder.Town(), FirstArea.Paint(), bake the map
# To look at: fall, far tower in forest and town, ends of the first net, knot and its rope, every prompt with keys and with a pad, menu, slots, shop, merchant, inventory.
import sys, os, json, glob, shutil, uuid
GO = 'go' in sys.argv; A = 'Docs/Studio/Art/'; bad = 0; todo = []; text = {}
def put(src, dst, known=True):
    global bad
    if not os.path.exists(src) or known and not os.path.exists(dst): bad += 1; print('!!', src, '->', dst)
    todo.append((src, dst))
def swap(p, *pairs):
    global bad
    t = open(p, encoding='utf-8').read()
    for a, b in pairs:
        if t.count(a) != 1: bad += 1; print('!!', p, t.count(a), 'times:', a[:70])
        t = t.replace(a, b)
    text[p] = t
for i in range(3):
    put(A + f'samer/story/king_light_forest_{i}.png', f'Assets/Sprites/Pixel/World/Emberfall/king_light_forest_{i}.png', False)
    put(A + f'dima/people/traveller_{i}.png', f'Assets/Sprites/Pixel/Things/One/traveller_{i}.png')
for f in glob.glob(A + 'samer/shop/*_0*.png') + glob.glob(A + 'samer/shop/back_open_*.png'):
    if (f.replace('\\', '/'), 'Assets/Sprites/Pixel/World/Shop/' + os.path.basename(f)) not in todo: put(f.replace('\\', '/'), 'Assets/Sprites/Pixel/World/Shop/' + os.path.basename(f))
put(A + 'samer/menu/Temp-MenuBG.png', 'Assets/Sprites/Background/Temp-MenuBG.png')
for f in glob.glob(A + 'dima/icons/**/*.png', recursive=True):
    if 'before' not in f: put(f.replace('\\', '/'), 'Assets/Sprites/Icons/' + os.path.relpath(f, A + 'dima/icons').replace('\\', '/'))
put(A + 'samer/Town/throats/Emberfall_Town.png', 'Assets/Sprites/Pixel/Places/Throats/Emberfall_Town.png')
put(A + 'dima/keys/Keys.png', 'Assets/Resources/Pixel/Keys.png', False); put(A + 'dima/keys/Keys.json', 'Tools/art/pixel/Keys.json', False)
put('Docs/Studio/Code/art6/Lessons.cs', 'Assets/Scripts/UI/Lessons.cs'); put('Docs/Studio/Code/art6/ArtSix.cs', 'Assets/Editor/ArtSix.cs', False)
# The King's tower in the forest.
story = {p['file']: p for p in json.load(open(A + 'samer/story/story.json', encoding='utf-8'))['pieces']}; E = 'Tools/art/pixel/extras_Emberfall.json'; x = json.load(open(E))
n = [i for i, p in enumerate(x['pieces']) if p['file'] == 'king_light_0']; k = story['king_light_forest_0']
if len(n) == 1: x['pieces'][n[0]] = {q: k[q] for q in ('file', 'at', 'order', 'follow', 'anchor', 'frames', 'seconds')}
else: bad += 1; print('!! king_light_0 in extras:', n)
text[E] = json.dumps(x)
# The town: its tower, the ends of the first net, the knot under its own rope, and no walls of mine over Samer's passage.
T = story['king_light_town_0']; S = 'Docs/Studio/Code/step2/town_after.py'; t = open(S, encoding='utf-8').read(); i = t.find("\n# The town's redraw brings back the passage picture"); 
if i < 0: bad += 1; print('!! shaft_walls is not in town_after.py')
swap(S, ("shutil.copyfile(A + f'story/king_light_{i}.png', T + f'king_light_{i}.png')", "shutil.copyfile(A + f'story/king_light_town_{i}.png', T + f'king_light_town_{i}.png')\nfor k in ('tied', 'loose'): shutil.copyfile(f'Docs/Studio/Art/dima/knot/knot_{k}.png', T + f'knot_{k}.png')"),
 ("x['file'] == 'king_light_0' for x in rest", "x['file'] == 'king_light_town_0' for x in rest"),
 ("rest.append(dict(file='king_light_0', at=[94.64, 42.2687], order=-57, follow=0., far=[.881, .77], anchor=[79.6, 39.8], frames=[f'king_light_{i}' for i in range(3)], seconds=.45))",
  f"rest.append(dict(file='king_light_town_0', at={T['at']}, order={T['order']}, follow=0., far={T['follow']}, anchor={T['anchor']}, frames=[f'king_light_town_{{i}}' for i in range(3)], seconds=.45))\n"
  "# What the first net hangs on.\nrest += [dict(file=f, at=a, order=o, follow=0.) for f, a, o in (('hang_855', [-.625, 12.375], -9), ('net_end', [-.8125, 9.375], 5), ('net_tie_0', [32.875, 11.1875], 5), ('net_tie_1', [31.8125, 8.0625], 5))]\n"
  "# The rope over it comes down half a dot further right, off the grid: two ropes showed.\ntown['lifts'][0]['knot'][0] = 80.53125"))
if i >= 0: j = text[S].find("\n# The town's redraw brings back"); text[S] = text[S][:j]
compile(text[S], S, 'exec')
print(len(todo), 'files,', len(text), 'lists,', bad, 'problems')
if '--to' in sys.argv:
    d = sys.argv[sys.argv.index('--to') + 1]; os.makedirs(d, exist_ok=True); [shutil.copyfile(a, os.path.join(d, os.path.basename(b))) for a, b in todo if b.endswith('.cs')]
if bad: sys.exit(1)
if not GO: sys.exit(0)
for a, b in todo: shutil.copyfile(a, b)
for p, v in text.items(): open(p, 'w', encoding='utf-8', newline='\n').write(v)
m = 'Assets/Editor/ArtSix.cs.meta'
if not os.path.exists(m): open(m, 'w', newline='\n').write(f'fileFormatVersion: 2\nguid: {uuid.uuid4().hex}\n')
for f in glob.glob('Assets/Sprites/Pixel/World/Emberfall/king_light_[0-2].png*') + glob.glob('Assets/Sprites/Pixel/Places/Town/king_light_[0-2].png*'): os.remove(f)
print('in')
