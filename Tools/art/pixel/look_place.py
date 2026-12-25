# A place with its sky and figures, without Unity.   py -3 look_place.py -> Temp/shots/place_look.png
import sys; sys.path.insert(0,'Tools/art/pixel')
from PIL import Image
import numpy as np, small as sm
o='Assets/Sprites/Pixel/World/Emberfall/'; a=Image.new('RGBA',(1040,520))
for i,dx in ((0,168),(1,170),(2,60)):
    p=np.asarray(Image.open(o+f'back_open_{i}.png').convert('RGBA')); p=np.roll(p,-dx,1); t=np.concatenate([p]*4,1)[:, p.shape[1]-275:][:, :1040]; z=np.zeros((520,1040,4),'u1'); z[14:454]=t; z[:14]=t[0]; a.alpha_composite(Image.fromarray(z))
b=np.asarray(a).astype(float); b[...,:3]*=.85; a=Image.fromarray(b.astype('u1')); a.alpha_composite(Image.open(o+'p_hearth_back.png'))
for n,x,t in (('Idle',404,0),('Kiwi',520,1),('Harpy',690,1)):
    q=sm.rgba(*sm.FIG[n]); q=q.transpose(0) if t else q; a.alpha_composite(q,(275+x-q.width//2,60+301-q.height))
a.alpha_composite(Image.open(o+'p_hearth_front.png')); a.convert('RGB').resize((2080,1040),0).save('Temp/shots/place_look.png')
