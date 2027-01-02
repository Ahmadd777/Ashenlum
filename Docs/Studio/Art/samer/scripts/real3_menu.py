# the real menu with the new layers: the game shows the picture 1.15 times too big, from (24, 66)
from PIL import Image; import numpy as np, os
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def menu3(old='/tmp/s/layers_old/', full=False):
    def comp(L):
        c = Image.new('RGBA', (680, 380)); [c.alpha_composite(Image.open(L + n + '.png').convert('RGBA')) for n in ('sky', 'far', 'king_light_0', 'mid', 'near', 'hero_0')]; return np.asarray(c.convert('RGB').resize((782, 437), 0)).astype(int)[66:426, 24:664]
    r = np.asarray(Image.open('/root/real3/Docs/Studio/Test/real_screens_3/n_menu.png').convert('RGB').resize((640, 360), 0)).astype(int); o, n = comp(old), comp(f'{ART}/menu/layers/'); ch = np.abs(o - n).sum(2) > 0; ui = np.zeros((360, 640), bool); ui[140:315, 236:404] = 1; r[ch & ~ui] = n[ch & ~ui]; return Image.fromarray(r.astype('u1'))
if __name__ == '__main__': i = menu3(); i.save('/tmp/s/m3.png'); o = Image.new('RGB', (1280, 1240)); o.paste(i.resize((1280, 720), 0)); o.paste(i.crop((400, 120, 640, 217)).resize((1280, 517), 0), (0, 722)); o.save('/tmp/s/h.png')
