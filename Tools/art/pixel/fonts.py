# The letters of the whole game as fonts made of square dots. py -3 Tools/art/pixel/fonts.py -> Assets/Fonts/Dots*.ttf (then Ashenlum > Letters > Build the dot letters)
# Small is drawn here by hand: capitals seven dots, small letters five, ten dots from line to line. Tall and Great are Cinzel (OFL) put into dots: capitals eleven and twenty-two.
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
SMALL = {
'A': '..#../.#.#./.#.#./#...#/#####/#...#/#...#', 'B': '####./#...#/#...#/####./#...#/#...#/####.', 'C': '.###./#...#/#..../#..../#..../#...#/.###.', 'D': '####./#...#/#...#/#...#/#...#/#...#/####.',
'E': '####/#.../#.../###./#.../#.../####', 'F': '####/#.../#.../###./#.../#.../#...', 'G': '.###./#...#/#..../#.###/#...#/#...#/.###.', 'H': '#...#/#...#/#...#/#####/#...#/#...#/#...#', 'I': '###/.#./.#./.#./.#./.#./###',
'J': '..##/...#/...#/...#/...#/#..#/.##.', 'K': '#...#/#..#./#.#../##.../#.#../#..#./#...#', 'L': '#.../#.../#.../#.../#.../#.../####', 'M': '#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#', 'N': '#...#/##..#/##..#/#.#.#/#..##/#..##/#...#',
'O': '.###./#...#/#...#/#...#/#...#/#...#/.###.', 'P': '####./#...#/#...#/####./#..../#..../#....', 'Q': '.###./#...#/#...#/#...#/#.#.#/#..#./.##.#', 'R': '####./#...#/#...#/####./#.#../#..#./#...#', 'S': '.###/#.../#.../.##./...#/...#/###.',
'T': '#####/..#../..#../..#../..#../..#../..#..', 'U': '#...#/#...#/#...#/#...#/#...#/#...#/.###.', 'V': '#...#/#...#/#...#/.#.#./.#.#./.#.#./..#..', 'W': '#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#', 'X': '#...#/#...#/.#.#./..#../.#.#./#...#/#...#',
'Y': '#...#/#...#/.#.#./..#../..#../..#../..#..', 'Z': '#####/....#/...#./..#../.#.../#..../#####',
'a': '--.##./...#/.###/#..#/.###', 'b': '#.../#.../###./#..#/#..#/#..#/###.', 'c': '--.###/#.../#.../#.../.###', 'd': '...#/...#/.###/#..#/#..#/#..#/.###', 'e': '--.##./#..#/####/#.../.###', 'f': '.##/#../###/#../#../#../#..',
'g': '--.###/#..#/#..#/#..#/.###/...#/###.', 'h': '#.../#.../###./#..#/#..#/#..#/#..#', 'i': '#/./#/#/#/#/#', 'j': '.#/../.#/.#/.#/.#/.#/.#/#.', 'k': '#.../#.../#..#/#.#./##../#.#./#..#', 'l': '#./#./#./#./#./#./.#', 'm': '--####./#.#.#/#.#.#/#.#.#/#.#.#',
'n': '--###./#..#/#..#/#..#/#..#', 'o': '--.##./#..#/#..#/#..#/.##.', 'p': '--###./#..#/#..#/#..#/###./#.../#...', 'q': '--.###/#..#/#..#/#..#/.###/...#/...#', 'r': '--#.#/##./#../#../#..', 's': '--.###/#.../.##./...#/###.', 't': '-#../###/#../#../#../.##',
'u': '--#..#/#..#/#..#/#..#/.###', 'v': '--#...#/#...#/.#.#./.#.#./..#..', 'w': '--#...#/#.#.#/#.#.#/#.#.#/.#.#.', 'x': '--#..#/#..#/.##./#..#/#..#', 'y': '--#..#/#..#/#..#/#..#/.###/...#/###.', 'z': '--####/...#/.##./#.../####',
'0': '.##./#..#/#..#/#..#/#..#/#..#/.##.', '1': '.#./##./.#./.#./.#./.#./###', '2': '.##./#..#/...#/..#./.#../#.../####', '3': '###./...#/...#/.##./...#/...#/###.', '4': '#..#/#..#/#..#/####/...#/...#/...#', '5': '####/#.../#.../###./...#/...#/###.',
'6': '.##./#.../#.../###./#..#/#..#/.##.', '7': '####/...#/...#/..#./..#./.#../.#..', '8': '.##./#..#/#..#/.##./#..#/#..#/.##.', '9': '.##./#..#/#..#/.###/...#/...#/.##.',
'.': '------#', ',': '------#/#', '!': '#/#/#/#/#/./#', '?': '.##./#..#/...#/..#./.#../..../.#..', "'": '#/#', '"': '#.#/#.#', ':': '---#/././#', ';': '---#/././#/#', '-': '----###', '–': '----####', '—': '----######', '(': '.#/#./#./#./#./#./.#', ')': '#./.#/.#/.#/.#/.#/#.',
'/': '..#/..#/.#./.#./.#./#../#..', '%': '#..#/#..#/..#./.##./.#../#..#/#..#', '+': '--..#../..#../#####/..#../..#..', '=': '---####/..../####', '<': '-..#/.#./#../.#./..#', '>': '-#../.#./..#/.#./#..', '[': '##/#./#./#./#./#./##', ']': '##/.#/.#/.#/.#/.#/##', '&': '.##../#..#./.##../.#.../#.#.#/#..#./.##.#',
'*': '-#.#/.#./#.#', '_': '-------#####', '#': '-.#.#./#####/.#.#./#####/.#.#.', '|': '#/#/#/#/#/#/#/#', '×': '--#..#/#..#/.##./#..#/#..#', '…': '------#.#.#', '•': '---##/##', '→': '-..#../...#./#####/...#./..#..', '←': '-..#../.#.../#####/.#.../..#..', '↑': '-..#../.###./#.#.#/..#../..#..', '↓': '-..#../..#../#.#.#/.###./..#..'}
SMALL['’'] = SMALL['‘'] = SMALL["'"]; SMALL['“'] = SMALL['”'] = SMALL['"']
def drawn(s):
    top = len(s) - len(s.lstrip('-')); rows = s[top:].split('/'); w = max(map(len, rows)); a = np.zeros((9, w), bool)
    for i, r in enumerate(rows): a[top + i, :len(r)] = [c == '#' for c in r]
    return a, 7                                                            # the picture and how many of its rows stand above the line
def cut(points, weight):                                                   # Cinzel in dots
    f = ImageFont.truetype('Assets/Fonts/Cinzel-VariableFont_wght.ttf', points); f.set_variation_by_axes([weight]); out = {}
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?'\":;-–—()/%+&’‘“”…":
        im = Image.new('L', (points * 3, points * 3)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((points, points * 2), c, font=f, fill=255, anchor='ls'); a = np.array(im) > 0; ys, xs = np.where(a)
        if len(xs): out[c] = (a[points // 2:points * 2 + points // 2, xs.min():xs.max() + 1], points * 2 - points // 2)
    return out
def make(name, glyphs, em, gap, space, up, down):                          # one font unit square = 100
    names, cmap, shapes, wide = ['.notdef', 'space'], {32: 'space'}, {}, {'.notdef': (400, 0), 'space': (space * 100, 0)}; e = TTGlyphPen(None).glyph(); shapes['.notdef'] = shapes['space'] = e
    for c, (a, base) in glyphs.items():
        n = f'u{ord(c):04X}'; names.append(n); cmap[ord(c)] = n; p = TTGlyphPen(None)
        for y in range(a.shape[0]):
            x = 0
            while x < a.shape[1]:
                if not a[y, x]: x += 1; continue
                x1 = x
                while x1 < a.shape[1] and a[y, x1]: x1 += 1
                b, t = (base - y - 1) * 100, (base - y) * 100; p.moveTo((x * 100, b)); p.lineTo((x * 100, t)); p.lineTo((x1 * 100, t)); p.lineTo((x1 * 100, b)); p.closePath(); x = x1
        shapes[n] = p.glyph(); wide[n] = ((a.shape[1] + gap) * 100, 0)
    fb = FontBuilder(em * 100, isTTF=True); fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(shapes); g = fb.font['glyf']; fb.setupHorizontalMetrics({k: (w, getattr(g[k], 'xMin', 0) or 0) for k, (w, _) in wide.items()})
    fb.setupHorizontalHeader(ascent=up * 100, descent=-down * 100); fb.setupNameTable(dict(familyName=name, styleName='Regular', copyright='Ashenlum. Capitals of Tall and Great after Cinzel, SIL Open Font License 1.1')); fb.setupOS2(sTypoAscender=up * 100, sTypoDescender=-down * 100, sCapHeight=up * 100, usWinAscent=up * 100, usWinDescent=down * 100); fb.setupPost(); fb.save(f'Assets/Fonts/{name}.ttf'); print(name, len(glyphs), 'letters')
small = {c: drawn(s) for c, s in SMALL.items()}; tall = cut(16, 900); great = cut(32, 800)
if __name__ == '__main__':
    make('DotsSmall', small, 10, 1, 3, 7, 3); make('DotsTall', tall, 16, 1, 5, 11, 5); make('DotsGreat', great, 32, 2, 10, 22, 10)
    im = np.full((150, 440, 3), (60, 44, 60), np.uint8)
    def write(glyphs, text, x, y, gap, space, col=(246, 233, 205)):
        for c in text:
            if c not in glyphs: x += space; continue
            a, base = glyphs[c]; h, w = a.shape; m = np.zeros((h + 4, w + 4), bool); m[1:1 + h, 1:1 + w] = a; r = np.zeros_like(m)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1): r |= np.roll(np.roll(m, dy, 0), dx, 1)
            Y, X = y - base - 1, x - 1; im[Y:Y + h + 4, X:X + w + 4][r] = (20, 9, 14); im[Y:Y + h + 4, X:X + w + 4][m] = col; x += w + gap
    write(small, 'The quick brown fox jumps over the lazy dog. 0123456789', 8, 14, 1, 3); write(small, "Nobody here has touched the ground in years. It isn't far, is it?", 8, 28, 1, 3); write(small, 'E - Give light (25)    HOLD F TO HEAL!    Volume: 100%  A/D', 8, 42, 1, 3)
    write(small, "SPHINX OF BLACK QUARTZ, JUDGE MY VOW; [Esc] & \"Tab\" + x = …", 8, 56, 1, 3); write(tall, 'The Glass House 12', 8, 78, 1, 5); write(tall, 'You died', 270, 78, 1, 5); write(great, 'The Hanging Town', 8, 114, 2, 10)
    Image.fromarray(im).resize((1320, 450), 0).save('Temp/fonts.png')
