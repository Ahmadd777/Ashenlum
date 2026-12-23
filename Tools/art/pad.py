# Grows a sheet to a size divisible by four, with empty pixels at the right and the bottom. Unity compresses
# nothing else, and says nothing about it: nine sheets took 300 MB that way. Places counted from the top left stay true.
import sys
from PIL import Image

for path in sys.argv[1:]:
    sheet = Image.open(path)
    w, h = (n + 3 & ~3 for n in sheet.size)
    if (w, h) == sheet.size: continue
    grown = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    grown.paste(sheet.convert('RGBA'), (0, 0))
    grown.save(path)
    print(f'{path} {sheet.size[0]}x{sheet.size[1]} -> {w}x{h}')
