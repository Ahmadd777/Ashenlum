# One file that holds the whole sample: pictures, list of frames, game.   py -3 build.py picturefolder out.html
import sys, json, base64, os
d, out = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); book = {}
for n in ('hero', 'hot', 'mourner', 'fx'): book.update(json.load(open(f'{d}/book_{n}.json')))
pic = {n: 'data:image/png;base64,' + base64.b64encode(open(f'{d}/{n}.png', 'rb').read()).decode() for n in ('sky', 'far', 'mid', 'near', 'game', 'front', 'hero', 'hot', 'mourner', 'fx', 'warm', 'half', 'small')}
s = open(f'{here}/page.html', encoding='utf8').read().replace('/*SIM*/', open(f'{here}/sim.js', encoding='utf8').read()).replace('/*BOOK*/', json.dumps(book, separators=(',', ':'))).replace('/*PIC*/', json.dumps(pic)); open(out, 'w', encoding='utf8', newline='\n').write(s); print(len(s) // 1024, 'KB')
