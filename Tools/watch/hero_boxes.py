import json
from PIL import Image,ImageDraw
import numpy as np
J=json.load(open('Tools/art/pixel/Hero.json')); T=Image.open('Assets/Resources/Pixel/Hero.png').convert('RGBA'); Z=3; W,H=112,96
box={'strike':(1.38,0,2.757,1.33),'strike2':(1.38,0,2.757,1.33),'up':(-.01,1.207,1.336,2.35),'down':(0,-1.175,1.378,2.39)}
rows=[]
for m in box:
    row=[]
    for q in [q for q in J['items'] if q['name'].rsplit('_',1)[0]==m]:
        c=Image.new('RGBA',(W,H),(96,100,110,255)); s=T.crop((q['x'],q['y'],q['x']+q['w'],q['y']+q['h']))
        ox,oy=40,56; px=round(q['px']*q['w']); py=round((1-q['py'])*q['h'])
        c.alpha_composite(s,(ox-px,oy-py)); c=c.resize((W*Z,H*Z),0); d=ImageDraw.Draw(c)
        def r(x,y,w,h,col): d.rectangle([(ox+(x-w/2)*16)*Z,(oy-(y+h/2)*16)*Z,(ox+(x+w/2)*16)*Z,(oy-(y-h/2)*16)*Z],outline=col,width=2)
        r(.0,-.06,.65,1.48,(60,255,90)); r(*box[m],(255,40,40)); a=np.array(s)[...,3]>40; xs=np.nonzero(a.any(0))[0]; ys=np.nonzero(a.any(1))[0]
        t=f"{q['name']} x {(xs[0]-px)/16:.1f}..{(xs[-1]-px)/16:.1f} y {(py-ys[-1])/16:.1f}..{(py-ys[0])/16:.1f} {q.get('t','')}"; d.text((3,3),t,fill='white'); row.append(c)
    rows.append(row)
n=max(map(len,rows)); o=Image.new('RGB',(n*W*Z,len(rows)*H*Z))
for i,row in enumerate(rows):
    for k,c in enumerate(row): o.paste(c,(k*W*Z,i*H*Z))
o.thumbnail((2000,2000)); o.save('Temp/hero_boxes.png'); print(o.size)
