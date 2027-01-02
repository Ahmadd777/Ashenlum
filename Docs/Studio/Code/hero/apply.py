# The hero's new movement (Docs/Studio/Animation/HANDOFF.md, first part). Goes in alone, after step 2 was played. From the project folder:
#   py -3 Docs/Studio/Code/hero/apply.py       checks, changes nothing
#   py -3 Docs/Studio/Code/hero/apply.py go    puts it in. Then in Unity: refresh, PixelFoes.Hero(); then crown.py; refresh
import sys, json, glob, shutil
GO = 'go' in sys.argv; S = 'Docs/Studio/Animation/hero/'; R = 'Assets/Resources/Pixel/'; UP = 13; bad = 0; files = {}
def swap(name, *pairs):
    global bad
    r = glob.glob('Assets/**/' + name, recursive=True); assert len(r) == 1, r
    raw = open(r[0], encoding='utf-8-sig', newline='').read(); t = raw.replace('\r\n', '\n')
    for a, b in pairs:
        if t.count(a) != 1: bad += 1; print('!!', name, t.count(a), 'times:', a[:80])
        t = t.replace(a, b)
    files[r[0]] = t.replace('\n', '\r\n') if '\r\n' in raw else t
swap('PlayerMovement.cs',
 ('    public System.Action DashEnded;\n', '    public System.Action DashEnded;\n    // True: off a wall.\n    public System.Action<bool> Jumped;\n'),
 ('        rb.AddForce(Vector2.up * force, ForceMode2D.Impulse);\n    }\n\n    // Every frame, not on the release', '        rb.AddForce(Vector2.up * force, ForceMode2D.Impulse);\n        Jumped?.Invoke(false);\n    }\n\n    // Every frame, not on the release'),
 ('        rb.linearVelocity = new Vector2(xForce, physicsData.wallJumpForce.y);\n', '        rb.linearVelocity = new Vector2(xForce, physicsData.wallJumpForce.y);\n        Jumped?.Invoke(true);\n'))
swap('PixelFoes.cs',
 ('foreach (string sheet in new[] { "Hero", "HeroHot" }) {', 'foreach (string sheet in new[] { "Hero", "HeroWarm", "HeroHot", "HeroDust" }) {'),
 ('PixelWorld.DotsPerUnit * HeroSize;', 'PixelWorld.DotsPerUnit * (sheet == "HeroDust" ? 1f : HeroSize);'),
 ('so.FindProperty(name).vector2Value *= grow;\n', 'so.FindProperty(name).vector2Value *= grow;\n        // One sound for one foot: a step of the run is two and a half units long.\n        so.FindProperty("stepDistance").floatValue = 2.5f;\n'))
files[glob.glob('Assets/**/PixelHero.cs', recursive=True)[0]] = open('Docs/Studio/Code/hero/PixelHero.cs', encoding='utf-8').read()
notes = {}; have = {}
for n in ('Hero', 'HeroWarm', 'HeroHot', 'HeroDust'):
    b = json.load(open(S + n + '.json')); have[n] = {i['name'] for i in b['items']}
    notes[f'Tools/art/pixel/{n}.json'] = dict(w=b['w'], h=b['h'], items=[dict(name=i['name'], x=i['x'], y=i['y'], w=i['w'], h=i['h'], px=-i['dx'] / i['w'], py=(i['dy'] + i['h'] + UP) / i['h']) for i in b['items']])
lines = [l.split() for l in open(S + 'Times.txt').read().splitlines() if l.strip() and l.split()[0] in have]; named = {n: set() for n in have}
for w in lines:
    for i in range(len(w) - 2):
        named[w[0]].add(f'{w[1]}_{i}')
for n in have:
    if named[n] != have[n]: bad += 1; print('!! times and pictures differ:', n, sorted(named[n] ^ have[n])[:6])
moves = {w[1] for w in lines if w[0] == 'Hero'}
for tier in ('HeroWarm', 'HeroHot'):
    hot = {w[1] for w in lines if w[0] == tier}
    if moves != hot: bad += 1; print('!! cold differs from', tier, moves ^ hot)
import re
code = files[glob.glob('Assets/**/PixelHero.cs', recursive=True)[0]]
for m in set(re.findall(r'(?:Begin|Loop|Hold)\("(\w+)"', code)) | set(re.findall(r'\["(legs_\w+)"\]', code)):
    if m not in moves: bad += 1; print('!! no pictures for', m)
old = [l for l in open(R + 'Times.txt').read().splitlines() if l and l.split()[0] not in have]
print(len(files), 'code files,', len(moves), 'moves,', sum(map(len, have.values())), 'pictures,', bad, 'problems')
if bad: sys.exit(1)
if not GO: sys.exit(0)
for p, t in files.items(): open(p, 'w', encoding='utf-8', newline='').write(t)
for p, v in notes.items(): json.dump(v, open(p, 'w', newline='\n'))
for n in have: shutil.copyfile(S + n + '.png', R + n + '.png')
open(R + 'Times.txt', 'w', newline='\n').write('\n'.join([' '.join(w) for w in lines] + old) + '\n'); print('in')
