# real screen left, the same screen with the new pictures right   -> real2_before_after.png
import sys; sys.dont_write_bytecode = True
import king, net_end, shaft_gif as G; from king import *
rows = [(Image.fromarray(real(n).astype('u1')), compose(n)[0]) for n in (3, 5, 6, 8)] + [(G.F[i], G.out[i]) for i in (12, 20, 27)] + [(Image.fromarray(real(7).astype('u1')), net_end.compose()[0])]
o = Image.new('RGB', (1288, 368 * len(rows) - 8), (10, 10, 12)); [(o.paste(a, (0, j * 368)), o.paste(b, (648, j * 368))) for j, (a, b) in enumerate(rows)]; o.save(f'{ART}/real2_before_after.png', optimize=True)
