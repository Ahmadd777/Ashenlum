import json, numpy as np
from PIL import Image
F='/root/foes/Docs/Studio/Animation/foes/'
def cell(n,name):
    j=json.load(open(f'{F}{n}/{n}.json'));i=j['names'].index(name);s=Image.open(f'{F}{n}/{n}.png').convert('RGBA');x,y=i%j['cols']*j['cw'],i//j['cols']*j['ch'];return np.array(s.crop((x,y,x+j['cw'],y+j['ch']))),j['px'],j['py']
INK=(14,11,18);BONE=(232,220,192)
def variant(a,k):
    a=a.copy();m=a[...,3]>127;c=a[...,:3].astype(float);p=np.pad(m,1)
    inner=p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:];edge=m&~inner;lum=c@[.3,.59,.11]
    if k=='A':c=c*.2+np.array([255,122,60])*.8
    if k in 'BC':
        c[:]=INK
        if k=='C': c[(lum>150)]=BONE
        c[edge]=BONE
    a[...,:3]=c.clip(0,255).astype('u1');return a
S=lambda p:Image.open(p).convert('RGB').resize((640,360),0)
T='/root/tg/tongue/';R='/root/real4/Docs/Studio/Test/real_screens_4/'
tests=[(T+'who_017.png','Scavenger','bite_1',(487,241),0),(T+'kw_010.png','Kiwi','stab_1',(215,243),0),(T+'kw_010.png','Weaver','dive_0',(400,190),0),(R+'b_0.png','Scavenger','bite_1',(120,300),0),(R+'b_2.png','Scavenger','bite_1',(345,304),0),(R+'b_2.png','Weaver','dive_1',(400,215),0)]
v=Image.new('RGB',(2*480+10,len(tests)*300),(0,0,0))
for r,(bg,n,name,(x,y),f) in enumerate(tests):
    a,px,py=cell(n,name)
    for c,k in enumerate('AC'):
        s=S(bg);q=Image.fromarray(variant(a,k));s.paste(q,(x-px,y-py),q);X,Y=min(max(x-80,0),480),min(max(y-(45 if n=='Weaver' else 70),0),262)
        v.paste(s.crop((X,Y,X+160,Y+98)).resize((480,294),0),(c*490,r*300))
v.save('/tmp/who.png')
