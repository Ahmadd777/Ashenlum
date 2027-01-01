# The real game view, 640x360, put together outside the game: sheets slide like PixelAir.cs, ground and pieces stand where the lists say.
#   python3 view.py ember|town [old|new]   -> /tmp/s/view_<area>_<old|new>.png
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 5)); D = 16; W, H = 640, 360; FOLLOW = .8       # what back_open_1 is drawn for; the scene says .9 until the programmer changes it
load = lambda p: Image.open(p).convert('RGBA')
js = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8-sig'))
def air(v, book, pick, eye, box, which, after={}):
    for s in book:
        if s['set'] not in ('', which): continue
        im = pick(s['name']); w, h = s['w'], s['h']; assert im.size == (w, h), (s['name'], im.size)
        slid = round((eye[0] * (1 - s['follow']) % (w / D)) * D); high = min(1, max(0, (eye[1] - box[1]) / (box[3] - box[1]))); top = round(-(h - H) / 2 - (h - H) * (.5 - high))
        for x in range(-slid, W, w): v.alpha_composite(im, (x, 0), (0, 0)) if False else v.paste(im, (x, top), im)
        s['name'] in after and after[s['name']]()
def at(v, im, eye, x, y): v.paste(im, (round((x - eye[0]) * D) + W // 2, round((eye[1] - y) * D) + H // 2 - im.height), im)       # x, y: lower left corner
def figure(v, sheet, name, eye, x, y, flip=False):
    base = {'Hero': ('Assets/Resources/Pixel/Hero.png', 'Tools/art/pixel/Hero.json')}.get(sheet, (f'Assets/Sprites/Pixel/Foes/{sheet}.png', f'Assets/Sprites/Pixel/Foes/{sheet}.json'))
    it = next(i for i in js(base[1])['items'] if i['name'] == name); im = load(os.path.join(ROOT, base[0])).crop((it['x'], it['y'], it['x'] + it['w'], it['y'] + it['h']))
    b = im.getbbox(); im = im.crop(b); im = im.transpose(0) if flip else im; at(v, im, eye, x - im.width / 2 / D, y - 1 / D)
def ember(new, eye, hero, which='open', extra=(), light=True):
    P = 'Assets/Sprites/Pixel/World/Emberfall/'; b = js('Tools/art/pixel/world_Emberfall.json'); v = Image.new('RGBA', (W, H), (*b['dark'], 255)); pick = lambda n: load(f'{ART}/Emberfall/{n}.png' if new else f'{ROOT}/{P}{n}.png')
    if new: [s.__setitem__('follow', FOLLOW) for s in b['back'] if s['name'] == 'back_open_1']
    air(v, b['back'], pick, eye, b['box'], which, {'back_open_1': lambda: [put_story(v, q, eye) for q in story('Emberfall') if light and which == 'open']}); pl = js('Tools/art/pixel/places_Emberfall.json')['places']
    for p in pl[:1]: at(v, load(f'{ROOT}/{P}{p["name"]}.png'), eye, *p['at'][:2])
    if new:
        for g in json.load(open(f'{ART}/Emberfall/supports.json'))['supports']:
            for p in g['pieces']:
                im = load(f'{ART}/Emberfall/{p["file"]}.png'); im = im.transpose(0) if p['flip'] else im; w, h = (round(k * D) for k in p['size'])
                if p['tiled']: o = Image.new('RGBA', (w, h)); [o.paste(im, (0, h - y - im.height)) for y in range(0, h, im.height)]; im = o
                assert im.size == (w, h), p; at(v, im, eye, *p['at'])
    for q in b['squares']: at(v, load(f'{ROOT}/{P}{q["name"]}.png'), eye, *q['at'][:2])
    for q in b['black']: v.paste((*b['dark'], 255), (round((q[0] - eye[0]) * D) + 320, round((eye[1] - q[1] - q[3]) * D) + 180, round((q[0] + q[2] - eye[0]) * D) + 320, round((eye[1] - q[1]) * D) + 180))
    led = load(f'{ART}/Emberfall/LedgesEmberfall.png' if new else f'{ROOT}/Assets/Sprites/Pixel/Things/LedgesEmberfall.png'); items = {i['name']: i for i in js('Tools/art/pixel/LedgesEmberfall.json')['items']}
    for t in js('Temp/geo/Emberfall.json')['things']:
        if 'LedgesEmberfall' in str(t.get('sprite')): i = items[t['sprite'].split('#')[1]]; at(v, led.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])), eye, t['at'][0] - i['px'] * i['w'] / D, t['at'][1] - i['py'] * i['h'] / D)
    figure(v, 'Hero', 'idle_0', eye, *hero); [figure(v, *e[:2], eye, *e[2:]) for e in extra]
    for p in pl[1:]: at(v, load(f'{ROOT}/{P}{p["name"]}.png'), eye, *p['at'][:2])
    return v.convert('RGB')
STORY = f'{ART}/story/'
def story(scene): p = f'{STORY}story.json'; return [q for q in json.load(open(p))['pieces'] if q['scene'] == scene and q.get('show', True)] if os.path.exists(p) else []
def put_story(v, q, eye):                                # follow 0: stands; else it goes with the eye from where the eye is at the anchor
    im = load(f'{STORY}{q["file"]}.png') if os.path.exists(f'{STORY}{q["file"]}.png') else load(f'{ROOT}/Assets/Sprites/Pixel/Places/Town/{q["file"]}.png'); f, an = q.get('follow', [0, 0]), q.get('anchor', [0, 0]); im = im.transpose(0) if q.get('flip') else im
    if q.get('tiled'): w, h = (round(k * D) for k in q['size']); o = Image.new('RGBA', (w, h)); [o.paste(im, (0, h - y - im.height)) for y in range(0, h, im.height)]; im = o
    at(v, im, eye, q['at'][0] + f[0] * (eye[0] - an[0]), q['at'][1] + f[1] * (eye[1] - an[1]))
def town3(new, eye, hero, extra=(), only=None, sheets='new', light=True):       # the town of step 3, with the pieces of the story
    b = js(os.path.join(HERE, 'place_Town_step3.json')); v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); dirs = ([f'{ART}/Town/'] if new else []) + [f'{ROOT}/Assets/Sprites/Pixel/Places/Town/', '/tmp/tr/Assets/Sprites/Pixel/Places/Town/']
    pick = lambda n: load(next(d + n + '.png' for d in dirs if os.path.exists(d + n + '.png'))); air(v, b['back'], pick, eye, b['box'], '')
    todo = [(p['order'], 0, p) for p in b['pieces']] + [(g['order'], 1, g) for g in b['bridges']] + [(q['order'], 2, q) for q in story('Town') if light or 'king_light' not in q['file']] + [(0, 3, None)]
    sc = js('Tools/art/pixel/place_Town.json')['scales']; todo += [(1, 5, (x, sc)) for x in (sc['left'], sc['right'])] + [(3, 6, (x, sc)) for x in sc['gates']]
    for l in b['lifts']:                                 # the baskets where they wait: one low, one high
        for s_, y in ((-1, l['low']), (1, l['high'])): todo.append((2, 4, (l['wheel'][0] + s_ * l['gap'], y, l['wheel'])))
    for o, k, p in sorted(todo, key=lambda q: q[:2]):
        if k == 2: put_story(v, p, eye); continue
        if k == 3: hero and figure(v, 'Hero', 'idle_0', eye, *hero); [figure(v, *e[:2], eye, *e[2:]) for e in extra]; continue
        if k == 4: x, y, wh = p; r = pick('basket_open'); at(v, r, eye, x - 1.25, y - 1.3); at(v, pick('basket_hooks'), eye, x - 1.25, y); im = pick('rope'); [at(v, im, eye, x - .06, yy) for yy in np.arange(y + 1.8, wh[1], 1)]; at(v, pick('wheel_0'), eye, wh[0] - 1.1, wh[1] - 1.1); continue
        if k == 5: x, q = p; r = pick('pan_ropes'); y = q['level']; im = pick('rope'); [at(v, im, eye, x - .06, yy) for yy in np.arange(y + 5.8, q['top'], 1)]; at(v, r, eye, x - 110 / D, y - .1); at(v, pick('pan'), eye, x - 110 / D, y - 28 / D); continue
        if k == 6: x, q = p; at(v, pick('gate'), eye, x - 10 / D, q['gate_top'] - 304 / D); continue
        if k == 0: f = p['follow']; at(v, pick(p['file']), eye, p['at'][0] + (eye[0] - p['at'][0]) * f, p['at'][1] + (eye[1] - p['at'][1]) * f); continue
        s = pick(p['strip']); A, B = p['from'], p['to']; n = int((B[0] - A[0]) * D); foot = s.height - p['foot']
        for i in range(n): u = i / n; x = A[0] + i / D; y = A[1] + (B[1] - A[1]) * u - p['sag'] * 4 * u * (1 - u); col = s.crop((i % s.width, 0, i % s.width + 1, s.height)); v.paste(col, (round((x - eye[0]) * D) + 320, round((eye[1] - y) * D) + 180 - foot), col)
    return v.convert('RGB')
def town(new, eye, hero, extra=()):
    P = f'{ROOT}/Assets/Sprites/Pixel/Places/Town/'; b = js('Tools/art/pixel/place_Town.json'); v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); mine = f'{ART}/Town/'
    pick = lambda n: load(next(q for q in ([f'{mine}{n}.png'] if new else []) + [f'{P}{n}.png'] if os.path.exists(q))); air(v, b['back'], pick, eye, b['box'], '')
    strips = [('b', g) for g in b['bridges']]; todo = sorted([(p['order'], 0, p) for p in b['pieces']] + [(g['order'], 1, g) for g in b['bridges']], key=lambda q: q[:2]); done = False
    for o, k, p in todo:
        if o > 5 and not done: figure(v, 'Hero', 'idle_0', eye, *hero); [figure(v, *e[:2], eye, *e[2:]) for e in extra]; done = True
        if k == 0: im = pick(p['file']); f = p['follow']; at(v, im, eye, p['at'][0] + (eye[0] - p['at'][0]) * f, p['at'][1] + (eye[1] - p['at'][1]) * f); continue
        s = pick(p['strip']); a = np.asarray(s); A, B = p['from'], p['to']; n = int((B[0] - A[0]) * D)
        foot = s.height - p['foot']                       # foot: dots from the bottom of the strip to where he walks
        for i in range(n):
            u = i / n; x = A[0] + i / D; y = A[1] + (B[1] - A[1]) * u - p['sag'] * 4 * u * (1 - u); col = s.crop((i % s.width, 0, i % s.width + 1, s.height)); v.paste(col, (round((x - eye[0]) * D) + 320, round((eye[1] - y) * D) + 180 - foot), col)
    if not done: figure(v, 'Hero', 'idle_0', eye, *hero)
    return v.convert('RGB')
EM = [dict(eye=(5.5, 7.8), hero=(3, 0)), dict(eye=(70, 11.5), hero=(64, 5)), dict(eye=(111, 5), hero=(121, -1)), dict(eye=(149.5, 1.3), hero=(143, -6))]
EU = [dict(eye=(1, -18), hero=(-4, -24), which='under'), dict(eye=(32, -16), hero=(29.4, -24), which='under'), dict(eye=(1, -10), hero=(-11.5, -14), which='under'), dict(eye=(-1, 11), hero=(-14, 10))]
TO = [dict(eye=(31, 33), hero=(38.2, 33)), dict(eye=(57, 37), hero=(50, 31)), dict(eye=(66, 15), hero=(62, 13)), dict(eye=(103, 40), hero=(108, 36))]
def grid(f, new, L, n=2):
    ims = [f(new, **q) for q in L]; o = Image.new('RGB', (n * 644, (len(ims) + n - 1) // n * 364)); [o.paste(i, (k % n * 644, k // n * 364)) for k, i in enumerate(ims)]; return o
if __name__ == '__main__':
    a, which = sys.argv[1], sys.argv[2:] or ['old', 'new']; os.makedirs('/tmp/s', exist_ok=True)
    for w_ in which:
        if a == 'ember': grid(ember, w_ == 'new', EM).save(f'/tmp/s/view_ember_{w_}.png'); grid(ember, w_ == 'new', EU).save(f'/tmp/s/view_under_{w_}.png')
        else: grid(town, w_ == 'new', TO).save(f'/tmp/s/view_town_{w_}.png')
