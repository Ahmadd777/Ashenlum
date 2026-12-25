# All ten places on one sheet, two in a row, for his phone. The abbey is a still out of the running game, the others are pictures.
import os; from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Temp'); N = ('abbey', 'town', 'glass', 'street', 'engine', 'book', 'lake', 'sky', 'bones', 'wax')
im = lambda n: (Image.open(f'{R}/pixel/road2/0108.png').convert('RGB') if n == 'abbey' else Image.open(f'{R}/worlds/{n}_2x.png')).resize((960, 540), Image.BOX if n == 'abbey' else Image.LANCZOS)
o = Image.new('RGB', (960 * 2 + 12, 552 * 5 - 12), (8, 8, 10)); [o.paste(im(n), ((i % 2) * 972, i // 2 * 552)) for i, n in enumerate(N)]; o.save(f'{R}/worlds/ten_places.png'); print(o.size)
