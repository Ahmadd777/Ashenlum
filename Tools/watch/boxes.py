import json,sys,os
from PIL import Image,ImageDraw
import numpy as np
S=32; J=json.load(open('Temp/boxes.json')); cache={}
def tex(f):
    if f not in cache: cache[f]=Image.open(f).convert('RGBA')
    return cache[f]
def pic(q):
    t=tex(q['file']); x,y,w,h=map(int,q['rect']); im=t.crop((x,t.height-y-h,x+w,t.height-y)); k=1/q['ppu']; sx,sy=abs(q['sx'])*k,abs(q['sy'])*k
    pv=q['pivot'][:]
    if q['sx']<0: im=im.transpose(0); pv[0]=w-pv[0]
    return im.resize((max(1,round(w*sx*S)),max(1,round(h*sy*S))),0), q['x']-pv[0]*sx, q['y']-pv[1]*sy+h*sy    # left, top in units
def bounds(q):
    im,l,t=pic(q); a=np.array(im)[...,3]>40
    if not a.any(): return None
    ys,xs=np.nonzero(a); return l+xs.min()/S,t-(ys.max()+1)/S,l+(xs.max()+1)/S,t-ys.min()/S
def cell(p,q,W=11,H=8,cy=0,boxes=None):
    im=Image.new('RGBA',(W*S,H*S),(96,100,110,255)); a,l,t=pic(q); X=lambda v:int((v+W/2)*S); Y=lambda v:int((H/2-(v-cy))*S)
    im.alpha_composite(a.crop((max(0,-X(l)),max(0,-Y(t)),a.width,a.height)),(max(0,X(l)),max(0,Y(t)))); d=ImageDraw.Draw(im)
    for b in (boxes if boxes is not None else p['boxes']):
        c=(255,40,40) if b['damage'] else (60,255,90) if b['layer']=='Enemy' or b['layer']=='Player' else (255,230,60)
        r=[X(b['x']-b['w']/2),Y(b['y']+b['h']/2),X(b['x']+b['w']/2),Y(b['y']-b['h']/2)]
        d.rectangle(r,outline=c,width=2 if b['on'] else 1)
    d.text((4,2),os.path.basename(p['path'])[:-7]+' '+q['name'],fill='white'); return im
def firsts(p):
    seen={}
    for q in p['clips']:
        n,j=q['name'].split('|'); seen.setdefault(n,[]).append(q)
    return [v[len(v)//2] for v in seen.values()] or [q for q in p['pictures'] if q['on']][:1] or p['pictures'][:1]
if __name__=='__main__':
    for p in J:
        fr=firsts(p)
        if not fr: print('no picture',p['path']); continue
        b=bounds(fr[0]); print(p['path'][15:-7],'| body', '%.1f x %.1f'%(b[2]-b[0],b[3]-b[1]) if b else None,'|',' ; '.join(f"{x['name']}/{x['layer']} {x['w']}x{x['h']}@{x['x']},{x['y']}{'*' if x['damage'] else ''}{'' if x['on'] else ' off'}" for x in p['boxes'])[:300])
