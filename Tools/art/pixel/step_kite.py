# The broad kites of the Matriarch's nest: he stands on them. A plank on top, a sail and a face below it, and a tail. py -3 step_kite.py
import sys, sky_foes as s, numpy as np
import worlds as w; from worlds import Pic, curve, edge
W_, H_, X, Y = 96, 96, 48, 26                    # Y: where his feet are
def broad(dip=0., sway=0., wide=False, tilt=0.):
    w.size(W_, H_); p = Pic(); xx, yy = w.xx, w.yy
    top = lambda x: Y + dip * np.cos((x - X) / 33. * np.pi / 2) + tilt * (x - X) / 33.
    q = curve([(X, Y + 34 + dip), (X + sway, Y + 44 + dip), (X - sway, Y + 53 + dip), (X + sway * .6, Y + 59)]); p.line(q.tolist(), s.CRD)
    for i, k in enumerate((.42, .7, .97)): x, y = q[int(k * (len(q) - 1))]; [p.poly([(x, y), (x + z * 5, y - 3), (x + z * 5, y + 3)], s.RED if z < 0 else s.REDD) for z in (-1, 1)]
    L, R, B = (X - 31, top(X - 31) + 2), (X + 31, top(X + 31) + 2), (X, Y + 36 + dip); M = (X, Y + 3 + dip); hl, hr = (X - 15, Y + 22 + dip), (X + 15, Y + 22 + dip)
    p.poly([L, M, hl], s.CREAM); p.poly([M, B, hl], s.RED); p.poly([M, R, hr], s.RED); p.poly([M, hr, B], s.CREAM)
    p.poly([M, R, hr], s.REDD); p.poly([(X + 2, Y + 3 + dip), (X + 26, top(X + 26) + 3), (X + 12, Y + 14 + dip)], s.RED); p.poly([M, (X + 9, Y + 20 + dip), B], s.CRD); p.line([L, hl], s.CRL); p.line([hl, B], s.REDL); p.line([hr, B], s.CRK); p.line([M, B], s.WOOD, 2)
    for z in (-1, 1):
        ex, ey = X + z * 7.5, Y + 15 + dip; p.put(np.hypot(xx - ex, yy - ey) < 5.4, s.INK); p.line([(ex, ey + 4), (ex + z, ey + 11)], s.INK, 2); p.put(np.hypot(xx - ex, yy - ey) < (2.6 if wide else 1.8), s.WHITE if wide else s.AMBER)
    # the plank, light on its upper edge: this is what he looks for
    t = Y + dip * np.cos(np.clip((xx - X) / 33., -1, 1) * np.pi / 2) + tilt * (xx - X) / 33.; m = (np.abs(xx - X) < 34) & (yy >= np.round(t)) & (yy < np.round(t) + 4); p.put(m, s.WOOD); p.put(m & (yy < np.round(t) + 2), s.CRL); p.put(m & (np.abs(np.abs(xx - X) - 30) < 2), s.RED)
    s.outline(p); return s.out(p)
FR = dict(hang_0=broad(0, 3), hang_1=broad(0, -3), bends_0=broad(3, 4, True), bends_1=broad(4, -4, True), drops_0=broad(1, 6, True, 7), drops_1=broad(1, -6, True, -7))
if __name__ == '__main__':
    import json, os; from PIL import Image
    into = sys.argv[1] if len(sys.argv) > 1 else s.ROOT + '/Assets/Sprites/Pixel/Foes'; C = 6; sheet = np.zeros((H_, C * W_, 4), 'u1')
    for i, (n, a) in enumerate(FR.items()): e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', n); sheet[:, i * W_:(i + 1) * W_] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(into + '/StepKite.png'); json.dump(dict(cw=W_, ch=H_, cols=C, px=X, py=Y, names=list(FR)), open(s.ROOT + '/Tools/art/pixel/sheets/foes/StepKite.json', 'w'))
    o = Image.new('RGB', im.size, (58, 97, 137)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(s.ROOT + '/Temp/small_foes/StepKite_look.png')
